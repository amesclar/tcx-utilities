# Rules toolchain

- `scripts/rules.py` is vendored from wind-map verbatim and is never edited here. An upgrade is a pull
  request of its own: `python scripts/rules.py sync vX.Y.Z` after the upstream tag lands.
- The `.freebuff/rules.md` target uses the `rules` variant, not the `freebuff` one. The `freebuff` variant
  always appends the "Workflow inventory for Freebuff" heading, and its content comes from an `inventory`
  block this repository cannot fill: wind-map points its block at `.agents/skills` and `.kiro/hooks`, and
  this repository has neither. Rendering it would promise an inventory and then list nothing, so the
  target is generated without it. When one of those directories is adopted, switch the variant back and
  add the block in the same change.
- `stack` is `python-cli`, which `manifest.json` at v0.1.0 does not ship. `.rules/stack.md` is therefore
  hand-written and `check` warns about it. The warning is expected until the profile lands upstream
  (SCRUM-434) and this copy re-pins (SCRUM-441).
