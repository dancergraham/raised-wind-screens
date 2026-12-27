# Literature gaps

**Draft 0.1.** If you can share or summarise any of these, please open an issue.

Documents that would strengthen the study and that we could not read. Ordered by how much they would change.
"Blocked" = tried and failed. "Not tried" = probably paywalled, or not looked for. Last updated 27 December 2026.

| # | Document | Why it matters here | Status |
|---|---|---|---|
| 1 | Letchford (2001), Wind loads on rectangular signboards and hoardings, J. Wind Eng. Ind. Aerodyn. 89(2), 135-151, doi 10.1016/S0167-6105(00)00068-4 | Closest match to our geometry: elevated panels, with clearance ratio and porosity varied. Would calibrate all our loads | Blocked: repository copy "not publicly available"; only abstract-level descriptions read |
| 2 | Wilson (2004), Oblique, stratified winds about a shelter fence, Parts I and II, J. Appl. Meteorol. 43 | Measured recovery behind a porous fence. Needed: the U/U0 against x/h curve for neutral, perpendicular wind | Blocked: author's PDFs and pages 404, publisher 403 |
| 3 | Bradley & Mulhearn (1983), field measurements behind a porous fence | Second recovery curve, so the turbulence model is not tuned to one experiment | Not tried |
| 4 | EN 1991-1-4, clauses 7.4.1-7.4.3 and 7.11, plus the French National Annex | Design force coefficients for raised panels and porous screens; shelter factors. The 1.80 used here for raised signboards comes from secondary copies | Official text not tried (paywalled) |
| 5 | Fage & Johansen (1927), Flow of air behind an inclined flat plate of infinite span, ARC R&M 1104 / Proc. R. Soc. A | Normal force against angle for a 2D plate, the right check for the steep foils | Blocked: 403 and 502 on the copies found |
| 6 | Najjar & Vanka, 2D and 3D simulations of a normal flat plate | Size of the 2D drag over-prediction | Not tried: read second-hand only |
| 7 | Letchford and co-authors, wind tunnel study of rectangular louvered panels | Loads on slatted screens, a likely next design | Blocked: under permanent embargo in the repository |
| 8 | ESDU data items on flat plates, lattices and porous screens | Standard industry load and wake data | Not tried (subscription). No item numbers confirmed |
| 9 | Lawson, and the LDDC / City of London comfort criteria in original form | Comfort thresholds and gust-equivalent mean. Secondary sources disagree on which threshold set is which | Originals not tried |
| 10 | Arrete du 31 janvier 1986, article 4 (voie engins, voie echelles) | French fire-engine clearance height. We could not confirm the commonly quoted 3.50 m | Blocked: Legifrance 403 |
| 11 | French pedestrian accessibility rules (arrete du 15 janvier 2007) | Pedestrian clearance height in France | Not tried directly; search did not confirm a value |
| 12 | Any wind-tunnel or full-scale study of raised or building-to-building screens at the foot of a tower (Bridgewater Place, Leeds, for example) | Precedent for the target application | No measured effect of raised screens found |

Already usable without help: Nottinghamshire and Kent guidance (2.6 m over a footway), English fire service tables (3.7 m pump, 4.0 m high-reach),
HSE (5.03 m over UK roads), CETU (4.30 m French road clearance). These came from search extracts, not from reading each document in full.

## Added after the literature search (27 December 2026)

Still needed, blocked or paywalled. "DOI unverified" means not confirmed.

| Document | Why | Status |
|---|---|---|
| Kim & Lee (2002), J. Fluids Struct. 16, 317-329, doi 10.1006/jfls.2001.0423 | Porous fence with bottom gap 0 to 0.3 H, measured | Abstract-level only |
| Leeds City Council, Bridgewater Place Wind Monitoring (Oct 2019) with Buro Happold appendix | Built precedent: wing-like baffles over a road, plus screens and canopy | Blocked: 403 |
| Naegeli (1953), Mitt. Schweiz. Anst. Forstl. Versuchsw. 29, 213-266 | Finite-length screens, measured; read only as quoted by Caborn (1957) | Not obtained |
| Everitt (1982), Aeronaut. Q. 33, 90-104, doi 10.1017/S0001925900009318 | Normal plate near a wall: shedding stops below a gap of about 0.55 plate heights | Abstract only |
| Letchford & Holmes (1994), JWEIA 51, 1-27 (DOI unverified) | Free-standing wall loads | Not obtained |
| Zuo, Smith & Mehta (2014), JWEIA 130, 62-74, doi 10.1016/j.jweia.2014.04.005; Smith, Zuo & Mehta (2014), JWEIA 133, 80-91 | Loads on elevated sign panels, tunnel and field | Not obtained |
| Giannoulis et al. (2012), JWEIA 107-108 (DOI unverified) | Permeable elevated panels | Not obtained |
| Gandemer (1979), wind shelters (DOI unverified) | Shelter design for pedestrians | Not obtained |
| Wilson (1987), Boundary-Layer Meteorol. 38, 37-49 | Length needed for a fence to behave as endless; extracts conflict | Blocked: 404 |
| SHRP-H-320 snow fence guide; NCHRP Report 1012 | End effects; sign loads | Blocked: 403 |

Read and usable: Pena et al. (2016) Wind Energ. Sci. 1, 101-114 (full-scale lidar, 3 m x 30 m fence); Meyer et al. (2017) Front. Built Environ. 3:66
(elevated solid sign, normal-force coefficient 1.15 to 1.28); Tobin & Chamorro (2018) Phys. Rev. Fluids 3, 033801; Caborn (1957) Forestry Commission Bulletin 29;
Dawson & Lang (1979) J. Glaciol. 22(88).

Update: Pena et al. (2016), p. 113, quote Wilson's (2004) neutral, perpendicular recovery at z/h = 0.5: speed ratio about 0.48, 0.44, 0.48, 0.64 at
x/h = 2, 4, 6, 10 (porosity 0.45). `validate_wilson.py` scores the closures against it. The original is still wanted for the full curve and the exact z0,
and because these values are read second-hand. Pena's porous case is at 30 degrees to the fence, so it needs an oblique-wind run to compare.

## What the search did not find

No measurements beneath or behind a screen raised by half to twice its own height, and no published use of front-to-back symmetric foils to calm pedestrian wind.
The nearest built precedent found is Bridgewater Place in Leeds, where baffles were hung over a road together with screens and a canopy, so their own effect is not isolated.
