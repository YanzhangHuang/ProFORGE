# Structure prediction tool slot

`modules.folding:module` provides node `workbench.predict`, which declares local slot `predictor` with public contract id `workbench.predict.structure`. An independently installed module supplies a public `Tool` with that slot id. Its `create(settings)` factory receives its own module's deployment settings and returns `predict(request, parameters, runtime)`. The host discovers matching declarations and injects the user's explicit selection in `Call.tools`.

The request is `modules.folding.contract.PredictionRequest(sequence, object_id)`. The result is `PredictionResult(structure_path, structure_format='pdb', plddt=None, ptm=None, extras={})`. An implementation importing these public dataclasses declares the prediction package as an installation dependency. It may produce PDB or mmCIF; sequence order must agree with the single protein chain. Any unsupported input or missing required result raises a descriptive exception. Tool-specific parameters are a separate dictionary and never inferred from another tool's names.

Write structure output completely inside `runtime.workdir`, close it before returning, and return its relative path. The prediction node owns subsequent encoding and passes its files to the host; the Adapter relinquishes write ownership on return. No external paths or live streams are returned. Check `runtime.cancelled` before loading or starting requests and during cancellable waits. A cancelled call does not publish a successful prediction. The node reads an ordered sequence-object batch and invokes this single-request contract once per unfinished object. The Adapter retains its applicable retry behavior; the node stops after the first terminal failure. The node copies each completed structure into its own delivery files before another request can reuse an Adapter output path.

## Batches and continuation

Use the `workbench.import_sequence` inline editor's **Multiple sequences** checkbox under **Sequence / FASTA** for multiple records. Each record becomes one sequence object in the input package. Single-sequence mode continues to reject multiple FASTA records.

Open a run in **Results** to view its node diagnostics and result packages. Failed or cancelled batches show their accepted partial results. Use **Continue** on the selected node to resume that run. The node reads its last accepted package through `Call.previous.outputs`, interprets its own continuation content, copies accepted files into the new work directory, skips completed objects and returns one cumulative package. Its private progress is accepted together with the files. Even a fully completed outcome carries its completed count so a cancellation arriving during handoff can continue without recalculating accepted objects.

To change the calculation, edit the canvas and start a new run. A historical package can be selected explicitly in a node input selector; across projects, adopt it into the destination project first. Deployment settings remain module settings and are excluded from result parameters.

## ESMFold2

The pinned SDK source is `Biohub/esm` commit `43b4548b86762edfa747b07d5f440aad3c33acee`; local model integration uses pinned `Biohub/transformers` commit `ef32577f55da19a4989cd7b22e004dc43a4998cb`. Local defaults follow `ESMFold2InputBuilder.fold`: 20 loops, 200 sampling steps, seed null, LM dropout 0.3, mask null, MSA depth 1024, column mask 0.1 and `include_embeddings` false. Noise scale, step scale and maximum inference sigma default to checkpoint configuration. Exactly one diffusion sample is requested for this node's single-structure output.

Remote defaults follow `FoldingConfig`: 20 loops, 100 sampling steps, dropout 0.3, mask null, MSA depth 1024, column mask 0.1, extra-output flags false, model `esmfold2-fast-2026-05`. Other choices are `esmfold2-2026-05` and `esmfold2-2026-05-cutoff-2025`, as listed in the [Biohub fold API](https://docs.biohub.ai/api/protein/models/fold). Null LM mask delegates the SDK's model-specific default (fast 0.1, full 0.0); the official HTTP field table and explanation differ, as recorded in [`fold.md`](../../docs/biohub-api-reference/v1/endpoints/fold.md). Remote seed is rejected. SDK default request retry settings are retained. The pinned SDK rejects `include_distogram` on both folding routes, so the Adapter reports it as unsupported. `include_pae` and `include_pair_chains_iptm` apply to remote folding only; `include_embeddings` is supported on both routes.

Both Adapters accept an optional `msa` dictionary with aligned `sequences` and optional `deletions`, translated to the official SDK MSA object. Existing MSA data is passed unchanged; the Adapter does not generate alignments. Local seed, including zero, goes directly to the SDK. Native confidence values remain 0–1.

Configure existing Python executable (inherits shared `local_runtime` default / `PROFORGE_PYTHON`), model directory (`ESMFOLD2_MODEL_PATH`, including `ccd.pkl`), ESMC 6B directory (`ESMFOLD2_LANGUAGE_MODEL_PATH`) and device (inherits shared `local_runtime` default / `PROFORGE_DEVICE`) in module settings for local use. The worker runs offline and explicitly attaches the configured ESMC path; it installs or downloads nothing. Local inference acquires the [shared model resource lock](../../docs/local-models.md) from before SDK/model loading through worker process cleanup. Remote settings (`token` / `ESM_API_KEY` and optional `service_url` / `BIOHUB_SERVICE_URL`, default `https://biohub.ai`) belong to the shared **Biohub** settings group; remote requests use a 150-second default `request_timeout`.

## SimpleFold

Separate module `modules.simplefold:module` provides `workbench.simplefold.local` for this slot; see [SimpleFold tool documentation](../simplefold/TOOL.md).
