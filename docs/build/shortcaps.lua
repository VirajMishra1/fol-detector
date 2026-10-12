-- Give each figure and table a short caption (its first sentence) for the
-- List of Figures / List of Tables, so the lists do not repeat sources,
-- caveats and file paths. The full caption still appears beside the float.
local ABBREV = { ["e.g."] = true, ["i.e."] = true, ["vs."] = true, ["et"] = true, ["al."] = true }

local function first_sentence(blocks)
  if #blocks == 0 then return nil end
  local inl = blocks[1].content
  if not inl then return nil end
  local out, cut = pandoc.List(), false
  for i, x in ipairs(inl) do
    if x.t == "RawInline" and x.text:match("\\label") then
      -- never copy a label into the short caption
    else
      out:insert(x)
      if x.t == "Str" and x.text:match("%.$") and not ABBREV[x.text]
         and inl[i + 1] and inl[i + 1].t == "Space" then
        cut = i < #inl
        break
      end
    end
  end
  if not cut then return nil end
  while #out > 0 and (out[#out].t == "Space" or out[#out].t == "SoftBreak") do out:remove() end
  local last = out[#out]
  if last.t == "Str" and last.text:match(":$") then last.text = last.text:gsub(":$", "") end
  return out
end

local function shorten(el)
  if el.caption.short and #el.caption.short > 0 then return nil end
  local s = first_sentence(el.caption.long)
  if s then el.caption.short = s; return el end
end

function Figure(el) return shorten(el) end
function Table(el) return shorten(el) end
