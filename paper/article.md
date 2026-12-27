# Raised wind screens and foils as shelter: a simulation study

**Draft 0.1, 27 December 2026. Not peer reviewed.** The simulations, analysis and text were produced by an AI agent (Claude Opus 5.6, in Claude Code) directed by the repository owner. The text has not yet had a line-by-line human check.

## Abstract

A porous fence standing on the ground is a well-known way to shelter people from wind. Some sites cannot have one, because people or vehicles must pass. We used Reynolds-averaged simulations to ask whether a porous screen or a solid aerofoil raised above head height can shelter the area behind it, and what it does to the passage beneath. Neither does both jobs. A porous screen 2 m tall, 10 m long and raised 2.2 m cuts the mean wind 10 m behind its middle by {{abs raised_g2.2_h2_s10 shelter_10m}}, but speeds up the passage by {{abs raised_g2.2_h2_s10 speedup_under}}. The same screen made endless gives no shelter at that distance. At 3.7 m headroom the 10 m screen makes the wind there {{abs raised_g3.7_h2_s10 shelter_10m}} faster. A shallow foil does the opposite: it calms the passage by up to {{abs rng_prof_6412_c2_a-15_L0 speedup_under}} for much less load, but gives little shelter behind, and we estimate that a short one gives almost none. The model overstates shelter behind a measured ground fence by about 5 points. We found no measurements for screens raised this high, so the raised-screen results are predictions to be tested.

## 1. Question and scope

Ground screens are taken as the default, being the cheapest and, as shown below, the most effective. A raised screen is of interest where the footprint must be minimal or nil: over a right of way, an emergency route, or a gap between two buildings.

We ask three things of each design. How much does it slow the wind at pedestrian height behind it? How much does it speed up the wind in the passage beneath? What load does it put on its supports?

All cases are in open, flat ground with the wind square to the screen. Many real sites are at the foot of tall buildings, where the flow comes down the face and round the corners. These results do not carry over to that case, which needs its own study.

## 2. Method

**Wind.** A neutral atmospheric boundary layer with roughness length 0.01 m and 10 m/s at 10 m height.

**Measure.** Shelter is one minus the ratio of mean wind speed to its undisturbed value at the same place, averaged from 0.5 to 2 m above ground. We report it as a change in wind, so −14% is calmer and +8% is windier. The passage figure is the highest value of the same average directly beneath the screen. Loads are per metre of span in the reference wind. Moment is about the ground below the middle of the screen or foil.

**Porous screens.** The screen is a zone that removes momentum, with a pressure loss of 2.4 ρU². Loads come from the momentum removed.

**Foils.** These are meshed as solid bodies, with chords of 0.5 to 3 m. Most are NACA 4412 sections. We also ran NACA 0012 and 6412, a thin flat plate, and parabolic arches that are the same front to back.

**Endless screens.** We used OpenFOAM v2412 in two dimensions with the unsteady solver pimpleFoam and the RNG k-ε model [@yakhot1992]. Each run covers 30 s, and the last 15 s are averaged. The domain is 85 m long and 30 m high.

**Finite screens.** We used the steady solver simpleFoam in three dimensions on a hexahedral mesh, modelling half the screen with symmetry at mid-span and 30 m of clear air beyond the end.

**Short foils.** We have not meshed a foil in three dimensions. Instead its two-dimensional drag and lift were applied to the air as a body force. For an endless foil this gives only about 60% of the shelter found with the real shape at 10 m, so we use it only for the *difference* that free ends make, and add that to the real endless foil. For the 10 m foil we assumed a quarter of the lift is lost. Rows built this way are marked as estimates and are good to a few points at best.

## 3. Results

### 3.1 Free ends help a porous screen and hurt a foil

{{table length}}

Table: Change in mean wind, and loads, by length. Raised porous screens and ground fences are 2 m tall. The foil has a 2 m chord and is tilted 15° down. Endless porous rows use a 120 m domain height. Foil loads are the endless values, so they are upper bounds for the short foils.

![Change in wind 10 m behind the middle of each design, by length. Only computed lengths are shown.](fig-length.png)

Under an endless raised screen, air is forced through the opening as a jet, which reaches pedestrian height just where shelter is wanted. When the screen is short, some of that air escapes round the ends instead. The jet weakens and shelter improves. This gain appears with a second turbulence model too: with k-ω SST [@menter1994] the wind 10 m behind goes from {{pct sst_raised_g2.2_h2_inf shelter_10m}} endless to {{pct sst_raised_g2.2_h2_s10 shelter_10m}} at 10 m long.

A foil turns air downwards, which makes lift. With free ends it trails a pair of vortices, as any wing does, and these bring faster air towards the ground. On our estimate a 10 m foil changes the wind 10 m behind its middle by {{est 10 middle 10}}, and by {{est 10 whole_length 10}} averaged over its length.

### 3.2 More headroom does not lift the fast air out of reach

{{table headroom}}

Table: Endless porous screens 2 m tall at different headrooms, 30 m domain height.

The speed-up beneath the screen barely falls as it is raised, while the shelter further back disappears. We had expected that a taller screen in proportion to its gap would do better. It did not.

![Mean wind speed relative to undisturbed, for a ground fence, the same screen raised to 2.2 m, and a foil tilted 15° down.](fields.png)

### 3.3 A level, cambered foil works in both wind directions

{{table sections}}

Table: Foil sections, 2 m chord, endless, 2.2 m headroom. Reversed-wind values marked "same" follow from symmetry and were not run.

More camber calms the passage more. A thin flat plate at 15° speeds it up. A foil tilted down for one wind is tilted up for the opposite one, and then speeds up the passage by {{abs rng_rev_g2.2_c1_a-15_L0 speedup_under}} to {{abs rng_rev_g2.2_c2_a-15_L0 speedup_under}}. Mounting a cambered foil level avoids this. The arch with a 12% rise matches the NACA 4412 tilted 8° down, with similar drag and less uplift.

For tilted foils much of the moment comes from uplift acting ahead of the post, and a post placed further forward would reduce it. A foil spanning between two walls has no ground moment, but its anchors must carry the uplift, and a light lifting span needs a flutter check. We have not simulated that case.

## 4. How far to trust the results

**Validation.** The only close measurements we could use are for a porous fence on the ground. {{table wilson}}

Table: Wind speed relative to upwind behind a porous ground fence at half its height, by distance in fence heights. Measured values are Wilson's [@wilson2004] as quoted by Peña et al. [@pena2016].

The RNG model makes the wind too slow by 4 to 9 points. Realizable k-ε scores slightly better. RNG was kept because the main runs already used it and the gap is small. Shelter of 5% or less, which includes most foils at 10 m, is therefore not proven. The passage results have no measured counterpart at all.

**Mesh and model.** In two dimensions, shelter at 10 m changes by 3 points or less on a finer mesh or with k-ω SST. Both models rest on the same basic assumptions. The three-dimensional mesh reproduces the endless screen when the screen fills its width and leaves an empty domain undisturbed, but it has not been refined.

**Domain height.** A 30 m ceiling squeezes the flow over an endless screen. Raising it to 120 m adds up to 2 points of shelter within 10 m and up to 4 points at 30 to 40 m. A 240 m ceiling gives the same as 120 m. The order of the porous designs does not change. Foils were not retested, and all unsteady two-dimensional results here use 30 m.

**Loads.** Force coefficients of steep foils come out at 2.3 to 3.1. Tests of raised solid sign panels give 1.15 to 1.28 for wind square on [@meyer2017]. Those panels have ends, but real loads would be well below ours. None of these are design loads.

**Not covered.** Oblique wind, gusts, buildings, and any structural or comfort assessment.

## 5. Corrections made along the way

We record these because they changed the conclusions.

- An early version claimed that shallow foils reduce gusts by 12 to 13%. The effect came entirely from the turbulence model and not from resolved motion, so the claim was withdrawn.
- An early version said a short foil makes the area behind it clearly windier. The simplified model overstated the effect. The corrected estimate is close to neutral behind the middle at 10 m.
- The 30 m ceiling was found when a second AI agent reviewed the set-up, and is corrected in the endless porous rows of the first table.

## 6. What would test this best

1. Wind tunnel or field measurements beneath and behind a porous screen raised by about its own height, at two or more lengths.
2. A level, cambered foil meshed fully in three dimensions, both free-standing and between two walls.
3. Oblique wind, and large-eddy simulation with realistic inflow for gusts.

## Data and code

Everything needed to check or repeat this study is in the [repository](https://github.com/dancergraham/raised-wind-screens): code, a pinned environment, tidy data and, attached to the release, the raw solver results. Tables and quoted case values in this article are filled in from the data files when it is built.

## References

{{references}}
