# Mod package (MOD)
What modDesc.xml tells the game about the mod, what the README and the ModHub sheet tell players, and what the
built zip contains. The mod adds one placeable, a roadside selling stand built from the base-game Farmers Market
(US), and one script that decides what the stand accepts.

## modDesc
- **MOD-010** The mod list shows the title "Roadside Stand" and the author "DTM Mods, Fennell".
- **MOD-020** modDesc.xml has descVersion 116 (the current game version; GIANTS TestRunner 0.9.24 accepts only 116).
- **MOD-030** The mod declares multiplayer support (`<multiplayer supported="true">`), so it runs on a dedicated
  server.
- **MOD-040** The mod icon is `icon_roadsideStand.dds`: 512x512, DXT1, without mipmaps.
- **MOD-050** The mod adds exactly one store item, `placeables/roadsideStand.xml`, and loads exactly one script,
  `scripts/RoadsideStand.lua`, as an extra source file; it registers no specializations and no placeable or vehicle
  types of its own.
- **MOD-060** The mod has one l10n text, `shopItem_roadsideStand`, English "Roadside Stand" (the shop name, STORE-010).
  It adds no input bindings, actions or console commands.

## Description
- **MOD-100** The English and the German description start with GIANTS' placeable template, in this order: category,
  price, monthly upkeep ("Category", "Price", "Monthly upkeep"; "Kategorie", "Preis", "Monatliche Unterhaltskosten").
- **MOD-110** The template's figures match the store data (STORE-020, STORE-030): English "Selling Points",
  "$100,000", "none"; German "Verkaufsstellen", "100.000 €", "keine".
- **MOD-120** The English description and the README list what the stand accepts, and each named good has its
  source in the script (CAT area): field crops, windrows (grass, hay, straw, alfalfa, clover, flax, hemp, legume
  straw; also ones added by the map and other mods), bales, wood chips and rope pallets, and nothing else (no milk,
  other products, fuel or inputs).
- **MOD-130** The English description and the README say the stand pays 100% of the base price and that the price,
  lowered by flooding it with one crop, recovers over 48 in-game hours; the README gives the price as 100,000. These
  figures match the placeable XML (SELL-020, SELL-030, STORE-030).
- **MOD-140** Both descriptions end with the changelog, newest version first; the first entry is the current version
  in modDesc.xml.
- **MOD-150** No modder name (Fennell, PropaineX) appears in the descriptions, the title or the texts of the
  placeable XML; the author field is the only place.

## README and ModHub sheet
- **MOD-160** The ModHub upload sheet (`modhub/README.md`) gives the English and the German description exactly as
  in modDesc.xml, without the changelog.
- **MOD-170** The README tells players to put `FS25_RoadsideStand.zip` into their mods folder and, in multiplayer, to
  install it on the server and on every player's game.
- **MOD-180** The ModHub sheet's version is the version in modDesc.xml, and its "Before uploading" notes name the
  mod's own languages as they are: the title and the shop name English only, the description English and German.
- **MOD-190** The README's patch notes and `PATCH_NOTES.md` list the same versions, newest first, and the first one is
  the version in modDesc.xml.

## The zip
- **MOD-200** build.yml sets no `zip-name`, so the build's zip is named after the repository, `FS25_RoadsideStand.zip`,
  the name players and savegames already know (MOD-170).
- **MOD-210** Every file the mod's XML and i3d name without `$data` exists in the mod: the icon, the placeable XML, the
  i3d, its shapes file (`roadsideStand.i3d.shapes`) and the script. Everything else loads from the base game: every
  texture and reference model the i3d names, the shop image, the props, the unload pit and the marker icons.
