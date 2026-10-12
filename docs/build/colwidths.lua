-- Size each table column in proportion to its longest cell (sqrt-damped),
-- so short numeric columns stay narrow and long text columns wrap.
local function cell_len(c)
  local len = utf8.len(pandoc.utils.stringify(c.contents)) or 0
  -- Code() below has already converted long code spans to raw TeX by the
  -- time Table() runs. stringify() omits those spans, so count their visible
  -- text as well or predicate/path columns become much too narrow.
  pandoc.walk_block(pandoc.Div(c.contents), {
    RawInline = function(raw)
      if (raw.format == "tex" or raw.format == "latex") and raw.text:match("^\\texttt{") then
        local s = raw.text:gsub("\\allowbreak{}", "")
        s = s:gsub("^\\texttt{", ""):gsub("}$", "")
        s = s:gsub("\\([_%%$#&{}])", "%1")
        len = len + (utf8.len(s) or 0)
      end
    end
  })
  return len
end
function Table(t)
  local n = #t.colspecs
  local maxl = {}
  local needs_wrapping = false
  for i = 1, n do maxl[i] = 3 end
  local function scan(rows)
    for _, row in ipairs(rows) do
      for i, c in ipairs(row.cells) do
        if i <= n then
          maxl[i] = math.max(maxl[i], cell_len(c))
          -- A line break cannot work in a natural-width `l` column.
          pandoc.walk_block(pandoc.Div(c.contents), {
            RawInline = function(raw)
              if raw.format == "tex" or raw.format == "latex" then
                if raw.text:find("\\newline", 1, true) then needs_wrapping = true end
              end
            end,
            LineBreak = function() needs_wrapping = true end
          })
        end
      end
    end
  end
  scan(t.head.rows)
  for _, b in ipairs(t.bodies) do scan(b.body) end
  local total, natural = 0, 0
  for i = 1, n do natural = natural + maxl[i] + 2 end
  if natural <= 95 and not needs_wrapping then
    for i = 1, n do t.colspecs[i][2] = pandoc.ColWidthDefault end
    return t
  end
  local w = {}
  -- Short words still need enough width to avoid overflowing a narrow column
  -- (for example, "Harmless" and "Chance").
  for i = 1, n do w[i] = math.max(10, math.min(maxl[i], 60)) ^ 0.8; total = total + w[i] end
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

-- Long slash-joined words ("acc/prec/rec/F1/FPR/CI") may break after "/".
function Str(s)
  if not FORMAT:match("latex") or utf8.len(s.text) < 18 or not s.text:find("/") then return nil end
  local out = {}
  for part in (s.text .. "/"):gmatch("([^/]*)/") do out[#out+1] = pandoc.Str(part) end
  local res = {}
  for i, p in ipairs(out) do
    if i > 1 then res[#res+1] = pandoc.Str("/"); res[#res+1] = pandoc.RawInline("latex", "\\allowbreak{}") end
    res[#res+1] = p
  end
  if s.text:sub(-1) == "/" then res[#res+1] = pandoc.Str("/") end
  return res
end
