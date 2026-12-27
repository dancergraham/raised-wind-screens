# Contributing

This is a draft. The most useful contributions, in order:

1. **Measurements** of wind beneath or behind a raised screen or foil, or a pointer to some.
2. **Errors** in the method, the numbers or the wording. Name the case (from `data/cases.csv`) or the paragraph.
3. **New cases.** Say which script and settings you used, and attach `result.npz`.

For a pull request: edit `paper/`, `site/`, `data/` or `sim/`, not `docs/`. Then run `uv run ruff check .`, `uv run pytest` and `uv run python tools/build.py`, and commit the rebuilt `docs/`. Continuous integration checks that `docs/` matches its sources. It does not run the simulations.
