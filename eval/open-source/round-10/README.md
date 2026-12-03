# Open-Source Machine Learning And Model Systems Benchmark: Round 10

This round applies the source-constrained DocOps Lite task to 12 projects across
training, inference, model serving, and ML lifecycle systems.

## Projects

PyTorch, TensorFlow, scikit-learn, Keras, Transformers, llama.cpp, Ray, MLflow, BentoML, XGBoost, Apache MXNet, Lightning.

Every project is fixed to an immutable commit. License files at those commits
were fetched and screened; projects without a standard open-source license or a
stable GitHub evidence source were replaced before inclusion.

## Evidence Rule

Only repository files listed in `manifest.json` may support a guide. Root
overviews plus conventionally named repository-local install, build, or getting
started files were included where found. The `evidence_gate` still requires all
ten slots for `release_ready`; linked external sites are not evidence. Product
execution and blind human review remain `not_run`.

## Run

```bash
python3 eval/open-source/run_benchmark.py \
  --manifest eval/open-source/round-10/manifest.json \
  --output-root eval/open-source/round-10
python3 eval/open-source/summarize_rounds.py
```

The expected source-constrained result is 0 `release_ready` and 12
`evidence_blocked`.
