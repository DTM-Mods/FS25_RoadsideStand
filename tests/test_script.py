"""Offline tests of scripts/RoadsideStand.lua (docs/specs/categories.md): loads the mod's real script into Lua 5.1
(lupa; another Lua of lupa when 5.1 is missing) with small stubs for the game's fill type and fruit type managers,
then runs tests/categories_scenarios.lua. Also checks the script's text for what it must not do.
Usage: python tests/test_script.py        (needs: pip install lupa)   exit code 0 = all passed"""
import os
import re
import sys

sys.dont_write_bytecode = True

try:
    import lupa.lua51 as lupa_rt
except ImportError:  # lupa built without Lua 5.1: the default runtime (5.4/5.5, stricter)
    import lupa as lupa_rt

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(PROJ, "scripts", "RoadsideStand.lua")
SCENARIOS = os.path.join(PROJ, "tests", "categories_scenarios.lua")
# GIANTS Lua knows `continue`; same transformation as .github/ci/fs25_mod.py (line numbers stay)
CONTINUE_RE = re.compile(r"(?<![\w.:'\"])continue(?![\w])")

FAILS = []
COUNT = [0]


def check(ok, msg):
    COUNT[0] += 1
    if not ok:
        FAILS.append(msg)
        print("FAIL " + msg)


STUBS = r'''
FillType = {UNKNOWN = 1}

LOG = {}
Logging = {
    error = function(fmt, ...) table.insert(LOG, {level = "error", text = string.format(fmt, ...)}) end,
    info = function(fmt, ...) table.insert(LOG, {level = "info", text = string.format(fmt, ...)}) end,
    warning = function(fmt, ...) table.insert(LOG, {level = "warning", text = string.format(fmt, ...)}) end,
}

-- the game's Utils.overwrittenFunction
Utils = {
    overwrittenFunction = function(oldFunc, newFunc)
        return function(self, ...) return newFunc(self, oldFunc, ...) end
    end,
}

-- the game's load functions the script wraps: record the call, run the test's action, return a marker
ORIGINAL_CALLS = {}
HOOK_ACTION = nil
local function original(name, ret)
    return function(self, a, b)
        table.insert(ORIGINAL_CALLS, {name, self, a, b})
        if HOOK_ACTION ~= nil then HOOK_ACTION() end
        return ret, "second"
    end
end
FillTypeManager = {loadMapData = original("FillTypeManager.loadMapData", "ftm-map"),
                   loadModFillTypes = original("FillTypeManager.loadModFillTypes", "ftm-mod")}
FruitTypeManager = {loadMapData = original("FruitTypeManager.loadMapData", "fruit-map")}
ORIGINALS = {ftmMap = FillTypeManager.loadMapData, ftmMod = FillTypeManager.loadModFillTypes,
             fruitMap = FruitTypeManager.loadMapData}

-- a fake game world: fill type manager (g_fillTypeManager) and fruit type manager (g_fruitTypeManager)
function newWorld()
    local w = {list = {}, fillTypes = {}, byName = {}, categories = {}, categoryByName = {}, members = {},
               addCalls = {}, catCalls = {}, fillConverters = {}, windrowCategory = {}, categoryNamesAsked = {},
               failCategory = nil}
    local ftm = {}
    function ftm:addFillTypeCategory(name, isBase)
        table.insert(w.catCalls, {name = name, isBase = isBase})
        if w.failCategory == name then return nil end
        if w.categoryByName[name] ~= nil then return w.categoryByName[name] end
        local i = #w.categories + 1
        w.categories[i] = name
        w.categoryByName[name] = i
        w.members[i] = {}
        return i
    end
    function ftm:addFillTypeToCategory(fillTypeIndex, categoryIndex)
        table.insert(w.addCalls, {fillType = fillTypeIndex, category = categoryIndex})
        if fillTypeIndex ~= nil and categoryIndex ~= nil and w.members[categoryIndex] ~= nil then
            w.members[categoryIndex][fillTypeIndex] = true
        end
        return true
    end
    function ftm:getFillTypeByIndex(i) return w.fillTypes[i] end
    function ftm:getFillTypeByName(name) return w.byName[name] end
    function ftm:getFillTypes() return w.list end
    function ftm:getConverterDataByName(name) return w.fillConverters[name] end
    function ftm:getFillTypesByCategoryNames(names, warning)
        table.insert(w.categoryNamesAsked, {names = names, warning = warning})
        local out = {}
        for name in string.gmatch(names, "%S+") do
            if name == "WINDROW" then
                for _, i in ipairs(w.windrowCategory) do table.insert(out, i) end
            end
        end
        return out
    end
    w.ftm = ftm

    local fruit = {fruits = {}, fill = {}, windrow = {}, converters = {}}
    function fruit:getFruitTypes() return self.fruits end
    function fruit:getFillTypeIndexByFruitTypeIndex(i) return self.fill[i] end
    function fruit:getWindrowFillTypeIndexByFruitTypeIndex(i) return self.windrow[i] end
    function fruit:getConverterDataByName(name) return self.converters[name] end
    w.fruit = fruit
    return w
end

function addFillType(w, name, price, extra)
    local i = #w.list + 1
    local ft = {index = i, name = name, pricePerLiter = price}
    for k, v in pairs(extra or {}) do ft[k] = v end
    w.list[i] = ft
    w.fillTypes[i] = ft
    w.byName[name] = ft
    return i
end

function addFruit(w, fillTypeIndex, windrowIndex)
    local i = #w.fruit.fruits + 1
    w.fruit.fruits[i] = {index = i}
    w.fruit.fill[i] = fillTypeIndex
    w.fruit.windrow[i] = windrowIndex
    return i
end

function useWorld(w)
    g_fillTypeManager = w.ftm
    g_fruitTypeManager = w.fruit
    LOG = {}
end

FAILED = {}
CHECKS = 0
function check(ok, msg)
    CHECKS = CHECKS + 1
    if not ok then table.insert(FAILED, msg) end
end
'''


def lua_source(fn):
    with open(fn, encoding="utf-8") as fh:
        return CONTINUE_RE.sub("do end", fh.read())


def run_scenarios():
    lua = lupa_rt.LuaRuntime(unpack_returned_tuples=True)
    lua.execute(STUBS)
    lua.execute(lua_source(SCRIPT))
    lua.execute(lua_source(SCENARIOS))
    g = lua.globals()
    for msg in g.FAILED.values():
        FAILS.append(msg)
        print("FAIL " + msg)
    COUNT[0] += int(g.CHECKS)
    check(int(g.CHECKS) > 60, "the Lua scenarios ran (%d checks)" % int(g.CHECKS))


def test_missing_hooks():
    """CAT-072: the game without FruitTypeManager and without FillTypeManager.loadModFillTypes."""
    lua = lupa_rt.LuaRuntime(unpack_returned_tuples=True)
    lua.execute(STUBS)
    lua.execute("FruitTypeManager = nil; FillTypeManager.loadModFillTypes = nil")
    lua.execute(lua_source(SCRIPT))  # must not raise
    g = lua.globals()
    warnings = [e["text"] for e in g.LOG.values() if e["level"] == "warning"]
    want = ["[RoadsideStand] Can't hook FillTypeManager.loadModFillTypes, the categories aren't rebuilt after it",
            "[RoadsideStand] Can't hook FruitTypeManager.loadMapData, the categories aren't rebuilt after it"]
    check(warnings == want, "CAT-072 a missing class or function logs one warning each (%s)" % warnings)
    check(g.FillTypeManager.loadModFillTypes is None and g.FruitTypeManager is None,
          "CAT-072 nothing is installed for a missing class or function")
    check(g.FillTypeManager.loadMapData != g.ORIGINALS.ftmMap,
          "CAT-072 the load step the game has (FillTypeManager.loadMapData) is still wrapped")
    w = lua.eval("newWorld()")
    g.useWorld(w)
    r = g.FillTypeManager.loadMapData(g.FillTypeManager, "a", "b")
    infos = [e["text"] for e in g.LOG.values() if e["level"] == "info"]
    check(r == "ftm-map" and len(infos) == 1, "CAT-072 the wrapped load step still runs the game's function and builds")


def test_static():
    with open(SCRIPT, encoding="utf-8") as fh:
        src = fh.read()
    code = "\n".join(line.split("--")[0] for line in src.splitlines())
    for word in ("InitEventClass", "streamWrite", "streamRead", "broadcastEvent", "sendEvent", "saveToXMLFile",
                 "registerSavegameXMLPaths", "raiseDirtyFlags", "addConsoleCommand", "registerActionEvent",
                 "g_server", "g_client", "isServer", "isClient"):
        check(word not in code, "CAT-080 the script has no %s (no events, savegame data, commands or keys; "
                                "the same on server and client)" % word)
    check("pcall" not in code, "the script uses no pcall/xpcall")


def main():
    for t in (run_scenarios, test_missing_hooks, test_static):
        try:
            t()
        except Exception as e:  # a Lua error is a failure, the other test still runs
            FAILS.append("%s crashed: %s" % (t.__name__, e))
            print("FAIL %s crashed: %s" % (t.__name__, e))
    print("test_script: %d checks, %d failed" % (COUNT[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
