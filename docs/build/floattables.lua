-- Turn short tables into floating `table` environments so LaTeX can place
-- them where they fit, instead of breaking a longtable across a page or
-- leaving a gap. Tall tables (estimated by rows and wrapped text) stay
-- longtables so they can still break across pages.
local MAX_LINES = 26

local function est_lines(t)
  local n = #t.colspecs
  local function row_lines(row)
    local m = 1
    for i, c in ipairs(row.cells) do
      local w = t.colspecs[i] and t.colspecs[i][2]
      local chars = (type(w) == "number" and w > 0) and math.max(8, w * 95) or 40
      local len = utf8.len(pandoc.utils.stringify(c.contents)) or 0
      m = math.max(m, math.ceil(len / chars))
    end
    return m
  end
  local total = 0
  for _, r in ipairs(t.head.rows) do total = total + row_lines(r) end
  for _, b in ipairs(t.bodies) do
    for _, r in ipairs(b.body) do total = total + row_lines(r) end
  end
  return total
end

function Table(t)
  if not FORMAT:match("latex") then return nil end
  if est_lines(t) > MAX_LINES then return nil end
  local s = pandoc.write(pandoc.Pandoc({t}), "latex")
  local spec = s:match("^\\begin{longtable}%[%]{(.-)}\n\\")
  local cap = s:match("\n(\\caption.-)\\tabularnewline\n")
  local head = s:match("(\\toprule.-)\\endfirsthead") or s:match("(\\toprule.-)\\endhead")
  local body = s:match("\\endlastfoot\n(.-)\\end{longtable}")
  if not (spec and head and body) then return nil end
  local out = { "\\begin{table}[htbp]", "\\centering\\small" }
  if cap then out[#out + 1] = cap end
  out[#out + 1] = "\\begin{tabular}{" .. spec .. "}"
  out[#out + 1] = head .. body .. "\\bottomrule\\noalign{}"
  out[#out + 1] = "\\end{tabular}"
  out[#out + 1] = "\\end{table}"
  return pandoc.RawBlock("latex", table.concat(out, "\n"))
end
