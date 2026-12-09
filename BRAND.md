# Profile identity

A small, quiet system for this profile and the project READMEs it links to.

## Idea

**Reliable systems underneath. Thoughtful products on top.**
The banner shows three planes — data, service and product — joined by a single request line. A tiny pixel cabin on the top plane nods to THE VILAGE without reusing its artwork.

## Palette

| Role | Dark mode | Light mode |
|---|---|---|
| Background | `#0F141A` | `#F7F4EE` |
| Panel | `#151C24` | `#EFEAE1` |
| Lines | `#2A3441` | `#D6CFC3` |
| Text | `#EDE7DD` | `#1B2128` |
| Muted text | `#8A96A3` | `#5E6873` |
| Ember (accent) | `#E8913A` | `#B9621C` |
| Moss (status) | `#7DB38A` | `#3E7A4E` |

## Typography

- **Headings and body:** the system sans-serif stack (San Francisco, Segoe UI, Helvetica, Arial).
- **Labels and metadata:** the system monospace stack, in capitals with wide letter-spacing.

Only system fonts are used, because GitHub renders README SVGs as images and does not load web fonts.

## Rules

- Every image lives in this repository. No third-party badge, counter or typing services.
- One accent colour per view. Ember marks the important thing; everything else stays neutral.
- No emoji in headings. Plain words, British English.

## Regenerating the banners

```bash
python3 tools/make_banner.py assets/brand
```

This writes `banner-dark.svg` and `banner-light.svg`. The README picks the right one with `prefers-color-scheme`.
