# Shop entry (STORE)
How the stand appears in the shop: name, brand, category, price and upkeep. The values live in the `<storeData>` of
`placeables/roadsideStand.xml`.

## Name and category
- **STORE-010** The shop lists the stand by the mod's l10n text `shopItem_roadsideStand` ("Roadside Stand", MOD-060),
  brand NONE, species PLACEABLE, with the game's selling point function line (`$l10n_function_sellingPoint`), so the
  game translates it.
- **STORE-020** It is in the shop category Selling Points (`sellingPoints`); the construction brush lists it as a
  placeable under the brush category `production`, tab `sellingPoints`.

## Price and image
- **STORE-030** The price is 100,000 and the daily upkeep 0 (no upkeep); the lifetime is 1000. It can be sold, shows
  in the shop and is shown at rotation 0.
- **STORE-040** The shop image is the base game's Farmers Market (US) image,
  `$data/placeables/mapUS/farmersMarketUS/store_farmersMarketUS.png`; the mod ships no shop image of its own.
- **STORE-050** The shop shows the stand with that image and the name "Roadside Stand". [manual]
