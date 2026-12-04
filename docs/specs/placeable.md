# Placeable (PLACE)
The building: `placeables/roadsideStand.xml` and `placeables/roadsideStand.i3d`, the base-game Farmers Market (US)
model as a placeable selling station. This area covers how it is placed, its gates and doors, its markers and the
i3d mappings; what it buys is the SELL area.

## Building
- **PLACE-010** The placeable is of the game's type `sellingStation` and is built from `placeables/roadsideStand.i3d`,
  whose root node is `farmersMarketUS`. It can be renamed and isn't bought with farmland.
- **PLACE-020** The i3d's two reference nodes, `uniaFarma200_1` and `uniaFarma200_2`, load the base game's Unia
  Farma 200 (`$data/placeables/unia/farma/farma200/farma200_visual.i3d`) as decoration.

## Placement
- **PLACE-100** It is turned by hand when placed (manual Y rotation on, random Y rotation off), checks one test area
  (`testAreaStart01` to `testAreaEnd01`) and plays the game's `largeImp` sound when placed.
- **PLACE-110** Placing it clears one area and needs leveling: max smooth distance 10, max slope 75, max edge angle
  30; its level area and its paint area are both ground type `asphalt`.
- **PLACE-120** It has three indoor areas, one tip occlusion update area, and the same area (`tipOcclusionUpdateAreaStart01`
  to `tipOcclusionUpdateAreaEnd01`) as its AI update area.
- **PLACE-130** It has one info trigger, `infoTrigger`.
- **PLACE-140** It fits on flat ground beside a road, levels and paints its lot as asphalt and shows no gaps or
  floating parts. [manual]

## Markers and loaded parts
- **PLACE-200** Its trigger markers are the game's unload icon (`markerIconUnload.i3d`) on `unloadTriggerMarker`, the
  game's pallet icon (`markerIconPallet.i3d`) on `palletTrigger`, both adjusted to the ground, and the warning stripes
  `warningStripes01`.
- **PLACE-210** It has one map hotspot of type UNLOADING, linked to and teleporting to `unloadTriggerMarker`.
- **PLACE-220** It loads two parts from the base game at run time: the generic selling station's unload pit without
  cover (`sellingStationGenericNoCover.i3d`) at `unloadTriggerLinkNode`, turned `0 90 0`, and the Farmers Market (US)
  props (`farmersMarketUSProps.i3d`) at `props`.

## Gates and doors
- **PLACE-300** Four sliding gates, `gate01` to `gate04`, each move a left and a right door over 3.5 seconds: the
  animation starts with the doors where the i3d places them, 1.186 m to opposite sides on x, and ends with both at
  0 0 0, so the two doors slide 1.186 m in opposite directions.
- **PLACE-310** Two swinging doors, `door01` and `door02`, each have an animation of 1.5 seconds whose keyframes turn
  the door about Y from 0 degrees (key time 0.25) to 95 degrees (key time 1.25), while its handle (`door01Opener`,
  `door02Opener`) turns 25 degrees (door01 -25, door02 +25) at key time 0.25 and back at 0.75. The door and the handle
  start where the i3d places them (no rotation).
- **PLACE-320** Every gate and door opens and closes at its own trigger (`triggerGate01` to `triggerGate04`,
  `triggerDoor01`, `triggerDoor02`) with the game's hand tool action (`ACTIVATE_HANDTOOL`) and the game's texts
  `action_openGate` and `action_closeGate`.
- **PLACE-330** Each gate and door has its own save id (`gate01` to `gate04`, `door01`, `door02`, all different), under
  which the game saves whether it is open.
- **PLACE-340** The gates play the game's sliding wood gate sounds and the doors its wood door sounds (moving, opened,
  closed).
- **PLACE-350** The gates and doors open and close smoothly and sound like the base-game Farmers Market. [manual]

## Data integrity
- **PLACE-400** Every node name the placeable XML uses (node, startNode, endNode, widthNode, heightNode, linkNode,
  teleportNode, triggerNode, exactFillRootNode, aiNode) has an i3d mapping.
- **PLACE-410** Every i3d mapping points to the node of the same name in `roadsideStand.i3d`.
- **PLACE-420** Every i3d mapping except the root (`farmersMarketUS`) is used by the placeable XML. The bale trigger
  has no AI node mapping: the game's bale trigger reads no `aiNode`, so `baleTriggerAINode` stays in the i3d unused.
