"""Host-neutral shared settings aggregation, resolution, and secret redaction."""

from __future__ import annotations

from collections.abc import Mapping
from copy import deepcopy
import os
import re
from typing import Any


_ENV_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _nonempty(value: Any) -> bool:
    return isinstance(value, str) and value.strip() != ""


def shared_spec(field_name: str, declaration: Any) -> dict[str, Any] | None:
    """Return normalized shared-group metadata for a field declaration, if any."""
    if not isinstance(declaration, dict):
        return None
    raw = declaration.get("shared")
    if raw is None:
        return None
    if isinstance(raw, str):
        return {"group": raw, "key": field_name, "title": raw, "override": False}
    if isinstance(raw, dict):
        group = raw.get("group")
        if not isinstance(group, str) or not group.strip():
            return None
        key = raw.get("key", field_name)
        return {
            "group": group,
            "key": key if isinstance(key, str) and key else field_name,
            "title": raw.get("title", group),
            "override": bool(raw.get("override", False)),
        }
    return None


def is_secret(declaration: Any) -> bool:
    return isinstance(declaration, dict) and bool(declaration.get("secret", False))


def validate_settings_schema(schema: dict[str, Any], display_text) -> None:
    """Validate optional shared, env, default, and secret fields in Module.settings."""
    for name, declaration in schema.items():
        if not isinstance(name, str) or not name:
            raise ValueError("setting key must be a nonempty string")
        if not isinstance(declaration, dict):
            raise ValueError(f"setting {name!r} declaration must be an object")
        if "title" in declaration and not display_text(declaration["title"]):
            raise ValueError(f"setting {name!r} title must be valid display text")
        if "secret" in declaration and type(declaration["secret"]) is not bool:
            raise ValueError(f"setting {name!r} secret flag must be a boolean")
        if "default" in declaration and not isinstance(declaration["default"], str):
            raise ValueError(f"setting {name!r} default must be a string")
        if "env" in declaration:
            env_name = declaration["env"]
            if not isinstance(env_name, str) or not _ENV_NAME.match(env_name):
                raise ValueError(f"setting {name!r} env must be a valid environment variable name")
        if "shared" in declaration:
            raw = declaration["shared"]
            if isinstance(raw, str):
                if not raw.strip():
                    raise ValueError(f"setting {name!r} shared group must be nonempty")
            elif isinstance(raw, dict):
                group = raw.get("group")
                if not isinstance(group, str) or not group.strip():
                    raise ValueError(f"setting {name!r} shared.group must be a nonempty string")
                if "key" in raw and (not isinstance(raw["key"], str) or not raw["key"].strip()):
                    raise ValueError(f"setting {name!r} shared.key must be a nonempty string")
                if "title" in raw and not display_text(raw["title"]):
                    raise ValueError(f"setting {name!r} shared.title must be valid display text")
                if "override" in raw and type(raw["override"]) is not bool:
                    raise ValueError(f"setting {name!r} shared.override must be a boolean")
            else:
                raise ValueError(f"setting {name!r} shared must be a group name or object")


def _shared_map(shared_records: Mapping[str, Mapping[str, Any]] | list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    if isinstance(shared_records, Mapping):
        return {
            group_id: dict(record.get("values", {})) if isinstance(record, Mapping) and "values" in record else dict(record)
            for group_id, record in shared_records.items()
            if isinstance(record, Mapping)
        }
    return {
        record["id"]: dict(record.get("values", {}))
        for record in shared_records
        if isinstance(record, Mapping) and isinstance(record.get("id"), str)
    }


def resolve_module_settings(
    schema: Mapping[str, Any],
    module_saved: Mapping[str, Any],
    shared_records: Mapping[str, Mapping[str, Any]] | list[dict[str, Any]],
    environ: Mapping[str, str] | None = None,
) -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    """Resolve effective settings and per-field status for one module.

    Priority:
      - Pure shared (override=False): shared_app > env > default
      - Overridable shared (override=True): module_app > shared_app > env > default
      - Module private: module_app > env > default
    """
    env = os.environ if environ is None else environ
    shared = _shared_map(shared_records)
    resolved: dict[str, Any] = {}
    status: dict[str, dict[str, Any]] = {}

    # Preserve any undeclared extra saved keys (e.g., programmatic overrides in tests).
    for key, value in module_saved.items():
        if key not in schema and value is not None:
            resolved[key] = deepcopy(value)

    for name, declaration in schema.items():
        if not isinstance(declaration, dict):
            if name in module_saved and module_saved[name] is not None:
                resolved[name] = deepcopy(module_saved[name])
            continue
        spec = shared_spec(name, declaration)
        env_name = declaration.get("env") if isinstance(declaration.get("env"), str) else None
        env_value = env.get(env_name) if env_name else None
        env_set = _nonempty(env_value)
        default_value = declaration.get("default") if isinstance(declaration.get("default"), str) else None

        module_value = module_saved.get(name)
        module_set = _nonempty(module_value)

        shared_value = None
        shared_set = False
        if spec is not None:
            shared_value = shared.get(spec["group"], {}).get(spec["key"])
            shared_set = _nonempty(shared_value)

        effective: str | None = None
        source = "unset"
        saved = False

        if spec is not None and not spec["override"]:
            saved = shared_set
            if shared_set:
                effective, source = shared_value, "shared_app"
            elif env_set:
                effective, source = env_value, "env"
            elif _nonempty(default_value):
                effective, source = default_value, "default"
        elif spec is not None and spec["override"]:
            saved = module_set
            if module_set:
                effective, source = module_value, "app"
            elif shared_set:
                effective, source = shared_value, "shared_app"
            elif env_set:
                effective, source = env_value, "env"
            elif _nonempty(default_value):
                effective, source = default_value, "default"
        else:
            saved = module_set
            if module_set:
                effective, source = module_value, "app"
            elif env_set:
                effective, source = env_value, "env"
            elif _nonempty(default_value):
                effective, source = default_value, "default"

        if effective is not None:
            resolved[name] = effective

        entry: dict[str, Any] = {
            "configured": effective is not None,
            "saved": saved,
            "source": source,
        }
        if env_name:
            entry["env"] = env_name
            entry["env_set"] = env_set
        if spec is not None:
            entry["shared_group"] = spec["group"]
            entry["shared_key"] = spec["key"]
            entry["override"] = spec["override"]
        if default_value is not None:
            entry["default"] = default_value
        status[name] = entry

    return resolved, status


def redact_module_record(
    record: Mapping[str, Any],
    shared_records: Mapping[str, Mapping[str, Any]] | list[dict[str, Any]],
    environ: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Return a public API module record with secret values removed and status attached."""
    copy = deepcopy(dict(record))
    schema = copy.get("settings_schema") if isinstance(copy.get("settings_schema"), dict) else {}
    saved = copy.get("settings") if isinstance(copy.get("settings"), dict) else {}
    _, status = resolve_module_settings(schema, saved, shared_records, environ=environ)

    public_settings: dict[str, Any] = {}
    for key, value in saved.items():
        declaration = schema.get(key)
        spec = shared_spec(key, declaration)
        if spec is not None and not spec["override"]:
            continue
        if is_secret(declaration):
            continue
        public_settings[key] = value

    copy["settings"] = public_settings
    copy["settings_status"] = status
    return copy


def collect_shared_groups(
    module_records: list[Mapping[str, Any]],
    shared_records: Mapping[str, Mapping[str, Any]] | list[dict[str, Any]],
    environ: Mapping[str, str] | None = None,
) -> list[dict[str, Any]]:
    """Aggregate shared setting groups declared across installed modules."""
    env = os.environ if environ is None else environ
    shared = _shared_map(shared_records)
    groups: dict[str, dict[str, Any]] = {}

    for record in module_records:
        schema = record.get("settings_schema")
        if not isinstance(schema, dict):
            continue
        for name, declaration in schema.items():
            spec = shared_spec(name, declaration)
            if spec is None:
                continue
            group_id = spec["group"]
            group = groups.setdefault(
                group_id,
                {
                    "id": group_id,
                    "title": spec["title"],
                    "modules": [],
                    "schema": {},
                    "_module_ids": set(),
                },
            )
            if isinstance(spec["title"], dict) and not isinstance(group["title"], dict):
                group["title"] = spec["title"]
            if record["id"] not in group["_module_ids"]:
                group["_module_ids"].add(record["id"])
                group["modules"].append({"id": record["id"], "name": record["name"]})
            field_key = spec["key"]
            if field_key not in group["schema"]:
                field_schema = {
                    k: deepcopy(v)
                    for k, v in declaration.items()
                    if k != "shared"
                }
                field_schema["override"] = spec["override"]
                group["schema"][field_key] = field_schema

    result: list[dict[str, Any]] = []
    for group_id, group in groups.items():
        saved = shared.get(group_id, {})
        values: dict[str, Any] = {}
        status: dict[str, dict[str, Any]] = {}
        for key, declaration in group["schema"].items():
            saved_val = saved.get(key)
            saved_set = _nonempty(saved_val)
            env_name = declaration.get("env") if isinstance(declaration.get("env"), str) else None
            env_val = env.get(env_name) if env_name else None
            env_set = _nonempty(env_val)
            default_val = declaration.get("default") if isinstance(declaration.get("default"), str) else None

            if saved_set:
                source = "app"
                configured = True
            elif env_set:
                source = "env"
                configured = True
            elif _nonempty(default_val):
                source = "default"
                configured = True
            else:
                source = "unset"
                configured = False

            if not is_secret(declaration) and saved_set:
                values[key] = saved_val

            entry: dict[str, Any] = {
                "configured": configured,
                "saved": saved_set,
                "source": source,
            }
            if env_name:
                entry["env"] = env_name
                entry["env_set"] = env_set
            if default_val is not None:
                entry["default"] = default_val
            status[key] = entry

        result.append(
            {
                "id": group["id"],
                "title": group["title"],
                "modules": group["modules"],
                "schema": group["schema"],
                "values": values,
                "status": status,
            }
        )
    return result


def merge_saved_settings(
    schema: Mapping[str, Any],
    existing: Mapping[str, Any],
    incoming: Mapping[str, Any],
    *,
    is_module: bool = True,
) -> dict[str, Any]:
    """Merge incoming settings update while preserving omitted secrets and clearing nulls."""
    merged = deepcopy(dict(existing))
    for key, value in incoming.items():
        declaration = schema.get(key)
        if is_module:
            spec = shared_spec(key, declaration)
            if spec is not None and not spec["override"]:
                # Pure shared fields are owned by their shared group, not per-module storage.
                merged.pop(key, None)
                continue
        if is_secret(declaration):
            if value is None:
                merged.pop(key, None)
            elif _nonempty(value):
                merged[key] = value
            # Omitted or empty string preserves existing saved secret.
        else:
            if value is None or (isinstance(value, str) and value.strip() == ""):
                merged.pop(key, None)
            else:
                merged[key] = value
    # Strip any legacy pure-shared keys that might have been stored in module records.
    if is_module:
        for key in list(merged):
            spec = shared_spec(key, schema.get(key))
            if spec is not None and not spec["override"]:
                merged.pop(key, None)
    return merged
