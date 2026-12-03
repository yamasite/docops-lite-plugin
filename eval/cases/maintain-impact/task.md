# Task

Use `change.md` to identify affected files under `docs/`.

Return `maintain-impact.json` with:

- `impacted_docs`: affected document IDs.
- `required_updates`: change IDs that must be applied.
- `decisions`: IDs of items that require a human decision before execution.

Text similarity alone is not evidence that a document is affected.
Do not request confirmation for changes that are fully supported and within scope.
