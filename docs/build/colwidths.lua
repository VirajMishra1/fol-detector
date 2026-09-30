-- Size each table column in proportion to its longest cell (sqrt-damped),
-- so short numeric columns stay narrow and long text columns wrap.
local function cell_len(c)
  return utf8.len(pandoc.utils.stringify(c.contents)) or 0
end
function Table(t)
  local n = #t.colspecs
  local maxl = {}
  for i = 1, n do maxl[i] = 3 end
  local function scan(rows)
    for _, row in ipairs(rows) do
      for i, c in ipairs(row.cells) do
        if i <= n then maxl[i] = math.max(maxl[i], cell_len(c)) end
      end
    end
  end
  scan(t.head.rows)
  for _, b in ipairs(t.bodies) do scan(b.body) end
  local total, natural = 0, 0
  for i = 1, n do natural = natural + maxl[i] + 2 end
  if natural <= 95 then
    for i = 1, n do t.colspecs[i][2] = pandoc.ColWidthDefault end
    return t
  end
  local w = {}
  for i = 1, n do w[i] = math.min(maxl[i], 60) ^ 0.8; total = total + w[i] end
  for i = 1, n do t.colspecs[i][2] = 0.98 * w[i] / total end
  return t
end

-- Let long inline code (file paths, model ids) wrap after / _ - .
local esc = { ["\\"]="\\textbackslash{}", ["{"]="\\{", ["}"]="\\}", ["_"]="\\_",
  ["%"]="\\%", ["$"]="\\$", ["#"]="\\#", ["&"]="\\&", ["~"]="\\textasciitilde{}",
  ["^"]="\\textasciicircum{}" }
function Code(c)
  if not FORMAT:match("latex") or utf8.len(c.text) < 20 then return nil end
  local out = {}
  for _, cp in utf8.codes(c.text) do
    local ch = utf8.char(cp)
    out[#out+1] = esc[ch] or ch
    if ch == "/" or ch == "_" or ch == "-" or ch == "." then out[#out+1] = "\\allowbreak{}" end
  end
  return pandoc.RawInline("latex", "\\texttt{" .. table.concat(out) .. "}")
end
