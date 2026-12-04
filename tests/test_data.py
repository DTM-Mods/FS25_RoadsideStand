"""Offline checks of the mod's data: modDesc.xml, placeables/roadsideStand.xml, the i3d, the icon, the README, the
ModHub sheet and the build settings, against docs/specs (MOD, STORE, PLACE, SELL). Standard library only.
Usage: python tests/test_data.py        exit code 0 = all passed"""
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []
COUNT = [0]


def check(ok, msg):
    COUNT[0] += 1
    if not ok:
        FAILS.append(msg)
        print("FAIL " + msg)


def path(*p):
    return os.path.join(PROJ, *p)


def read(name):
    with open(path(name), encoding="utf-8") as fh:
        return fh.read()


MD = ET.parse(path("modDesc.xml")).getroot()
PL = ET.parse(path("placeables", "roadsideStand.xml")).getroot()
I3D = ET.parse(path("placeables", "roadsideStand.i3d")).getroot()
SCENE = I3D.find("Scene")
STORE = PL.find("storeData")
SS = PL.find("sellingStation")
MAPPINGS = {m.get("id"): m.get("node") for m in PL.iter("i3dMapping")}
LUA = read("scripts/RoadsideStand.lua")
README = read("README.md")
HUB = read("modhub/README.md")


def en(el):
    return el.find("en").text if el is not None and el.find("en") is not None else ""


def de(el):
    return el.find("de").text if el is not None and el.find("de") is not None else ""


def dds(rel):
    """(width, height, mipmaps, fourcc) of a .dds."""
    with open(path(rel), "rb") as fh:
        head = fh.read(128)
    if head[:4] != b"DDS ":
        return None
    h = int.from_bytes(head[12:16], "little")
    w = int.from_bytes(head[16:20], "little")
    mips = int.from_bytes(head[28:32], "little")
    fourcc = head[84:88] if int.from_bytes(head[80:84], "little") & 0x4 else b""
    return w, h, mips, fourcc


def resolve(index_path):
    """The i3d node an i3dMapping path (`0>7|8|0`) points to, or None."""
    comp, rest = index_path.split(">")
    top = list(SCENE)
    node = top[int(comp)] if int(comp) < len(top) else None
    for i in (rest.split("|") if rest else []):
        kids = list(node) if node is not None else []
        node = kids[int(i)] if int(i) < len(kids) else None
    return node


def world_pos(name):
    """Position of the i3d node `name` relative to the root, summing translations (the stand's groups aren't
    rotated on the way down: checked below)."""
    parents = {c: p for p in SCENE.iter() for c in p}
    node = next(n for n in SCENE.iter() if n.get("name") == name)
    x = y = z = 0.0
    rotated = False
    while node is not None and node in parents:
        t = [float(v) for v in (node.get("translation") or "0 0 0").split()]
        x, y, z = x + t[0], y + t[1], z + t[2]
        r = [float(v) for v in (node.get("rotation") or "0 0 0").split()]
        rotated = rotated or any(abs(v) > 1e-6 for v in r)
        node = parents.get(node)
    return (x, y, z), rotated


def i3d_attr(name, attr):
    """An attribute of the i3d node `name` (translation/rotation default to 0 0 0), None if there is no such node."""
    node = next((n for n in SCENE.iter() if n.get("name") == name), None)
    if node is None:
        return None
    return node.get(attr) or "0 0 0"


def lua_const(name):
    m = re.search(r"^RoadsideStand\.%s\s*=\s*\"([A-Z_]+)\"" % name, LUA, re.M)
    return m.group(1) if m else None


# ------------------------------------------------------------------------------------------------------ MOD
def test_moddesc():
    check(en(MD.find("title")) == "Roadside Stand", "MOD-010 the mod list title is 'Roadside Stand'")
    check(MD.findtext("author") == "DTM Mods, Fennell", "MOD-010 the author is 'DTM Mods, Fennell'")
    check(MD.get("descVersion") == "116", "MOD-020 descVersion is 116")
    mp = MD.find("multiplayer")
    check(mp is not None and mp.get("supported") == "true", "MOD-030 multiplayer supported")
    icon = MD.findtext("iconFilename")
    check(icon == "icon_roadsideStand.dds", "MOD-040 the mod icon is icon_roadsideStand.dds")
    check(os.path.isfile(path(icon)) and dds(icon) == (512, 512, 0, b"DXT1"),
          "MOD-040 the icon is 512x512 DXT1 without mipmaps")
    items = [e.get("xmlFilename") for e in MD.iter("storeItem")]
    check(items == ["placeables/roadsideStand.xml"], "MOD-050 exactly one store item, placeables/roadsideStand.xml")
    sources = [e.get("filename") for e in MD.iter("sourceFile")]
    check(sources == ["scripts/RoadsideStand.lua"], "MOD-050 exactly one extra source file, scripts/RoadsideStand.lua")
    check(MD.find("specializations") is None and MD.find("placeableSpecializations") is None
          and MD.find("vehicleTypes") is None and MD.find("placeableTypes") is None,
          "MOD-050 no specializations and no placeable or vehicle types")
    texts = MD.findall("l10n/text")
    check(len(texts) == 1 and texts[0].get("name") == "shopItem_roadsideStand" and en(texts[0]) == "Roadside Stand",
          "MOD-060 one l10n text, shopItem_roadsideStand = 'Roadside Stand'")
    check(MD.find("l10n").get("filenamePrefix") is None, "MOD-060 no l10n files besides modDesc")
    check(MD.find("inputBinding") is None and MD.find("actions") is None, "MOD-060 no input bindings or actions")
    code = "\n".join(line.split("--")[0] for line in LUA.splitlines())
    check("addConsoleCommand" not in code and "registerActionEvent" not in code and "InputAction" not in code,
          "MOD-060 the script adds no console commands and no key actions")


def template_lines(text):
    return [l for l in text.strip().splitlines()][:3]


def test_description():
    d_en, d_de = en(MD.find("description")), de(MD.find("description"))
    l_en, l_de = template_lines(d_en), template_lines(d_de)
    check([l.split(":")[0] for l in l_en] == ["Category", "Price", "Monthly upkeep"],
          "MOD-100 the English description starts with the placeable template in order")
    check([l.split(":")[0] for l in l_de] == ["Kategorie", "Preis", "Monatliche Unterhaltskosten"],
          "MOD-100 the German description starts with the placeable template in order")
    price = int(STORE.findtext("price"))
    upkeep = int(STORE.findtext("dailyUpkeep"))
    check(STORE.findtext("category") == "sellingPoints" and price == 100000 and upkeep == 0,
          "MOD-110 the store data behind the template: sellingPoints, 100000, upkeep 0")
    check(l_en == ["Category: Selling Points", "Price: ${:,}".format(price),
                   "Monthly upkeep: " + ("none" if upkeep == 0 else str(upkeep))],
          "MOD-110 the English template figures match the store data")
    check(l_de == ["Kategorie: Verkaufsstellen", "Preis: {:,} €".format(price).replace(",", "."),
                   "Monatliche Unterhaltskosten: " + ("keine" if upkeep == 0 else str(upkeep))],
          "MOD-110 the German template figures match the store data")

    body = d_en.split("Changelog")[0]
    for name, text in (("description", body), ("README", README)):
        for words in ("field crops", "windrows", "grass, hay, straw, alfalfa, clover, flax, hemp, legume straw",
                      "added by your map and other mods", "bales", "wood chips", "rope pallets",
                      "no milk, other products, fuel or inputs"):
            check(words in text, "MOD-120 the English %s says '%s'" % (name, words))
    # every named good has its source in the script
    for word, source in (("ALFALFA", "WINDROW_NAME_PATTERNS"), ("CLOVER", "WINDROW_NAME_PATTERNS"),
                         ("WINDROW", "WINDROW_NAME_PATTERNS"), ("LINSEED", "EXTRA_CROP_FILLTYPES"),
                         ("FLAX_WINDROW", "EXTRA_CROP_FILLTYPES"), ("HEMP", "EXTRA_CROP_FILLTYPES"),
                         ("SOYBEANSTRAW", "EXTRA_CROP_FILLTYPES"), ("WOODCHIPS", "EXTRA_CROP_FILLTYPES"),
                         ("ROPE", "PALLET_FILLTYPES"), ("TEDDER", "WINDROW_FILL_CONVERTERS"),
                         ("MOWER", "WINDROW_FRUIT_CONVERTERS")):
        m = re.search(r"^RoadsideStand\.%s\s*=\s*\{([^}]*)\}" % source, LUA, re.M)
        check(m is not None and ('"%s"' % word) in m.group(1),
              "MOD-120 the script's %s has %s (named in the description)" % (source, word))
    check(PL.find(".//baleTrigger") is not None, "MOD-120 bales: the stand has a bale trigger")

    scales = [t.get("priceScale") for t in (SS.find("unloadTrigger"), SS.find("palletTrigger"), SS.find("baleTrigger"))]
    hours = SS.get("fullPriceRecoverHours")
    pct = "%d%%" % round(float(scales[0]) * 100)
    for name, text in (("description", body), ("README", README)):
        check("Pays %s of the base price" % pct in text and len(set(scales)) == 1,
              "MOD-130 the %s's '%s of the base price' matches priceScale %s on all triggers" % (name, pct, scales))
        check("Flooding it with one crop lowers the price, which recovers over %s in-game hours" % hours in text,
              "MOD-130 the %s's recovery time matches fullPriceRecoverHours %s" % (name, hours))
    check(pct == "100%" and hours == "48", "MOD-130 the XML pays 100% and recovers over 48 hours")
    check("Price: {:,}.".format(price) in README, "MOD-130 the README's price matches the store price")

    version = MD.findtext("version")
    for lang, text in (("en", d_en), ("de", d_de)):
        versions = re.findall(r"^Changelog ([\d.]+):", text, re.M)
        check(bool(versions) and versions[0] == version, "MOD-140 %s changelog starts with the current version" % lang)
        keys = [tuple(int(x) for x in v.split(".")) for v in versions]
        check(keys == sorted(keys, reverse=True), "MOD-140 %s changelog is newest first" % lang)
        check(text.strip().split("\n\n")[-1].startswith("Changelog"), "MOD-140 %s changelog is at the end" % lang)


def test_no_modder_names():
    texts = [en(MD.find("description")), de(MD.find("description")), en(MD.find("title"))]
    texts += [en(t) for t in MD.findall("l10n/text")]
    texts += [el.text or "" for el in PL.iter()]
    texts += [v for el in PL.iter() for k, v in el.attrib.items() if k in ("name", "title")]
    for name in ("Fennell", "PropaineX", "Propainex"):
        check(not any(name in t for t in texts), "MOD-150 no '%s' in the descriptions or the placeable texts" % name)


def test_modhub_and_readme():
    for lang, text in (("English", en(MD.find("description"))), ("German", de(MD.find("description")))):
        m = re.search(r"## Description %s\n```text\n(.*?)\n```" % lang, HUB, re.S)
        want = text.split("\n\nChangelog")[0].strip()
        check(m is not None and m.group(1).strip() == want,
              "MOD-160 the ModHub sheet's %s description is modDesc's without the changelog" % lang)
    check("Put `FS25_RoadsideStand.zip` in `Documents/My Games/FarmingSimulator2025/mods`" in README,
          "MOD-170 the README names FS25_RoadsideStand.zip and the mods folder")
    check("install it on the server and on every player's game" in README,
          "MOD-170 the README says to install it on the server and every player's game")

    version = MD.findtext("version")
    m = re.search(r"\| Version \| ((?:`\d+` ?)+)\|", HUB)
    check(m is not None and ".".join(re.findall(r"`(\d+)`", m.group(1))) == version,
          "MOD-180 the ModHub sheet's version is modDesc's %s" % version)
    langs = {"en", "de"} if de(MD.find("description")) else {"en"}
    check(langs == {"en", "de"} and MD.find("description/fr") is None and MD.find("title/de") is None
          and all(t.find("de") is None for t in MD.findall("l10n/text")),
          "MOD-180 modDesc: title and shop name English only, description English and German")
    before = HUB.split("## Before uploading", 1)[-1]
    check("the shop name and the modDesc title are English only, and the modDesc description is English and German"
          in before and "description are English only" not in before,
          "MOD-180 the ModHub sheet's notes name the mod's languages as they are")


def test_patch_notes():
    version = MD.findtext("version")
    readme_notes = README.split('alt="Patch notes"', 1)[-1].split('alt="License"', 1)[0]
    in_readme = re.findall(r"^### (\d+(?:\.\d+)+)\s*$", readme_notes, re.M)
    in_file = re.findall(r"^## (\d+(?:\.\d+)+)\s*$", read("PATCH_NOTES.md"), re.M)
    check(in_readme == in_file and len(in_file) >= 7,
          "MOD-190 the README's patch notes and PATCH_NOTES.md list the same versions (%s / %s)" % (in_readme, in_file))
    keys = [tuple(int(x) for x in v.split(".")) for v in in_file]
    check(keys == sorted(keys, reverse=True), "MOD-190 the patch notes are newest first")
    check(bool(in_file) and in_file[0] == version and in_readme[:1] == [version],
          "MOD-190 the first patch note is the modDesc version %s" % version)


def test_zip():
    build = read(".github/workflows/build.yml")
    check(re.search(r"^\s*zip-name:", build, re.M) is None,
          "MOD-200 build.yml sets no zip-name (the zip is named after the repository)")
    check("FS25_RoadsideStand.zip" in README, "MOD-200 the README's zip name is FS25_RoadsideStand.zip")
    # files named without $data exist in the mod
    own = [MD.findtext("iconFilename"), "placeables/roadsideStand.xml", PL.findtext("base/filename"),
           "placeables/" + I3D.find("Shapes").get("externalShapesFile"), "scripts/RoadsideStand.lua"]
    check(own == ["icon_roadsideStand.dds", "placeables/roadsideStand.xml", "placeables/roadsideStand.i3d",
                  "placeables/roadsideStand.i3d.shapes", "scripts/RoadsideStand.lua"],
          "MOD-210 the mod's own files: icon, placeable XML, i3d, shapes, script")
    for f in own:
        check(os.path.isfile(path(f)), "MOD-210 %s exists in the mod" % f)
    files = [f.get("filename") for f in I3D.iter("File")]
    check(len(files) > 40 and all(f.startswith("$data/") for f in files),
          "MOD-210 every file the i3d names loads from the base game")
    refs = [STORE.findtext("image")]
    refs += [e.get("filename") for e in PL.iter() if e.get("filename") and e.tag != "base"]
    check(len(refs) >= 5 and all(r.startswith("$data/") for r in refs),
          "MOD-210 the shop image, loaded parts and markers load from the base game: %s" % refs)


# ------------------------------------------------------------------------------------------------------ STORE
def test_store():
    check(STORE.findtext("name") == "$l10n_shopItem_roadsideStand", "STORE-010 the shop name is the mod's l10n text")
    check([f.text for f in STORE.findall("functions/function")] == ["$l10n_function_sellingPoint"],
          "STORE-010 the function line is the game's selling point text")
    check(STORE.findtext("brand") == "NONE" and STORE.findtext("species") == "PLACEABLE",
          "STORE-010 brand NONE, species PLACEABLE")
    check(STORE.findtext("category") == "sellingPoints", "STORE-020 shop category sellingPoints")
    check(STORE.findtext("brush/type") == "placeable" and STORE.findtext("brush/category") == "production"
          and STORE.findtext("brush/tab") == "sellingPoints",
          "STORE-020 brush: placeable, category production, tab sellingPoints")
    check(STORE.findtext("price") == "100000", "STORE-030 the price is 100,000")
    check(STORE.findtext("dailyUpkeep") == "0", "STORE-030 no upkeep")
    check(STORE.findtext("lifetime") == "1000", "STORE-030 lifetime 1000")
    check(STORE.findtext("canBeSold") == "true" and STORE.findtext("showInStore") == "true"
          and STORE.findtext("rotation") == "0", "STORE-030 can be sold, shows in the shop, rotation 0")
    check(STORE.findtext("image") == "$data/placeables/mapUS/farmersMarketUS/store_farmersMarketUS.png",
          "STORE-040 the shop image is the base game's Farmers Market (US) image")
    check(not any(f.startswith("store_") for _, _, fs in os.walk(PROJ) for f in fs),
          "STORE-040 the mod ships no shop image of its own")


# ------------------------------------------------------------------------------------------------------ PLACE
def test_building():
    check(PL.get("type") == "sellingStation", "PLACE-010 the placeable type is sellingStation")
    check(PL.findtext("base/filename") == "placeables/roadsideStand.i3d", "PLACE-010 built from roadsideStand.i3d")
    check([n.get("name") for n in SCENE] == ["farmersMarketUS"] and MAPPINGS.get("farmersMarketUS") == "0>",
          "PLACE-010 the i3d's root node is farmersMarketUS")
    check(PL.findtext("base/canBeRenamed") == "true" and PL.findtext("base/boughtWithFarmland") == "false",
          "PLACE-010 can be renamed, not bought with farmland")
    files = {f.get("fileId"): f.get("filename") for f in I3D.iter("File")}
    refs = [(n.get("name"), files.get(n.get("referenceId"))) for n in SCENE.iter("ReferenceNode")]
    farma = "$data/placeables/unia/farma/farma200/farma200_visual.i3d"
    check(refs == [("uniaFarma200_1", farma), ("uniaFarma200_2", farma)],
          "PLACE-020 the two reference nodes load the base game's Unia Farma 200: %s" % refs)


def test_placement():
    pl = PL.find("placement")
    check(pl.get("useRandomYRotation") == "false" and pl.get("useManualYRotation") == "true",
          "PLACE-100 manual Y rotation on, random off")
    areas = [(a.get("startNode"), a.get("endNode")) for a in pl.findall("testAreas/testArea")]
    check(areas == [("testAreaStart01", "testAreaEnd01")], "PLACE-100 one test area")
    check(pl.find("sounds/place").get("template") == "largeImp", "PLACE-100 the place sound is largeImp")
    check(len(PL.findall("clearAreas/clearArea")) == 1, "PLACE-110 one clear area")
    lev = PL.find("leveling")
    check(lev.get("requireLeveling") == "true" and lev.get("maxSmoothDistance") == "10" and lev.get("maxSlope") == "75"
          and lev.get("maxEdgeAngle") == "30", "PLACE-110 leveling required: smooth 10, slope 75, edge angle 30")
    grounds = [a.get("groundType") for a in lev.findall("levelAreas/levelArea") + lev.findall("paintAreas/paintArea")]
    check(grounds == ["asphalt", "asphalt"], "PLACE-110 one level and one paint area, both asphalt")
    check(len(PL.findall("indoorAreas/indoorArea")) == 3, "PLACE-120 three indoor areas")
    tip = [(a.get("startNode"), a.get("endNode")) for a in PL.findall("tipOcclusionUpdateAreas/tipOcclusionUpdateArea")]
    ai = [(a.get("startNode"), a.get("endNode")) for a in PL.findall("ai/updateAreas/updateArea")]
    check(tip == [("tipOcclusionUpdateAreaStart01", "tipOcclusionUpdateAreaEnd01")] and ai == tip,
          "PLACE-120 one tip occlusion area, the same area as the AI update area")
    check([t.get("triggerNode") for t in PL.findall("infoTrigger")] == ["infoTrigger"], "PLACE-130 one info trigger")


def test_markers():
    marks = [(m.get("node"), m.get("filename"), m.get("adjustToGround")) for m in PL.findall("triggerMarkers/triggerMarker")]
    check(marks == [("unloadTriggerMarker", "$data/shared/assets/marker/markerIconUnload.i3d", "true"),
                    ("palletTrigger", "$data/shared/assets/marker/markerIconPallet.i3d", "true"),
                    ("warningStripes01", None, None)],
          "PLACE-200 trigger markers: unload icon, pallet icon, warning stripes")
    hs = [(h.get("type"), h.get("linkNode"), h.get("teleportNode")) for h in PL.findall("hotspots/hotspot")]
    check(hs == [("UNLOADING", "unloadTriggerMarker", "unloadTriggerMarker")],
          "PLACE-210 one UNLOADING hotspot at the unload marker")
    parts = [(p.get("filename"), p.get("node"), p.get("linkNode"), p.get("rotation"))
             for p in PL.findall("dynamicallyLoadedParts/dynamicallyLoadedPart")]
    check(parts == [("$data/placeables/shared/sellingStationGeneric/sellingStationGenericNoCover.i3d", "0",
                     "unloadTriggerLinkNode", "0 90 0"),
                    ("$data/placeables/mapUS/farmersMarketUS/farmersMarketUSProps.i3d", "0", "props", None)],
          "PLACE-220 the unload pit and the props load from the base game: %s" % parts)


def anim(save_id):
    return next((a for a in PL.findall("animatedObjects/animatedObject") if a.get("saveId") == save_id), None)


def keyframes(part):
    return [(float(k.get("time")), k.get("translation") or k.get("rotation")) for k in part.findall("keyFrame")]


def test_gates_and_doors():
    objs = PL.findall("animatedObjects/animatedObject")
    ids = [a.get("saveId") for a in objs]
    check(ids == ["gate01", "gate02", "gate03", "gate04", "door01", "door02"] and len(set(ids)) == len(ids),
          "PLACE-330 six animated objects with different save ids gate01-04, door01-02: %s" % ids)
    for n in range(1, 5):
        a = anim("gate%02d" % n)
        if a is None:
            check(False, "PLACE-300 gate%02d exists" % n)
            continue
        check(a.find("animation").get("duration") == "3.5", "PLACE-300 gate%02d takes 3.5 seconds" % n)
        parts = a.findall("animation/part")
        check([p.get("node") for p in parts] == ["gate%02d_doorLeft" % n, "gate%02d_doorRight" % n],
              "PLACE-300 gate%02d moves its left and right door" % n)
        starts = [keyframes(p)[0][1] for p in parts]
        ends = [keyframes(p)[-1] for p in parts]
        xs = [float(s.split()[0]) for s in starts]
        check(sorted(abs(x) for x in xs) == [1.186, 1.186] and xs[0] == -xs[1]
              and all(s.split()[1:] == ["0", "0"] for s in starts),
              "PLACE-300 gate%02d's doors start 1.186 m apart in opposite directions" % n)
        check(ends == [(1.0, "0 0 0"), (1.0, "0 0 0")], "PLACE-300 gate%02d's doors end at 0 0 0" % n)
        check([keyframes(p)[0][0] for p in parts] == [0.0, 0.0]
              and [i3d_attr(p.get("node"), "translation") for p in parts] == starts,
              "PLACE-300 gate%02d's animation starts where the i3d places the doors: %s vs %s"
              % (n, starts, [i3d_attr(p.get("node"), "translation") for p in parts]))
    for n, sign in ((1, -1), (2, 1)):
        a = anim("door%02d" % n)
        if a is None:
            check(False, "PLACE-310 door%02d exists" % n)
            continue
        check(a.find("animation").get("duration") == "1.5", "PLACE-310 door%02d takes 1.5 seconds" % n)
        parts = {p.get("node"): keyframes(p) for p in a.findall("animation/part")}
        check(parts.get("door%02d" % n) == [(0.25, "0 0 0"), (1.25, "0 95 0")], "PLACE-310 door%02d swings 95 degrees" % n)
        check(parts.get("door%02dOpener" % n) == [(0.0, "0 0 0"), (0.25, "0 0 %d" % (sign * 25)), (0.75, "0 0 0")],
              "PLACE-310 door%02d's handle turns %+d degrees and back" % (n, sign * 25))
        check(i3d_attr("door%02d" % n, "rotation") == "0 0 0" and i3d_attr("door%02dOpener" % n, "rotation") == "0 0 0",
              "PLACE-310 door%02d and its handle start where the i3d places them (no rotation)" % n)
    for a in objs:
        sid = a.get("saveId")
        c = a.find("controls")
        want = "triggerGate%s" % sid[4:] if sid.startswith("gate") else "triggerDoor%s" % sid[4:]
        check(c is not None and c.get("triggerNode") == want and c.get("posAction") == "ACTIVATE_HANDTOOL"
              and c.get("posText") == "action_openGate" and c.get("negText") == "action_closeGate",
              "PLACE-320 %s opens at %s with the hand tool action and the game's open/close texts" % (sid, want))
        s = {e.tag: e.get("template") for e in a.find("sounds")}
        if sid.startswith("gate"):
            ok = s == {"moving": "slidingGateWoodLoop", "posEnd": "woodDoorOpen", "negEnd": "woodDoorClose"}
        else:
            ok = s == {"moving": "woodDoorSqueaksSmall", "posEnd": "woodDoorOpen", "negEnd": "woodDoorCloseRandom"}
        check(ok, "PLACE-340 %s plays the game's wood gate/door sounds: %s" % (sid, s))


NODE_ATTRS = ("node", "startNode", "endNode", "widthNode", "heightNode", "linkNode", "teleportNode", "triggerNode",
              "exactFillRootNode", "aiNode")


def test_mappings():
    used, missing = 0, []
    for el in PL.iter():
        if el.tag in ("i3dMapping", "dynamicallyLoadedPart"):  # a loaded part's node is an index in its own i3d
            if el.tag == "dynamicallyLoadedPart":
                used += 1
                if el.get("linkNode") not in MAPPINGS:
                    missing.append("linkNode=%s" % el.get("linkNode"))
            continue
        for k in NODE_ATTRS:
            v = el.get(k)
            if v is not None:
                used += 1
                if v not in MAPPINGS:
                    missing.append("%s=%s" % (k, v))
    check(used > 60 and not missing, "PLACE-400 every node name has an i3d mapping (%d used, missing: %s)"
          % (used, missing))
    wrong = [name for name, p in MAPPINGS.items() if resolve(p) is None or resolve(p).get("name") != name]
    check(len(MAPPINGS) == 67 and not wrong, "PLACE-410 every i3d mapping points to its node (wrong: %s)" % wrong)
    used_names = {v for el in PL.iter() if el.tag != "i3dMapping" for v in el.attrib.values()}
    unused = sorted(name for name in MAPPINGS if name not in used_names)
    check(unused == ["farmersMarketUS"], "PLACE-420 every i3d mapping but the root is used (unused: %s)" % unused)
    check("baleTriggerAINode" not in MAPPINGS and SS.find("baleTrigger").get("aiNode") is None
          and resolve("0>8|1|2") is not None and resolve("0>8|1|2").get("name") == "baleTriggerAINode",
          "PLACE-420 the bale trigger has no AI node mapping; the node stays in the i3d")


# ------------------------------------------------------------------------------------------------------ SELL
def test_station():
    check(SS.get("appearsOnStats") == "true" and SS.get("supportsExtension") == "false",
          "SELL-010 appears on stats, no extensions")
    check(SS.get("litersForFullPriceDrop") == "100000", "SELL-020 100,000 liters for the full price drop")
    check(SS.get("fullPriceRecoverHours") == "48", "SELL-020 the price recovers over 48 hours")
    triggers = [SS.find("unloadTrigger"), SS.find("palletTrigger"), SS.find("baleTrigger")]
    check(all(t is not None and t.get("priceScale") == "1.0" for t in triggers), "SELL-030 all triggers pay 100%")
    u, p, b = triggers
    check(len(SS.findall("unloadTrigger")) == 1 and u.get("exactFillRootNode") == "exactFillNodeGrain"
          and u.get("aiNode") == "unloadTriggerAINode", "SELL-100 the pit: exactFillNodeGrain, AI node unloadTriggerAINode")
    check(u.get("fillTypeCategories") == "ROADSIDESTAND_CROPS", "SELL-100 the pit takes only ROADSIDESTAND_CROPS")
    check(len(SS.findall("palletTrigger")) == 1 and p.get("triggerNode") == "palletTrigger"
          and p.get("fillTypeCategories") == "ROADSIDESTAND_CROPS ROADSIDESTAND_PALLETS",
          "SELL-110 the pallet trigger takes ROADSIDESTAND_CROPS and ROADSIDESTAND_PALLETS")
    check(len(SS.findall("baleTrigger")) == 1 and b.get("triggerNode") == "baleTrigger"
          and b.get("fillTypeCategories") == "ROADSIDESTAND_BALES",
          "SELL-120 the bale trigger takes only ROADSIDESTAND_BALES")
    check(b.get("deleteLitersPerSecond") == "10000", "SELL-120 bales are removed at 10,000 liters per second")
    cats = set()
    for t in SS:
        if t.get("fillTypes") is not None and t.tag != "simpleFillplane":
            cats.add("fillTypes on " + t.tag)
        cats.update((t.get("fillTypeCategories") or "").split())
    built = {lua_const("CROPS_CATEGORY"), lua_const("BALES_CATEGORY"), lua_const("PALLETS_CATEGORY")}
    check(cats == built == {"ROADSIDESTAND_CROPS", "ROADSIDESTAND_BALES", "ROADSIDESTAND_PALLETS"},
          "SELL-130 the triggers' categories are exactly the three the script builds: %s vs %s" % (cats, built))
    check(len(list(SS)) == 3 + 16 + 1, "SELL-130 the station has three triggers, the fill planes and the sounds only")


def test_lane():
    pit, r1 = world_pos("exactFillNodeGrain")
    bale, r2 = world_pos("baleTrigger")
    pallet, r3 = world_pos("palletTrigger")
    check(not (r1 or r2 or r3), "SELL-140 no rotated group between the root and the triggers")
    check(abs(bale[0] - pallet[0]) < 1e-6 and abs(bale[2] - pallet[2]) < 1e-6,
          "SELL-140 the bale and the pallet trigger are one spot")
    check(abs(pit[0] - bale[0]) < 0.01 and abs(abs(pit[2] - bale[2]) - 11) < 0.01,
          "SELL-140 the pit and the bale zone are on the same x line, 11 m apart: %s %s" % (pit, bale))


def test_fillplanes_and_sound():
    planes = [(f.get("node"), f.get("fillTypes")) for f in SS.findall("simpleFillplane")]
    want = [("fillplane_springOnion", "SPRING_ONION"), ("fillplane_potato", "POTATO"),
            ("fillplane_riceLongGrain", "RICELONGGRAIN"), ("fillplane_rice", "RICE"), ("fillplane_chilli", "CHILLI"),
            ("fillplane_sugar", "SUGAR"), ("fillplane_parsnip", "PARSNIP"), ("fillplane_spinach", "SPINACH"),
            ("fillplane_olive", "OLIVE"), ("fillplane_grape", "GRAPE"), ("fillplane_carrot", "CARROT"),
            ("fillplane_enoki", "ENOKI"), ("fillplane_garlic", "GARLIC"), ("fillplane_tomato", "TOMATO"),
            ("fillplane_strawberries", "STRAWBERRY"), ("fillplane_oyster", "OYSTER")]
    check(planes == want, "SELL-200 the 16 simple fill planes and their fill types")
    idle = SS.find("sounds/idle")
    check(idle is not None and idle.get("template") == "farmersMarketIndoor" and idle.get("volumeScale") == "3",
          "SELL-210 the idle sound is farmersMarketIndoor at volume scale 3")


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for t in tests:
        try:
            t()
        except Exception as e:  # a crash in one test is a failure, the others still run
            FAILS.append("%s crashed: %r" % (t.__name__, e))
            print("FAIL %s crashed: %r" % (t.__name__, e))
    print("test_data: %d checks, %d failed" % (COUNT[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
