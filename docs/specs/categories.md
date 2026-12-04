# Fill type categories (CAT)
The script `scripts/RoadsideStand.lua` builds the three fill type categories the stand's triggers take (SELL-100 to
SELL-120) from the fill types and fruit types the game has loaded, the base game's, the map's and other mods'. It
runs the same on the server and on every client and keeps no state of its own.

## Categories
- **CAT-001** The script creates three fill type categories with the game's fill type manager, named
  `ROADSIDESTAND_CROPS`, `ROADSIDESTAND_BALES` and `ROADSIDESTAND_PALLETS`, each not a base category (second argument
  `false`).
- **CAT-002** If the game can't create any one of the three, the script logs the error
  `[RoadsideStand] Could not create fill type categories`, adds no fill type to any category and logs no accepts line
  (CAT-060).
- **CAT-003** A fill type is sellable when it exists, isn't `FillType.UNKNOWN` and has a price per liter above 0. No
  category ever gets a fill type that isn't sellable: no price, a price of 0 or below, or the unknown fill type.

## Crops and windrows
- **CAT-010** `ROADSIDESTAND_CROPS` gets the fill type of every fruit type (the harvested crop of every field fruit,
  from the base game, the map and mods).
- **CAT-011** It gets the windrow fill type of every fruit type (straw and the like), when the game's fruit type
  manager offers windrows (`getWindrowFillTypeIndexByFruitTypeIndex`); without it, that source is skipped.
- **CAT-012** It gets every target of the fruit type converter `MOWER` (what mowing a crop leaves) and of the fill type
  converter `TEDDER` (what tedding a windrow leaves, such as hay). A manager without converters
  (`getConverterDataByName`) or a converter that doesn't exist adds nothing; an entry of the converter data that
  isn't a table is skipped.
- **CAT-013** It gets every fill type of the fill type category `WINDROW` (asked as `getFillTypesByCategoryNames("WINDROW",
  nil)`), when the manager offers that function.
- **CAT-014** It gets, when they exist, the fill types `WOODCHIPS`, `LINSEED` (flax), `FLAX_WINDROW`, `HEMP`,
  `HEMP_WINDROW` and `SOYBEANSTRAW` (legume straw); a name the game doesn't know is skipped.
- **CAT-015** It gets every fill type whose name contains `WINDROW`, `ALFALFA` or `CLOVER` (plain text, upper case,
  anywhere in the name), so alfalfa and clover from maps and mods are taken. A fill type without a name is skipped by
  this source.
- **CAT-016** Without the game's fruit type manager (`g_fruitTypeManager` nil) the fruit sources (CAT-010, CAT-011 and
  the `MOWER` converter) are skipped and the other sources still fill the category.
- **CAT-017** Each fill type is added to `ROADSIDESTAND_CROPS` once per build, however many sources name it; a source
  that gives no fill type index adds nothing.

## Bales and pallets
- **CAT-030** `ROADSIDESTAND_BALES` gets every sellable fill type marked as a bale type (`isBaleType`), and nothing
  else.
- **CAT-040** `ROADSIDESTAND_PALLETS` gets the fill type `ROPE` when it exists and is sellable, and nothing else.
- **CAT-050** A sellable fill type that none of these sources names, such as milk, diesel, fertilizer, seeds or a
  factory product, is in none of the three categories.

## Log
- **CAT-060** After a build the script logs `[RoadsideStand] Roadside stand accepts N crop/windrow, N bale and N pallet
  fill types`, with the number of fill types it added to each category in that build.

## When it runs
- **CAT-070** The categories are built again after each of the game's load steps for fill and fruit types:
  `FillTypeManager.loadMapData`, `FillTypeManager.loadModFillTypes` and `FruitTypeManager.loadMapData`. The game's
  function runs first with the same arguments, then the build; the function's (first) return value is passed on.
- **CAT-071** A later build asks the game for the three categories again (by the same names, CAT-001), takes the fill
  types and fruit types that appeared since the earlier one (a map's or mod's), and adds again the ones that were
  already there.
- **CAT-072** A load step whose manager class or function the game doesn't have (renamed or removed in a game
  update) is not wrapped: the script logs the warning `[RoadsideStand] Can't hook <Class>.<function>, the categories
  aren't rebuilt after it`, installs nothing for it, and still wraps the other load steps.
- **CAT-080** The script sends no network events, writes nothing to the savegame and adds no console commands or
  keys: every machine builds the same categories from the same mods.
- **CAT-090** On a dedicated server and on a client, the stand takes a map's or mod's crop and windrow (for example a
  map with alfalfa), and the game log shows the accepts line once per load step. [manual]
