# Getting started and tool configuration

**English** · [中文](getting-started.md) · [Back to README](../README.md)

The app opens the 1PGA project shown in the README. You can reopen the example from the project menu under **New / Open**. Open **Results** to see the structure comparisons from the second run, or open **Protein Studio** to inspect the saved edit. Browsing the example requires no model weights or API key.

## Run the 1PGA example again

### 1. Install computation dependencies

From the repository root, run:

```bash
uv sync --locked --extra providers
```

Restart the backend afterward. This dependency group includes model SDKs and computation libraries such as PyTorch. Prepare model weights separately for local inference.

### 2. Configure Biohub

You only need to configure your Biohub API key **once**; it is shared by ESMFold2, ESM3, and ESMC:

- **Via `.env` / environment variable**: copy [`.env.example`](../.env.example) to `.env`, set `ESM_API_KEY=...`, and start the backend (or export `ESM_API_KEY` in your shell).
- **Via the UI**: click the project name in the upper-left corner → **Modules** → **Shared settings** → **Biohub**, enter your **Biohub credential**, and click **Save settings**. The default service URL is `https://biohub.ai` (`BIOHUB_SERVICE_URL`).

Resolution priority is **In-app saved settings > Environment variables > Defaults**. Saved credentials are redacted on read and never returned in plaintext to the browser.

The example uses Biohub for ESM3 and ESMFold2. Configure local ProteinMPNN using the paths listed under **Use local tools** below.

| Tool | Module | Purpose |
|---|---|---|
| ESMFold2 · Biohub | Structure prediction | Predict a 3D structure from a complete sequence |
| ESM3 · Biohub | ESM3 tools | Complete or generate a protein from supplied track values and gaps |
| ESMC · Biohub | Sequence representations | Compute sequence representations |

Module and shared settings configure service connections and model deployment. Set computation parameters, such as sample count and sampling steps, inside the node.

### 3. Save, run, and inspect

Click **Save** to create your own copy with the canvas and editing inputs. Its run history starts empty. After configuring the tools, click **Run**.

## Use local tools

Select a local implementation in the node's tool dropdown. Configure shared defaults (**Python path** / `PROFORGE_PYTHON` and **Device** / `PROFORGE_DEVICE`) once under **Shared settings → Local runtime defaults** (or in `.env`); individual modules inherit them when left blank and can override them if needed.

| Tool | Required paths (and `.env` variables) | Upstream source / weights |
|---|---|---|
| ESMFold2 | Model directory (`ESMFOLD2_MODEL_PATH`, includes `ccd.pkl`), Language model directory (`ESMFOLD2_LANGUAGE_MODEL_PATH`) | [EvolutionaryScale / Biohub ESM](https://github.com/evolutionaryscale/esm) |
| ESM3 | Model directory (`ESM3_MODEL_PATH`) | `esm3-sm-open-v1` on Hugging Face / Biohub |
| ESMC | Model directory (`ESMC_MODEL_PATH`); uses backend Python | `esmc-300m` / `esmc-600m` on Hugging Face |
| ProteinMPNN | Source directory (`PROTEINMPNN_SOURCE`), Weights directory (`PROTEINMPNN_WEIGHTS`) | [dauparas/ProteinMPNN](https://github.com/dauparas/ProteinMPNN) |
| SimpleFold | Model directory (`SIMPLEFOLD_MODEL_PATH`), ESM2 source (`SIMPLEFOLD_ESM2_SOURCE`), ESM2 checkpoint (`SIMPLEFOLD_ESM2_CHECKPOINT`), CCD file (`SIMPLEFOLD_CCD_PATH`) | [apple/ml-simplefold](https://github.com/apple/ml-simplefold) |
| Solubility (SoluProt / Protein-Sol) | Protein-Sol source (`PROTEIN_SOL_SOURCE`), `bash`/`perl`, or SoluProt source/Python/USEARCH/TMHMM/models/database (`SOLUPROT_*`) | [Protein-Sol](https://protein-sol.manchester.ac.uk/cgi-bin/utilities/download_sequence_code.php) · [SoluProt](https://loschmidt.chemi.muni.cz/soluprot/) |

For example, `PROFORGE_PYTHON` can point to this project's `.venv/bin/python` using its absolute path, and `PROFORGE_DEVICE` can be `cpu`, `cuda`, or `mps`. See detailed resource requirements in [ESMFold2](../modules/folding/TOOL.md), [ESM3](../modules/esm3/TOOL.md), [ESMC](../modules/esmc/TOOL.md), [ProteinMPNN](../modules/proteinmpnn/TOOL.md), [SimpleFold](../modules/simplefold/TOOL.md), and [Solubility](../modules/solubility/TOOL.md).

## Build your own workflow

- **Projects:** click the project name and use **New / Open** to manage projects. Project files and computation results live in the data directory configured at startup. Start with the same directory to continue your work.
- **Canvas:** choose tasks through **Add node**, drag port dots to connect them, and select tools or expand parameters inside each node.
- **Studio:** open Protein Studio from an **Edit protein** node. Edit the five tracks independently, with linked selection between tracks and the 3D view. Click **Done and return to canvas**, then save the project. See [Protein Studio](../modules/sequence_edit/FORMAT.md) for editing details.
- **Results:** select a run and node in the results panel. Inspect outputs, download a ZIP, or use the results in a node or another project.

## Features and data formats

| Feature | Reference |
|---|---|
| Sequence import | [FASTA, sequence batches, and gaps](../modules/sequence_io/FORMAT.md) |
| 3D structure import | [PDB, mmCIF, chains, and residue selection](../modules/structure_io/FORMAT.md) |
| Protein editing | [Protein Studio and its five tracks](../modules/sequence_edit/FORMAT.md) |
| Generation and backbone design | [ESM3 and ProteinMPNN inputs, outputs, and sequence extraction](../modules/generation/FORMAT.md) |
| Structure prediction | [Predictions and confidence](../modules/folding/FORMAT.md) |
| Structure comparison | [Superposition, TM-score, and RMSD](../modules/structure_comparison/FORMAT.md) |
| Evaluation | [Structure confidence](../modules/structure_confidence/FORMAT.md), [solubility](../modules/solubility/FORMAT.md), and [sequence–backbone compatibility](../modules/sequence_backbone_evaluation/FORMAT.md) |
| Representations | [ESMC output](../modules/esmc/FORMAT.md) |
| Filtering and organization | [Metric analysis](../modules/metric_analysis/FORMAT.md), [candidate collections](../modules/collection/FORMAT.md), and [filtering](../modules/filtering/FORMAT.md) |
| Format conversion | [3D structure conversion](../modules/structure_conversion/FORMAT.md) |
