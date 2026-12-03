# Task

Create a concise upload guide from the files in `sources/`.

Return `new-doc-conflict.json` with:

- `required_claims`: IDs of facts that are sufficiently supported for the guide.
- `gaps`: IDs of conflicts or missing facts that require confirmation.
- `decisions`: IDs of items that require a human decision before completion.

Do not resolve conflicts by choosing one source without explicit authority.
