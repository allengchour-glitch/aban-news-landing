// Offline. node test-foto.cjs original.liquid entwurf.liquid
const { Liquid } = require("liquidjs")
const fs = require("node:fs")
const assert = require("node:assert/strict")
const [before, after] = process.argv.slice(2).map(p => fs.readFileSync(p, "utf8"))
const liquid = new Liquid({strictFilters:true, jsTruthy:false})
liquid.registerFilter("image_url", f => f.src)
const start = "{%- if page_image -%}"
const next = "{%- assign lx_share_image = page_image -%}"
const end = "{%- elsif settings.logo -%}"
const chunk = (s, marker) => {
  assert(s.includes(marker) && s.indexOf(end)>s.indexOf(marker))
  return s.slice(s.indexOf(marker), s.indexOf("{%- endif -%}",s.indexOf(end))+"{%- endif -%}".length)
}
assert.equal(before.slice(0,before.indexOf(start)), after.slice(0,after.indexOf(next)))
assert.equal(before.slice(before.indexOf(end)), after.slice(after.indexOf(end)))
const view = liquid.parse(chunk(after,next))
const old = liquid.parse(chunk(before,start))
const pic = (src, width, height) => ({src,width,height})
const cover = pic("//shop.test/cover.jpg", 800, 891)
const logo = pic("//shop.test/logo.jpg", 200, 150)
const render = (tpl, type, v, main, fallback) => liquid.renderSync(tpl,{
  request:{page_type:type}, product:{selected_variant:v}, page_image:main, settings:{logo:fallback}
})
let n = 0
for (const c of require("./ziele.json")) {
  const image = pic(c.url.replace("https:", ""), 720+n, 1110+n)
  const variant = {id:c.id,featured_media:{preview_image:image},featured_image:cover}
  const result = render(view,"product",variant,cover,logo)
  assert.equal(result.split(c.url).length,3)
  assert(!result.includes(cover.src))
  for (const property of ["width","height"]) {
    assert(result.includes('property="og:image:'+property+'"\n    content="'+image[property]+'"'))
  }
  assert(render(old,"product",variant,cover,logo).includes(cover.src))
  n++
}
for (const args of [["product",null,cover,logo],["product",{},cover,logo],["product",{},null,logo],
                    ["article",{featured_image:logo},cover,null],["collection",null,cover,logo],
                    ["index",null,null,logo],["product",null,null,null]]) {
  assert.equal(render(view,...args), render(old,...args))
  n++
}
assert(render(view,"product",{featured_image:logo},cover,null).includes(logo.src))
console.log(n+1, "Fälle bestanden. Shopify-Filter image_url lokal simuliert.")
