-- Turn short tables into floating `table` environments so LaTeX can place
-- them where they fit, instead of breaking a longtable across a page or
-- leaving a gap. Tall tables (estimated by rows and wrapped text) stay
-- longtables so they can still break across pages.
local MAX_LINES = 26

-- Shade the rows of our own method (the typed intent detector and its
-- task-aware conditions) so readers can find them; bold still marks the best
-- value in each column.
local OURS = { "^Typed intent", "^C0 text only", "^C1 %+ source tag", "^C2 %+ task" }
local function shade(s)
  local out = {}
  for line in (s .. "\n"):gmatch("(.-)\n") do
    for _, pat in ipairs(OURS) do
      if line:match(pat) then line = "\\rowcolor{ours}" .. line; break end
    end
    out[#out + 1] = line
  end
  return table.concat(out, "\n")
end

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
  local s = shade(pandoc.write(pandoc.Pandoc({t}), "latex"))
  if est_lines(t) > MAX_LINES then
    -- Keep the caption, header and first rows together at the start; the rest
    -- of a tall table remains free to break across pages.
    return pandoc.RawBlock("latex", "\\Needspace{10\\baselineskip}\n" .. s)
  end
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
