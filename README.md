# Raised wind screens

> **DRAFT 0.1.** Simulation results that have not been peer reviewed or measured. Not for design use.

Can a porous screen or an aerofoil, raised so that people can walk beneath it, shelter the area downwind?

**Short answer:** use a porous fence on the ground wherever one can stand. A short porous screen raised about 2.2 m shelters the area behind it but speeds up the passage beneath. A foil calms the passage and does little for the area behind.

- [Interactive explainer](https://dancergraham.github.io/raised-wind-screens/)
- [Article](https://dancergraham.github.io/raised-wind-screens/article.html) ([PDF](docs/article.pdf))
- [Data](data/) and its [data dictionary](data/README.md)
- [Literature we could not get, and gaps we found](literature-gaps.md)

## How far to trust it

- The turbulence model overstates shelter by about 5 points against four measured points behind a ground fence (Wilson 2004, as quoted by Peña et al. 2016).
- We found no measurements of a screen raised by half to twice its own height. Those results are predictions.
- Oblique wind, gusts, tall buildings and design loads are not covered.
- The simulations, analysis and text were produced by an AI agent (Claude Opus 5.6, in Claude Code) directed by the repository owner. They have not yet had a line-by-line human check.

## Reproduce it

You need [uv](https://docs.astral.sh/uv/). For the simulations you also need Docker. Python packages are locked in `uv.lock` and OpenFOAM v2412 is pinned by image digest.

**1. Rebuild the article and website from the shared data** (seconds, no simulation)

```bash
uv sync --frozen
uv run pytest
uv run python tools/build.py
```

**2. Rebuild the shared data from the raw solver results.** Download `raw-results.zip` from the [release](https://github.com/dancergraham/raised-wind-screens/releases) and unpack it at the top of the repository. It fills `sim/runs`, `sim/runs3d` and `sim/runs_baseline`.

```bash
unzip raw-results.zip
(cd sim && uv run python validate_wilson.py)
uv run python tools/export_data.py
git diff --stat data docs      # should show no change
```

**3. Run real simulations again.** Use a *fresh clone without the raw results*: finished cases are skipped, so a check beside them would prove nothing.

```bash
source sim/start_openfoam.sh   # starts a container named rws-openfoam
cd sim && uv run python reproduce_check.py
```

This runs an endless screen, a 2D foil and a short 3D case, and compares them with `data/cases.csv`. Delete `sim/runs` and `sim/runs3d` before going on to the full sweeps. When finished, remove the container with `docker rm -f rws-openfoam`.

## Which script makes what

Run these from `sim/`. Most take the number of parallel workers as the first argument.

| Script | Runs | Used for |
|---|---|---|
| `sweep_gap.py` | Foils and porous screens at 2.2 m headroom, ground fences | Main 2D set |
| `sweep_headroom.py` | Porous screens at 3 to 5.5 m | Headroom table |
| `sweep_shallow.py` | Foils at 8 to 20° down, up to 3.7 m headroom | Explorer |
| `sweep_profile.py`, `sweep_reverse.py` | Other sections; reversed wind | Section table |
| `robust.py`, `fine_L1.py`, `fine.py` | Finer meshes and k-ω SST | Mesh and model check |
| `finite.py` | Porous screens and fences of finite length, 3D | Length table and widget |
| `finite_foil.py`, `foil_q75.py` | Foil as a body force, 3D | Short-foil estimate |
| `finite_checks.py`, `lid.py` | Full-width screen, empty domain, SST; domain height | 3D and ceiling checks |
| `run_validation.py`, `validate_wilson.py` | Ground fence with four turbulence models | Validation table |
| `foilcase.py`, `post.py`, `collect.py`, `finite_post.py` | Libraries: case set-up and analysis | All of the above |

`tools/export_data.py` turns raw results into `data/`; `tools/build.py` turns `data/`, `paper/` and `site/` into `docs/`. Files in `docs/` are generated: edit the sources instead. `sim/fig_fields.py` (needs raw results) and `tools/fig_length.py` draw the two article figures.

The full set took one to two hours on a 14-core laptop.

## Cite, reuse, contribute

See [CITATION.cff](CITATION.cff). Code is under the [MIT licence](LICENSE); text, figures and data are under [CC BY 4.0](LICENSE-DATA). The bundled Familjen Grotesk font is under the [SIL Open Font License](docs/assets/OFL.txt). Corrections, and above all measurements, are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).

**Before the draft label comes off:** human review of the article and code, author names and ORCIDs, an archived release with a DOI, and ideally one comparison with measurements of a raised screen.
