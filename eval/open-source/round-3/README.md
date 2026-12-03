# Open-Source Game Engine Benchmark: Round 3

This round applies the same source-constrained DocOps Lite task to 12 game
engines and game-development frameworks. It is independent from rounds 1 and
2 and does not replace their artifacts.

## Scope

| Area | Projects |
|---|---|
| General-purpose and editor engines | Godot, Open 3D Engine, Stride, Cocos Engine, GDevelop |
| Code-first native frameworks | Bevy, Panda3D, MonoGame, libGDX, LOVE |
| Web engines | Phaser, PlayCanvas Engine |

Every project is fixed to an immutable repository commit. Inclusion requires
an open-source license with redistribution rights. Defold was considered but
excluded because its custom license prohibits commercializing a derivative as
a game-engine product.

## Evidence Rule

Only files listed for a project in `manifest.json` may support its quickstart.
Links from those files do not authorize the linked page. A project is
`evidence_blocked` when the pinned sources omit any required prerequisite,
input, command, success signal, or recovery boundary.

Some successful outputs deliberately stop at an engine build rather than
claiming that a game ran. The guide title and termination condition state that
boundary explicitly.

## Run

```bash
python3 eval/open-source/run_benchmark.py \
  --manifest eval/open-source/round-3/manifest.json
python3 eval/open-source/summarize_rounds.py
```

Runtime product execution and blind human review are not part of this run and
remain `not_run`.
