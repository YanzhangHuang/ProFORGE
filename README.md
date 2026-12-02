# ProFORGE

**English** · [中文](README.zh.md)

Build protein design and analysis workflows on a node canvas. Import sequences or 3D structures, edit them in Protein Studio, run generation and folding tools, then compare, evaluate and filter candidates for the next design round.

![Node canvas and result viewer](docs/images/workbench-en.jpg)

Connect data, editors and computation nodes. Choose the steps, branches, tools and references that fit your research. The screenshot shows a configured 1PGA workflow.

![Protein Studio with a 3D view and five editing tracks](docs/images/protein-studio-en.jpg)

Protein Studio brings the 3D view together with sequence, 3D coordinates, secondary structure, SASA and function annotations. Each track supports its own selection and edits.

## Features

| Feature | What you can do |
|---|---|
| **Node canvas** | Place nodes, connect ports and branch workflows. Use subflows for per-item processing and repeated rounds. |
| **Protein Studio** | Edit five tracks directly, insert or delete residue positions, clear values, and view or transform existing coordinates. Track edits, undo changes and restore deleted positions. |
| **Generation and folding** | Complete or generate proteins with ESM3, design sequences against a backbone with ProteinMPNN, and predict structures with ESMFold2 or SimpleFold. |
| **Comparison and evaluation** | Superpose candidates and references, calculate metrics such as TM-score, evaluate solubility and sequence–backbone compatibility, and compute ESMC representations. |
| **Filtering and iteration** | Select candidates using existing metrics, sorting and count limits, then pass the results to downstream nodes or another design round. |
| **Module extensions** | Install nodes, tool implementations, editors and result viewers. Choose local tools or Biohub services where supported. |

Save and duplicate projects, inspect past results, export ZIP files and reuse results across projects. Switch between Chinese and English while keeping your editing state.

## A typical workflow

```mermaid
flowchart LR
    I[Import protein] --> S[Edit in Studio]
    S --> G[Generate sequences]
    G --> F[Predict structures]
    F --> C[Compare and evaluate]
    I -->|Reference| C
    C --> K[Filter]
    K --> S
```

For example, import a PDB or mmCIF file, change sequence length and conditions in Studio, generate candidates with ESM3, fold them with ESMFold2, then compare and filter the structures before starting another design round with ProteinMPNN.

## Quick start

You need **Python 3.12, uv, Node.js 22.15+ and npm**. Run these macOS / Linux commands from the repository root.

```bash
git clone https://github.com/YanzhangHuang/ProFORGE.git
cd ProFORGE
uv sync --locked --extra providers   # or `uv sync --locked` for canvas/editing/comparison without model SDKs
npm ci --prefix webui
```

Start the backend (data defaults to `~/.local/share/proforge`; set `PROTEIN_WORKBENCH_DATA_ROOT` to override):

```bash
.venv/bin/protein-workbench-server --host 127.0.0.1 --port 8000
```

In a second terminal, start the frontend from the same repository:

```bash
npm --prefix webui run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Open **[http://127.0.0.1:5173](http://127.0.0.1:5173)**.

### Configure models and API keys

ProFORGE never downloads model weights automatically. Configure credentials and local paths either **in the app** (top-left project menu → **Modules** → **Shared settings** / per-module settings) or via **environment variables / `.env`** (copy [`.env.example`](.env.example) to `.env` before starting the backend). Resolution priority is **In-app saved settings > Environment variables (shell > `.env`) > Defaults**.

- **Fastest start (Biohub API — ESMFold2, ESM3, ESMC)**: set `ESM_API_KEY` in `.env` (or enter it once under **Shared settings → Biohub** in the UI). All three modules share the same credential and service URL.
- **Local models & tools (ESMFold2, ESM3, ESMC, SimpleFold, ProteinMPNN, SoluProt / Protein-Sol)**: set shared defaults (`PROFORGE_PYTHON`, `PROFORGE_DEVICE`) in **Shared settings → Local runtime defaults** (or `.env`), then configure each model's local paths. See [Getting started and tool configuration](docs/getting-started.en.md) for required files and upstream weight sources.
- **Zero-model features**: importing sequences/structures, editing in Protein Studio, TM-align comparison, metric analysis, filtering and collections work immediately without any API key or local weights.

1. The app opens the **1PGA example project** shown in the README. Open **Results** to inspect the recorded runs or **Protein Studio** to explore the saved edit.
2. Click **Save** to create your own copy. To run the original workflow again, configure Biohub and local ProteinMPNN, then click **Run**.

Use the language selector in the top bar to switch between English and Chinese.

## Extend the workbench

A module can provide nodes, tool implementations, dedicated editors and result viewers through the public host interfaces. Official and external modules use the same extension contract.

Start with the [module authoring guide](docs/module-authoring.md), the [Python module example](examples/external_module/) or the [TypeScript UI example](examples/typescript_module/).

## Documentation and development

| Entry | Contents |
|---|---|
| [First use and tool setup](docs/getting-started.en.md) | Biohub, local tools, project saving and results |
| [Protein Studio](modules/sequence_edit/FORMAT.md) | Editing, five tracks and input/output formats |
| [Feature and format index](docs/getting-started.en.md#features-and-data-formats) | Generation, prediction, comparison, evaluation and filtering |
| [Glossary](GLOSSARY.md) · [Requirements](docs/requirements.md) · [Architecture](docs/architecture.md) | Concepts, behavior and responsibilities |
| [Development conventions](AGENTS.md) | Repository conventions and documentation |

Build the Python distributions from a clean source directory. `python -m build` creates the sdist first and uses it to build the wheel. Both go into `dist/`. The wheel provides the backend, tutorial project and module UIs.

```bash
uv sync --locked --extra dev
.venv/bin/python -m build --no-isolation
```

The sdist also contains the canvas and Studio frontend sources. After editing Studio, run `npm ci && npm run build` in `modules/sequence_edit` to update the module entry before packaging. Run `npm ci && npm run build` in `webui` to build the canvas into `webui/dist/`. See [Use local tools](docs/getting-started.en.md#use-local-tools) for local model configuration and [local model execution](docs/local-models.md) for the shared hardware-lock runner.

## License

ProFORGE’s own code is licensed under the [MIT License](LICENSE). Third-party components and dependencies retain their respective licenses.
