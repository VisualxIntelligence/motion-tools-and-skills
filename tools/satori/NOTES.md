# Satori — notes

**Source:** [vercel/satori](https://github.com/vercel/satori) @ `f0e4367` (1 Dec 2026); npm `satori` 0.64.3. **MPL-2.0**: use it freely as a dependency; changes to Satori's own files would have to be shared. **Nothing is copied.** Notes written 8 December 2026 from its README.

## What it is

**HTML and CSS (as JSX or an HTML string) → SVG, with no browser.** It is Vercel's engine for social cards, and it runs in Node, in edge functions and in the browser through WebAssembly. Pair it with `@resvg/resvg-js` (2.6.2) to turn the SVG into a PNG.

```js
import satori from 'satori'
import { Resvg } from '@resvg/resvg-js'
const svg = await satori(<div style={{ display: 'flex', fontSize: 96, fontFamily: 'Inter' }}>48,000 chips</div>,
  { width: 1920, height: 1080, fonts: [{ name: 'Inter', data: interTtf, weight: 700 }] })
const png = new Resvg(svg).render().asPng()
```

- Block, inline, flex and grid layout (not tables or ruby), positioning, borders, shadows, gradients, transforms, clip paths, masks, images, SVG; an experimental WebGL2 `<canvas>` (`satori/experimental`).
- **Real text shaping through HarfBuzz**, including Arabic, with right-to-left ordering for `direction: rtl` (explicit `unicode-bidi` embeddings are not supported yet).
- No JavaScript, no React state or effects, no animation: one layout in, one picture out. Fonts must be passed in (TTF, OTF, WOFF, WOFF2).

## Why it is useful

- **Stills in bulk, in milliseconds each**: LinkedIn carousel slides, YouTube thumbnails, title and chapter cards, end cards, quote cards, per-language versions of the same card from a spreadsheet. Much faster and lighter than opening Chrome per image.
- **Frames for simple motion**: render a card at 30 values of one property, then join them with ffmpeg. For anything with real animation, use the HTML/GSAP route with [`../headless-render/`](../headless-render/NOTES.md).
- **Arabic cards** with correct shaping and RTL lines, which many lightweight renderers get wrong.

## Cautions

- Only the CSS the README lists is supported; an unsupported declaration in an inline style throws (and fails the render) unless you pass `onStyleError`.
- Variable fonts render at their default instance; load each weight you need as its own static font.

## Not tested here

Not run. `npm install satori @resvg/resvg-js` in a scratch folder, then the snippet above with a local font file.
