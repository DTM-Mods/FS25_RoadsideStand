-- Scenarios for scripts/RoadsideStand.lua (docs/specs/categories.md), run by tests/test_script.py after the stubs
-- and the mod's real script are loaded. Every check names the requirement it covers.

local CROPS, BALES, PALLETS = "ROADSIDESTAND_CROPS", "ROADSIDESTAND_BALES", "ROADSIDESTAND_PALLETS"

-- A game world: fill types, fruit types, converters and the WINDROW category, with one fill type per source that
-- only that source gives, so each source shows on its own.
local function standardWorld()
    local w = newWorld()
    addFillType(w, "UNKNOWN", 1.0)            -- 1 = FillType.UNKNOWN, has a price but is never sellable
    addFillType(w, "WHEAT", 0.5)              -- fruit fill type only
    addFillType(w, "STRAW", 0.1)              -- fruit windrow only
    addFillType(w, "GRASS", 0)                -- fruit fill type, price 0
    addFillType(w, "GRASS_WINDROW", 0.05)     -- fruit windrow and the WINDROW name pattern
    addFillType(w, "FORAGE_MOWN", 0.04)       -- MOWER fruit converter target only
    addFillType(w, "HAY", 0.12)               -- TEDDER fill converter target only
    addFillType(w, "CUT_REED", 0.07)          -- member of the WINDROW category only
    addFillType(w, "WOODCHIPS", 0.02)         -- extra names
    addFillType(w, "LINSEED", 0.6)
    addFillType(w, "FLAX_WINDROW", 0.08)      -- extra name, WINDROW pattern and WINDROW category (duplicates)
    addFillType(w, "HEMP", 0.7)
    addFillType(w, "HEMP_WINDROW", 0.09)
    addFillType(w, "SOYBEANSTRAW", 0.06)
    addFillType(w, "ALFALFA", 0.2)            -- name patterns only
    addFillType(w, "RED_CLOVER_HAY", 0.2)
    addFillType(w, "SEAWEED_WINDROW", 0.2)
    addFillType(w, "alfalfa_lower", 0.2)      -- lower case: no pattern matches
    addFillType(w, "SUNFLOWER", nil)          -- fruit fill type without a price
    addFillType(w, "CANOLA", -1)              -- fruit fill type with a price below 0
    addFillType(w, "MILK", 1.0)               -- sellable, but no source names them
    addFillType(w, "DIESEL", 1.2)
    addFillType(w, "FERTILIZER", 0.9)
    addFillType(w, "SEEDS", 0.5)
    addFillType(w, "FLOUR", 1.5)
    addFillType(w, "SILAGE", 0.3, {isBaleType = true})
    addFillType(w, "COTTON", 0.8, {isBaleType = true})
    addFillType(w, "BALE_FREE", 0, {isBaleType = true})
    addFillType(w, "ROPE", 2.0)

    local id = function(name) return w.byName[name].index end
    addFruit(w, id("WHEAT"), id("STRAW"))
    local grass = addFruit(w, id("GRASS"), id("GRASS_WINDROW"))
    addFruit(w, id("SUNFLOWER"), nil)
    addFruit(w, id("CANOLA"), nil)
    addFruit(w, 1, nil)                        -- a fruit whose fill type is UNKNOWN
    addFruit(w, nil, nil)                      -- a fruit without a fill type

    w.fruit.converters.MOWER = {[grass] = {targetFillTypeIndex = id("FORAGE_MOWN")}, name = "MOWER",
                                [99] = {targetFillTypeIndex = nil}}
    w.fillConverters.TEDDER = {[id("GRASS_WINDROW")] = {targetFillTypeIndex = id("HAY")}, [98] = 42}
    w.windrowCategory = {id("CUT_REED"), id("FLAX_WINDROW")}
    return w, id
end

local function has(w, category, name)
    local cat = w.categoryByName[category]
    local ft = w.byName[name]
    return cat ~= nil and ft ~= nil and w.members[cat][ft.index] == true
end

local function count(w, category)
    local cat = w.categoryByName[category]
    local n = 0
    if cat ~= nil then
        for _ in pairs(w.members[cat]) do n = n + 1 end
    end
    return n
end

local function addCallsFor(w, category, name)
    local n = 0
    for _, c in ipairs(w.addCalls) do
        if c.category == w.categoryByName[category] and c.fillType == w.byName[name].index then n = n + 1 end
    end
    return n
end

local function logs(level)
    local out = {}
    for _, l in ipairs(LOG) do
        if l.level == level then table.insert(out, l.text) end
    end
    return out
end

local CROP_NAMES = {"WHEAT", "STRAW", "GRASS_WINDROW", "FORAGE_MOWN", "HAY", "CUT_REED", "WOODCHIPS", "LINSEED",
                    "FLAX_WINDROW", "HEMP", "HEMP_WINDROW", "SOYBEANSTRAW", "ALFALFA", "RED_CLOVER_HAY",
                    "SEAWEED_WINDROW"}

-- ------------------------------------------------------------------------------------------- the standard world
do
    local w = standardWorld()
    useWorld(w)
    RoadsideStand.updateCategories()

    -- CAT-001 three categories, by name, not base categories
    check(#w.catCalls == 3 and w.catCalls[1].name == CROPS and w.catCalls[2].name == BALES
          and w.catCalls[3].name == PALLETS, "CAT-001 the three categories are created by name")
    local allFalse = true
    for _, c in ipairs(w.catCalls) do
        if c.isBase ~= false then allFalse = false end
    end
    check(allFalse, "CAT-001 each category is created with isBaseType false")

    -- CAT-010 fruit fill types
    check(has(w, CROPS, "WHEAT"), "CAT-010 a fruit's fill type (WHEAT) is a crop")
    -- CAT-011 fruit windrows
    check(has(w, CROPS, "STRAW"), "CAT-011 a fruit's windrow (STRAW) is a crop")
    -- CAT-012 converters
    check(has(w, CROPS, "FORAGE_MOWN"), "CAT-012 the MOWER fruit converter's target is a crop")
    check(has(w, CROPS, "HAY"), "CAT-012 the TEDDER fill converter's target (HAY) is a crop")
    -- CAT-013 WINDROW category
    check(has(w, CROPS, "CUT_REED"), "CAT-013 a member of the WINDROW category is a crop")
    check(#w.categoryNamesAsked == 1 and w.categoryNamesAsked[1].names == "WINDROW"
          and w.categoryNamesAsked[1].warning == nil, "CAT-013 asked as getFillTypesByCategoryNames(\"WINDROW\", nil)")
    -- CAT-014 extra names
    for _, name in ipairs({"WOODCHIPS", "LINSEED", "FLAX_WINDROW", "HEMP", "HEMP_WINDROW", "SOYBEANSTRAW"}) do
        check(has(w, CROPS, name), "CAT-014 " .. name .. " is a crop")
    end
    -- CAT-015 name patterns
    check(has(w, CROPS, "ALFALFA"), "CAT-015 a name containing ALFALFA is a crop")
    check(has(w, CROPS, "RED_CLOVER_HAY"), "CAT-015 a name containing CLOVER anywhere is a crop")
    check(has(w, CROPS, "SEAWEED_WINDROW"), "CAT-015 a name containing WINDROW is a crop")
    check(not has(w, CROPS, "alfalfa_lower"), "CAT-015 the patterns are upper case: alfalfa_lower is not a crop")
    -- the whole crop list, nothing more
    check(count(w, CROPS) == #CROP_NAMES, "CAT-050 the crops are exactly the 15 sourced fill types, got "
          .. count(w, CROPS))

    -- CAT-003 not sellable: none of the categories
    for _, name in ipairs({"UNKNOWN", "GRASS", "SUNFLOWER", "CANOLA", "BALE_FREE"}) do
        check(not has(w, CROPS, name) and not has(w, BALES, name) and not has(w, PALLETS, name),
              "CAT-003 " .. name .. " (not sellable) is in no category")
    end

    -- CAT-017 once per build, nil sources add nothing
    check(addCallsFor(w, CROPS, "FLAX_WINDROW") == 1, "CAT-017 FLAX_WINDROW (three sources) is added once")
    check(addCallsFor(w, CROPS, "GRASS_WINDROW") == 1, "CAT-017 GRASS_WINDROW (two sources) is added once")
    local nilAdds = 0
    for _, c in ipairs(w.addCalls) do
        if c.fillType == nil or c.category == nil then nilAdds = nilAdds + 1 end
    end
    check(nilAdds == 0 and #w.addCalls == #CROP_NAMES + 2 + 1,
          "CAT-017 no add without a fill type index, and one add per fill type (" .. #w.addCalls .. " adds)")

    -- CAT-030 bales
    check(has(w, BALES, "SILAGE") and has(w, BALES, "COTTON") and count(w, BALES) == 2,
          "CAT-030 the bales are the two sellable bale types")
    check(not has(w, BALES, "STRAW") and not has(w, BALES, "WHEAT"), "CAT-030 fill types that aren't bale types aren't bales")
    check(not has(w, CROPS, "SILAGE"), "CAT-030 a bale type is not a crop by itself")
    -- CAT-040 pallets
    check(has(w, PALLETS, "ROPE") and count(w, PALLETS) == 1, "CAT-040 the pallets are ROPE only")
    check(not has(w, CROPS, "ROPE") and not has(w, BALES, "ROPE"), "CAT-040 ROPE is only a pallet")
    -- CAT-050 nothing else
    for _, name in ipairs({"MILK", "DIESEL", "FERTILIZER", "SEEDS", "FLOUR"}) do
        check(not has(w, CROPS, name) and not has(w, BALES, name) and not has(w, PALLETS, name),
              "CAT-050 " .. name .. " is in no category")
    end

    -- CAT-060 the log line
    local info = logs("info")
    check(#info == 1 and info[1] == "[RoadsideStand] Roadside stand accepts 15 crop/windrow, 2 bale and 1 pallet fill types",
          "CAT-060 the accepts line with 15, 2 and 1: " .. tostring(info[1]))
    check(#logs("error") == 0, "CAT-002 no error when the categories are created")
end

-- ------------------------------------------------------------------------------------------- CAT-002 no category
for _, failing in ipairs({CROPS, BALES, PALLETS}) do
    local w = standardWorld()
    w.failCategory = failing
    useWorld(w)
    RoadsideStand.updateCategories()
    local err = logs("error")
    check(#err == 1 and err[1] == "[RoadsideStand] Could not create fill type categories",
          "CAT-002 the error is logged when " .. failing .. " can't be created")
    check(#w.addCalls == 0, "CAT-002 no fill type is added when " .. failing .. " can't be created")
    check(#logs("info") == 0, "CAT-060 no accepts line when " .. failing .. " can't be created")
end

-- ------------------------------------------------------------------------------------------- CAT-011..014 optional
do
    local w = standardWorld()
    w.fruit.getWindrowFillTypeIndexByFruitTypeIndex = nil
    useWorld(w)
    RoadsideStand.updateCategories()
    check(not has(w, CROPS, "STRAW") and has(w, CROPS, "WHEAT") and has(w, CROPS, "FORAGE_MOWN"),
          "CAT-011 without windrows in the fruit manager, STRAW is skipped and the rest still works")
end
do
    local w = standardWorld()
    w.fruit.getConverterDataByName = nil
    useWorld(w)
    RoadsideStand.updateCategories()
    check(not has(w, CROPS, "FORAGE_MOWN") and has(w, CROPS, "HAY") and has(w, CROPS, "STRAW"),
          "CAT-012 a fruit manager without converters skips the MOWER targets only")
end
do
    local w = standardWorld()
    w.ftm.getConverterDataByName = nil
    useWorld(w)
    RoadsideStand.updateCategories()
    check(not has(w, CROPS, "HAY") and has(w, CROPS, "FORAGE_MOWN") and has(w, CROPS, "CUT_REED"),
          "CAT-012 a fill manager without converters skips the TEDDER targets only")
end
do
    local w = standardWorld()
    w.fruit.converters.MOWER = nil
    w.fillConverters.TEDDER = nil
    useWorld(w)
    RoadsideStand.updateCategories()
    check(not has(w, CROPS, "FORAGE_MOWN") and not has(w, CROPS, "HAY") and count(w, CROPS) == #CROP_NAMES - 2
          and #logs("info") == 1, "CAT-012 converters that don't exist add nothing, without an error")
end
do
    -- converter data whose entries aren't all tables (a name string, a number): those are skipped, without an error
    local w, id = standardWorld()
    w.fillConverters.TEDDER = {[98] = 42, [99] = "x", [id("GRASS_WINDROW")] = {targetFillTypeIndex = id("HAY")}}
    w.fruit.converters.MOWER = {[97] = 7, [1] = {targetFillTypeIndex = id("FORAGE_MOWN")}}
    useWorld(w)
    local ok, err = pcall(RoadsideStand.updateCategories)
    check(ok and has(w, CROPS, "HAY") and has(w, CROPS, "FORAGE_MOWN") and #logs("info") == 1,
          "CAT-012 converter entries that aren't tables are skipped, the table entries still add: " .. tostring(err))
end
do
    local w = standardWorld()
    w.ftm.getFillTypesByCategoryNames = nil
    useWorld(w)
    RoadsideStand.updateCategories()
    check(not has(w, CROPS, "CUT_REED") and has(w, CROPS, "FLAX_WINDROW") and count(w, CROPS) == #CROP_NAMES - 1,
          "CAT-013 without getFillTypesByCategoryNames the WINDROW category is skipped, the rest stays")
end
do
    local w = standardWorld()
    w.byName.HEMP = nil
    w.byName.WOODCHIPS = nil
    useWorld(w)
    RoadsideStand.updateCategories()
    local hempIdx, chipsIdx = 12, 9
    check(w.members[w.categoryByName[CROPS]][hempIdx] == nil and w.members[w.categoryByName[CROPS]][chipsIdx] == nil
          and has(w, CROPS, "LINSEED") and has(w, CROPS, "SOYBEANSTRAW") and #logs("info") == 1,
          "CAT-014 names the game doesn't know are skipped, the others are still added")
end

do
    -- a fill type without a name (in the list, sellable, named by no other source): the name patterns skip it
    local w = standardWorld()
    local i = #w.list + 1
    w.list[i] = {index = i, name = nil, pricePerLiter = 0.5}
    w.fillTypes[i] = w.list[i]
    useWorld(w)
    local ok, err = pcall(RoadsideStand.updateCategories)
    check(ok and w.members[w.categoryByName[CROPS]][i] == nil and count(w, CROPS) == #CROP_NAMES and #logs("info") == 1,
          "CAT-015 a fill type without a name is skipped by the name patterns, without an error: " .. tostring(err))
end

-- ------------------------------------------------------------------------------------------- CAT-016 no fruit manager
do
    local w = standardWorld()
    useWorld(w)
    g_fruitTypeManager = nil
    RoadsideStand.updateCategories()
    check(not has(w, CROPS, "WHEAT") and not has(w, CROPS, "STRAW") and not has(w, CROPS, "FORAGE_MOWN"),
          "CAT-016 without a fruit type manager the fruit sources are skipped")
    check(has(w, CROPS, "HAY") and has(w, CROPS, "CUT_REED") and has(w, CROPS, "WOODCHIPS") and has(w, CROPS, "ALFALFA")
          and has(w, CROPS, "GRASS_WINDROW") and has(w, BALES, "SILAGE") and has(w, PALLETS, "ROPE"),
          "CAT-016 without a fruit type manager the other sources still fill the categories")
    check(#logs("info") == 1 and logs("info")[1] == "[RoadsideStand] Roadside stand accepts 12 crop/windrow, 2 bale and 1 pallet fill types",
          "CAT-060 the accepts line counts this build's fill types (12 crops): " .. tostring(logs("info")[1]))
end

-- ------------------------------------------------------------------------------------------- CAT-040 rope variants
do
    local w = standardWorld()
    w.byName.ROPE = nil
    useWorld(w)
    RoadsideStand.updateCategories()
    check(count(w, PALLETS) == 0, "CAT-040 no ROPE fill type: no pallets")
    check(logs("info")[1] == "[RoadsideStand] Roadside stand accepts 15 crop/windrow, 2 bale and 0 pallet fill types",
          "CAT-060 the accepts line says 0 pallets: " .. tostring(logs("info")[1]))
end
do
    local w = standardWorld()
    w.byName.ROPE.pricePerLiter = 0
    useWorld(w)
    RoadsideStand.updateCategories()
    check(count(w, PALLETS) == 0, "CAT-040 ROPE without a price is not a pallet")
end

-- ------------------------------------------------------------------------------------------- CAT-070/071 load steps
do
    local w, id = standardWorld()
    useWorld(w)
    check(FillTypeManager.loadMapData ~= ORIGINALS.ftmMap and FillTypeManager.loadModFillTypes ~= ORIGINALS.ftmMod
          and FruitTypeManager.loadMapData ~= ORIGINALS.fruitMap, "CAT-070 the three load functions are wrapped")

    local steps = {
        {"FillTypeManager.loadMapData", function(...) return FillTypeManager.loadMapData(...) end, "ftm-map", "MAP_ALFALFA"},
        {"FillTypeManager.loadModFillTypes", function(...) return FillTypeManager.loadModFillTypes(...) end, "ftm-mod", "MOD_CLOVER"},
        {"FruitTypeManager.loadMapData", function(...) return FruitTypeManager.loadMapData(...) end, "fruit-map", "MOD_FRUIT"},
    }
    local builds = 0
    for _, step in ipairs(steps) do
        local name, call, ret, newName = step[1], step[2], step[3], step[4]
        ORIGINAL_CALLS = {}
        -- the game's function brings a new fill type (and, for the fruit step, a fruit) with it
        HOOK_ACTION = function()
            local idx = addFillType(w, newName, 0.3)
            if name == "FruitTypeManager.loadMapData" then addFruit(w, idx, nil) end
        end
        local selfArg = {}
        local r = call(selfArg, "xmlFile", "baseDir")
        HOOK_ACTION = nil
        check(#ORIGINAL_CALLS == 1 and ORIGINAL_CALLS[1][1] == name and ORIGINAL_CALLS[1][2] == selfArg
              and ORIGINAL_CALLS[1][3] == "xmlFile" and ORIGINAL_CALLS[1][4] == "baseDir",
              "CAT-070 " .. name .. ": the game's function runs once with the same self and arguments")
        check(r == ret, "CAT-070 " .. name .. ": its return value is passed on (" .. tostring(r) .. ")")
        builds = builds + 1
        check(#logs("info") == builds, "CAT-070 " .. name .. " builds the categories once afterwards")
        check(has(w, CROPS, newName),
              "CAT-071 " .. name .. ": the build after it takes what it loaded (" .. newName .. ")")
    end
    check(has(w, CROPS, "MOD_CLOVER"), "CAT-071 a mod's clover loaded after the first build is taken")
    check(has(w, CROPS, "MOD_FRUIT"), "CAT-071 a fruit loaded after the first build is taken")
    check(addCallsFor(w, CROPS, "WHEAT") == 3, "CAT-071 every build adds the crops that were already there again")
    check(#w.catCalls == 9 and w.catCalls[7].name == CROPS and w.catCalls[8].name == BALES
          and w.catCalls[9].name == PALLETS, "CAT-071 every build asks for the three categories again, by name")
    check(count(w, CROPS) == #CROP_NAMES + 3, "CAT-071 the categories hold no duplicates after three builds")
end
