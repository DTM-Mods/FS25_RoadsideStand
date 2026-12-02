# Selling station (SELL)
What the stand buys and how it pays: the `<sellingStation>` of `placeables/roadsideStand.xml`. The game's selling
station does the selling; the mod chooses which fill type categories each trigger takes, and the script builds those
categories (CAT area).

## Price
- **SELL-010** The stand appears in the game's statistics (`appearsOnStats`) and doesn't support extensions.
- **SELL-020** Selling 100,000 liters of one fill type lowers its price fully (`litersForFullPriceDrop` 100000), and
  the price recovers over 48 in-game hours (`fullPriceRecoverHours` 48).
- **SELL-030** All three triggers pay 100% of the base price (`priceScale` 1.0).

## Triggers
- **SELL-100** The pit (unload trigger, exact fill root node `exactFillNodeGrain`, AI unload node
  `unloadTriggerAINode`) takes only the category `ROADSIDESTAND_CROPS`: field crops, windrows and wood chips.
- **SELL-110** The pallet trigger (`palletTrigger`) takes the categories `ROADSIDESTAND_CROPS` and
  `ROADSIDESTAND_PALLETS`: every crop, windrow and wood chip fill type of the pit, and rope, brought on pallets.
- **SELL-120** The bale trigger (`baleTrigger`) takes only the category `ROADSIDESTAND_BALES` and removes sold bales at
  10,000 liters per second.
- **SELL-130** The triggers name no other category or fill type: their categories are exactly the three the script
  builds (CAT-001), so anything outside them is refused.
- **SELL-140** The pit and the bale zone are on the same lane: in the i3d the pit (`exactFillNodeGrain`) and the bale
  and pallet triggers (one spot, `baleTrigger` and `palletTrigger`) sit on the same x line, 11 m apart.
- **SELL-150** Tipping wheat into the pit and dropping a straw bale and a rope pallet in the bale zone sells them at
  the full price; a milk trailer or a fuel pallet is refused. [manual]

## Fill planes and sound
- **SELL-200** It has 16 simple fill planes, one per fill type: spring onion, potato, long grain rice, rice, chili
  (`CHILLI`), sugar, parsnip, spinach, olive, grape, carrot, enoki, garlic, tomato, strawberry and oyster (nodes `fillplane_*`).
- **SELL-210** Its idle sound is the game's `farmersMarketIndoor` at volume scale 3.
