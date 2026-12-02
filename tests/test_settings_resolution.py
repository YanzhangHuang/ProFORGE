"""Tests for .env loading, default data root, shared settings, resolution priority, and secret redaction."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from fastapi.testclient import TestClient
import pytest

from core.host import Workbench
from core.host.settings import resolve_module_settings
from modules.folding.adapters import create_remote as create_folding_remote
from protein_workbench_public.application_environment import (
    ApplicationEnvironmentError,
    application_data_root,
    default_data_root,
    load_dotenv,
    parse_dotenv,
)
from protein_workbench_public.bootstrap import create_application


def test_parse_and_load_dotenv_respects_existing_shell_env(tmp_path):
    dotenv = tmp_path / ".env"
    dotenv.write_text(
        "\n".join(
            [
                "# comment line",
                "ESM_API_KEY=from-dotenv",
                "export BIOHUB_SERVICE_URL='https://custom.biohub.ai'",
                'QUOTED_WITH_HASH="abc#123"',
                "UNQUOTED_WITH_COMMENT=cuda # inline comment",
            ]
        ),
        encoding="utf-8",
    )
    parsed = parse_dotenv(dotenv.read_text(encoding="utf-8"))
    assert parsed == {
        "ESM_API_KEY": "from-dotenv",
        "BIOHUB_SERVICE_URL": "https://custom.biohub.ai",
        "QUOTED_WITH_HASH": "abc#123",
        "UNQUOTED_WITH_COMMENT": "cuda",
    }

    env = {"ESM_API_KEY": "from-shell", "PROFORGE_DEVICE": ""}
    loaded = load_dotenv(dotenv, environment=env)
    assert env["ESM_API_KEY"] == "from-shell"
    assert env["BIOHUB_SERVICE_URL"] == "https://custom.biohub.ai"
    assert "ESM_API_KEY" not in loaded
    assert loaded["BIOHUB_SERVICE_URL"] == "https://custom.biohub.ai"


def test_application_data_root_default_and_validation(tmp_path):
    assert application_data_root({}) == default_data_root()
    assert application_data_root({"PROTEIN_WORKBENCH_DATA_ROOT": "   "}) == default_data_root()
    assert application_data_root({"PROTEIN_WORKBENCH_DATA_ROOT": str(tmp_path)}) == tmp_path
    with pytest.raises(ApplicationEnvironmentError):
        application_data_root({"PROTEIN_WORKBENCH_DATA_ROOT": "relative/path"})


def test_resolution_priority_pure_shared_override_and_private():
    schema = {
        "token": {
            "type": "string",
            "secret": True,
            "env": "ESM_API_KEY",
            "shared": {"group": "biohub", "title": "Biohub", "override": False},
        },
        "service_url": {
            "type": "string",
            "default": "https://biohub.ai",
            "env": "BIOHUB_SERVICE_URL",
            "shared": {"group": "biohub", "title": "Biohub", "override": False},
        },
        "device": {
            "type": "string",
            "env": "PROFORGE_DEVICE",
            "shared": {"group": "local_runtime", "title": "Local runtime", "override": True},
        },
        "model_path": {
            "type": "string",
            "env": "ESM3_MODEL_PATH",
        },
    }

    # 1. Default and env fallback when nothing saved in app
    resolved, status = resolve_module_settings(
        schema,
        {},
        [],
        environ={"ESM_API_KEY": "env-token", "PROFORGE_DEVICE": "mps", "ESM3_MODEL_PATH": "/env/esm3"},
    )
    assert resolved == {
        "token": "env-token",
        "service_url": "https://biohub.ai",
        "device": "mps",
        "model_path": "/env/esm3",
    }
    assert status["token"]["source"] == "env"
    assert status["service_url"]["source"] == "default"
    assert status["device"]["source"] == "env"
    assert status["model_path"]["source"] == "env"

    # 2. Shared in-app beats env; module override beats shared in-app
    shared_records = [
        {"id": "biohub", "values": {"token": "shared-token", "service_url": "https://shared.example"}},
        {"id": "local_runtime", "values": {"device": "cuda"}},
    ]
    resolved2, status2 = resolve_module_settings(
        schema,
        {"device": "cpu", "model_path": "/app/esm3", "token": "ignored-legacy-module-token"},
        shared_records,
        environ={"ESM_API_KEY": "env-token", "PROFORGE_DEVICE": "mps", "ESM3_MODEL_PATH": "/env/esm3"},
    )
    assert resolved2 == {
        "token": "shared-token",
        "service_url": "https://shared.example",
        "device": "cpu",
        "model_path": "/app/esm3",
    }
    assert status2["token"]["source"] == "shared_app"
    assert status2["device"]["source"] == "app"
    assert status2["model_path"]["source"] == "app"


def test_http_shared_settings_and_secret_redaction(tmp_path, monkeypatch):
    monkeypatch.setenv("ESM_API_KEY", "env-secret-token")
    monkeypatch.setenv("PROFORGE_DEVICE", "mps")
    app = create_application(data_root=tmp_path)
    client = TestClient(app)

    # Initial catalog shows aggregated biohub & local_runtime groups without leaking plaintext secrets
    catalog = client.get("/api/catalog").json()
    groups = {g["id"]: g for g in catalog["shared_settings"]}
    assert "biohub" in groups
    assert "local_runtime" in groups
    assert {m["id"] for m in groups["biohub"]["modules"]} == {
        "workbench.prediction",
        "workbench.esm3",
        "workbench.esmc",
    }
    assert "token" not in groups["biohub"]["values"]
    assert groups["biohub"]["status"]["token"]["source"] == "env"
    assert groups["biohub"]["status"]["token"]["configured"] is True
    assert groups["biohub"]["status"]["token"]["saved"] is False
    assert "env-secret-token" not in str(catalog)

    # Save Biohub secret in shared settings
    updated = client.put(
        "/api/shared-settings/biohub",
        json={"values": {"token": "app-secret-token", "service_url": "https://mirror.biohub.ai"}},
    )
    assert updated.status_code == 200
    body = updated.json()
    assert "token" not in body["values"]
    assert "app-secret-token" not in updated.text
    assert body["status"]["token"]["source"] == "app"
    assert body["status"]["token"]["saved"] is True
    assert body["values"]["service_url"] == "https://mirror.biohub.ai"

    # Updating service_url while omitting token preserves saved token
    updated2 = client.put(
        "/api/shared-settings/biohub",
        json={"values": {"service_url": "https://biohub.ai"}},
    )
    assert updated2.status_code == 200
    assert updated2.json()["status"]["token"]["saved"] is True

    # Verify host resolves the saved shared token for all three Biohub modules
    host = Workbench(tmp_path)
    for module_id in ("workbench.prediction", "workbench.esm3", "workbench.esmc"):
        records = [r for r in host._module_snapshot()[0] if r["id"] == module_id]
        resolved = host.resolve_settings(records[0])
        assert resolved["token"] == "app-secret-token"
        assert resolved["service_url"] == "https://biohub.ai"

    # Explicit null clears saved secret and falls back to ESM_API_KEY
    cleared = client.put("/api/shared-settings/biohub", json={"values": {"token": None}})
    assert cleared.status_code == 200
    assert cleared.json()["status"]["token"]["saved"] is False
    assert cleared.json()["status"]["token"]["source"] == "env"

    # Module-level override on local_runtime works without leaking into other modules
    client.put("/api/shared-settings/local_runtime", json={"values": {"device": "cuda"}})
    client.put("/api/modules/workbench.esm3/settings", json={"settings": {"device": "cpu"}})
    records = {r["id"]: r for r in host._module_snapshot()[0]}
    assert host.resolve_settings(records["workbench.esm3"])["device"] == "cpu"
    assert host.resolve_settings(records["workbench.prediction"])["device"] == "cuda"
    assert host.resolve_settings(records["workbench.esmc"])["device"] == "cuda"


def test_folding_remote_adapter_handles_empty_service_url(tmp_path):
    captured = {}

    class FakeClient:
        def fold(self, **kwargs):
            captured["fold"] = kwargs
            chain = SimpleNamespace(
                to_pdb=lambda output: output.write(
                    "ATOM      1  CA  ALA A   1       0.000   0.000   0.000  1.00  0.90           C\nEND\n"
                )
            )
            return SimpleNamespace(
                to_protein_chain=lambda: chain,
                plddt=[0.9],
                ptm=0.9,
            )

        def close(self):
            captured["closed"] = True

    def fake_factory(**kwargs):
        captured["client"] = kwargs
        return FakeClient()

    predict = create_folding_remote(
        {"token": "tok", "service_url": ""},
        client_factory=fake_factory,
        config_factory=lambda **kw: kw,
    )
    runtime = SimpleNamespace(workdir=tmp_path, cancelled=False)
    req = SimpleNamespace(sequence="A", object_id="obj-1")
    predict(req, {}, runtime)
    assert captured["client"]["url"] == "https://biohub.ai"
    assert captured["client"]["token"] == "tok"
    assert captured["closed"] is True
