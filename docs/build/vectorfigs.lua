-- Use the vector PDF of a thesis figure when one sits next to its PNG.
-- Vector figures stay sharp at any zoom and keep thesis.pdf small enough for
-- web viewers; the Markdown keeps PNG links so it still renders on GitHub.
local function exists(path)
  local f = io.open(path, "r")
  if f then f:close() return true end
  return false
end

function Image(img)
  if not FORMAT:match("latex") then return nil end
  local pdf = img.src:gsub("%.png$", ".pdf")
  if pdf ~= img.src and exists("docs/thesis/" .. pdf) then
    img.src = pdf
    return img
  end
end
