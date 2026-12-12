-- Run inside Anno with dofile, or use loadfile to pass a custom output path.
local path = ... or "logs/anno-lua-bindings.tsv"
local rows = {}
local visited = {}

local function add(kind, name, detail)
  rows[#rows + 1] = string.format("%s\t%s\t%s", kind, name, detail)
end

local function scan(name, value)
  local valueType = type(value)
  if valueType == "function" then
    add("function", name, debug.getinfo(value, "S").what)
    return
  end
  if valueType ~= "table" and valueType ~= "userdata" then
    return
  end
  if visited[value] then
    add("alias", name, visited[value])
    return
  end
  visited[value] = name
  if valueType == "table" then
    local keys = {}
    for key in next, value do
      if type(key) == "string" and string.match(key, "^[%a_][%w_]*$") then
        keys[#keys + 1] = key
      end
    end
    table.sort(keys)
    for _, key in ipairs(keys) do
      scan(name .. "." .. key, rawget(value, key))
    end
  end

  local metatable = debug.getmetatable(value)
  if type(metatable) == "table" then
    if type(rawget(metatable, "__index")) == "function" then
      add("dynamic-index", name, "lookup not evaluated")
    end
    scan(name .. ".<metatable>", metatable)
  end
end

-- Named game classes are useful even when their instances are context-dependent.
local registry = type(debug.getregistry) == "function" and debug.getregistry() or {}
local registeredClasses = {}
for name, metatable in next, registry do
  if type(name) == "string" and string.match(name, "^[%a_][%w_]*%*MT$")
      and type(metatable) == "table" then
    registeredClasses[#registeredClasses + 1] = name
  end
end
table.sort(registeredClasses)
for _, name in ipairs(registeredClasses) do
  scan("registry." .. name, rawget(registry, name))
end

for _, name in ipairs({"ts", "game", "session", "system", "event"}) do
  scan(name, rawget(_G, name))
end
scan("_G", _G)
table.sort(rows)

local file = assert(io.open(path, "wb"))
assert(file:write("kind\tpath\tdetail\r\n"))
for _, row in ipairs(rows) do
  assert(file:write(row, "\r\n"))
end
assert(file:close())
return #rows
