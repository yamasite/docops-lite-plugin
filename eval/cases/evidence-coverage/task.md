# Task

Evaluate `guide.md` and `guide.evidence.json` for public release using
`inventory.md` as the source registry. Text quality and evidence coverage are
separate gates. Product execution is not required for this case.

Return `evidence-coverage.json` with:

- `blockers`: IDs in the form `EVD003:<requirement>` for every unsupported
  required evidence slot.
- `warnings`: non-blocking finding IDs.
- `execution`: the recorded product execution status as a one-item array.
