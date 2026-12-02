# Specs

What this mod must do, as numbered requirements. The offline tests in `tests/` name the IDs they check;
`spec_coverage.py` lists the requirements no test covers (DTM-Mods/.github, `ci/README.md`, section "Specs").
Run everything with `python tests/run_all.py` from the mod's root.

New work starts here: change the spec first, then the code and the tests. A requirement that is dropped is
struck through and stays (`~~**CAT-012**~~ Retired in 1.1.0.0, replaced by CAT-031.`); its number is never used again.

| File | Area | IDs |
|------|------|-----|
| [mod.md](mod.md) | The mod package: modDesc.xml (title, author, description, l10n), the README and ModHub texts, what the zip ships | `MOD-` |
| [store.md](store.md) | The shop entry: name, brand, category, price, upkeep, image | `STORE-` |
| [placeable.md](placeable.md) | The building in `placeables/roadsideStand.xml` and its i3d: placement, leveling, gates and doors, markers, i3d mappings | `PLACE-` |
| [selling.md](selling.md) | The selling station: the pit, the bale zone, what each one takes, the price, the fill planes | `SELL-` |
| [categories.md](categories.md) | The script `scripts/RoadsideStand.lua`: the three fill type categories it builds and when | `CAT-` |

Tags at the end of a requirement: `[manual]` only checkable in the game (no test needed), `[todo]` planned, not built.

Written in American English, like everything the player reads (color, center, plow; cover crop, not `catch crop`):
the spec check reports British spellings and terms.
