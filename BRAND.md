# Profile identity

A quiet, technical system for this profile. Backend engineering leads; products sit on top of it.

## Idea

**Reliable backend systems, and the real products that run on them.**

The hero is a live request trace: a request leaves the client, passes the API, is authenticated, reaches the domain rules and is committed to PostgreSQL, then the response returns. The same metaphor carries through the "How I build" pipeline, where six stages light up in order.

## Palette

| Role | Dark mode | Light mode |
|---|---|---|
| Background (gradient) | `#070B11` → `#0D1520` | `#FBFBF8` → `#F1F4F7` |
| Panel | `#0F1A27` | `#FFFFFF` |
| Lines and grid | `#24364A` / `#1B2634` | `#C9D4DF` / `#E1E7EE` |
| Text | `#E6EDF3` | `#0F172A` |
| Muted text | `#8796A8` | `#526070` |
| Accent (requests) | `#3DD6F5` | `#0891B2` |
| Secondary (data) | `#8B9CFF` | `#4F46E5` |
| Success (responses) | `#34D399` | `#059669` |

## Typography

- **Headings and body:** the system sans-serif stack.
- **Labels, chips and traces:** the system monospace stack.

Only system fonts are used, because GitHub shows README SVGs as images and does not load web fonts.

## Motion

- SMIL animation inside the SVGs, so no scripts and no third-party services are needed.
- Slow loops (4.8 s for the request trace, 9 s for the pipeline, 6 s for dividers) that read as alive rather than busy.
- Motion always means something: packets are requests and responses, and lit stages are work in progress.

## Assets

| File | Purpose |
|---|---|
| `assets/brand/hero-{dark,light}.svg` | Animated hero with the request trace |
| `assets/brand/pipeline-{dark,light}.svg` | Animated "How I build" stages |
| `assets/brand/divider-{dark,light}.svg` | Animated section rule |
| `output` branch: `snake-{dark,light}.svg` | Contribution snake, regenerated daily by `.github/workflows/snake.yml` |

Regenerate the brand SVGs with:

```bash
python3 tools/make_assets.py assets/brand
```
