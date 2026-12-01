# Rules toolchain

- `scripts/rules.py` is vendored from wind-map verbatim and is never edited here. An upgrade is a pull
  request of its own: `python scripts/rules.py sync vX.Y.Z` after the upstream tag lands.
- The `.freebuff/rules.md` target uses the `rules` variant, not the `freebuff` one. The `freebuff` variant
  always appends the "Workflow inventory for Freebuff" heading, and its content comes from an `inventory`
  block this repository cannot fill: wind-map points its block at `.agents/skills` and `.kiro/hooks`, and
  this repository has neither. Rendering it would promise an inventory and then list nothing, so the
  target is generated without it. When one of those directories is adopted, switch the variant back and
  add the block in the same change.
- `stack` is `python-cli`, which `manifest.json` ships from v0.2.0 on: `.rules/stack.md` is that profile,
  synced and listed in `.rules/upstream.json` beside the core files, so `check` no longer warns about a
  hand-written one (SCRUM-434, SCRUM-441). A gate or a sentence that is wrong belongs upstream in
  `profiles/python-cli.md` and reaches this copy with the next `sync vX.Y.Z`, never as an edit here.
