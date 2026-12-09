# Profile identity

Pixel art, colour and motion, with backend engineering at the centre.

## Idea

**The Backend Village.** The hero is a pixel-art village drawn with official THE VILAGE sprites, recast as a backend: the watchtower is the API gateway, the cabin handles auth, the cottage holds the business logic and the warehouse is the database. Data packets hop between them while the official campfire burns. Dark mode is night (stars, moon, lit windows); light mode is day (sun, clouds).

The rest of the profile follows the same language: a 5x7 pixel font, chunky pixel icons, hard shadows and dashed pixel frames.

## Colour

| Role | Dark (night) | Light (day) |
|---|---|---|
| Sky | `#0B1026` → `#1B2350` → `#3A2F5E` | `#7EC8F2` → `#B8E3FA` → `#FDE7C6` |
| Grass | `#2E4A2C` | `#5FA84B` |
| Gold (signature) | `#F2C14E` | `#C9781A` |
| Packets | `#4FE3FF` | `#0E7FA8` |
| Text | `#F4F1E8` | `#16213E` |

Each backend project card has its own gradient so the grid reads as a colourful set: indigo (Link Analytics), green (Wallet), magenta (TaskFlow), orange (Transaction Stats), ocean blue (ShiftMark) and purple-to-orange (Retail POS). The cards work on both themes, so there is one file per card.

The pipeline uses one colour per stage. Focus Coffee keeps its own blue (`#1A8CFF`) and coffee yellow (`#F5B82E`).

## Motion

All animation is SMIL inside the SVGs: no scripts and no third-party services.

- **Hero:** twinkling stars and a shooting star, drifting clouds, flickering windows, the 6-frame campfire, packets on dashed arcs and a blinking cursor.
- **Cards:** a shine sweep plus an animated pixel icon: a swinging link with rising bars, falling coins, a flying envelope, steam and a sparkline, a ticking clock and a bouncing trolley.
- **Pipeline:** a glowing packet walks the rail and each stage hops as it passes.
- **Stats:** a two-frame pixel flame for the streak, tiles that fade in and language bars that fill block by block.
- **Snake:** Platane's snake, wrapped in a pixel frame after it is generated.

## Assets

| File | Purpose |
|---|---|
| `assets/brand/hero-{dark,light}.svg` | The Backend Village hero |
| `assets/brand/card-*.svg` | Illustrated backend project cards |
| `assets/brand/pipeline-{dark,light}.svg` | "How I build" stages |
| `assets/brand/product-vilage-{dark,light}.svg` | THE VILAGE product card (official key art and campfire) |
| `assets/brand/product-focus-coffee-{dark,light}.svg` | Focus Coffee product card (official banner and logo) |
| `assets/brand/footer-{dark,light}.svg` | Village footer |
| `assets/pixel-src/` | Official THE VILAGE sprites used by the hero and footer |
| `output` branch: `stats-*`, `langs-*`, `snake-*` | Live stats, languages and framed snake, rebuilt daily by `.github/workflows/profile-assets.yml` |

Regenerate the static SVGs with:

```bash
python3 tools/pixel.py assets/pixel-src assets/brand
python3 tools/make_cards.py assets/the-vilage/source assets/brand   # product cards
```
