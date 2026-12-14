---
name: raquezha.net
description: Editorial devlog and personal portfolio built with Astro and shared DTCG design tokens.
colors:
  paper-bg: "#fdfdfc"
  ink-primary: "#111111"
  ink-name: "#20201e"
  ink-lead: "#30302e"
  ink-subtle: "#70706c"
  ink-quote: "#62625e"
  link-accent: "#1a68d1"
  focus-blue: "#0066cc"
  surface-code: "#f8f8f8"
  surface-terminal: "#141414"
  outline-subtle: "#f2f2f2"
  outline-rule: "#ededed"
  mark-default: "#ebd38f"
  mark-mint: "#bde8cf"
  mark-sky: "#bfddf0"
  mark-lilac: "#dccbeb"
  mark-peach: "#f5cdbf"
  mark-lemon: "#f8ec9c"
typography:
  home-name:
    fontFamily: "Inter, system-ui, sans-serif"
    fontSize: "16px"
    fontWeight: 600
    lineHeight: "24px"
    letterSpacing: "-0.1px"
  post-body:
    fontFamily: "Inter, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 460
    lineHeight: "20px"
    letterSpacing: "-0.09px"
  post-h2:
    fontFamily: "Inter, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 600
    lineHeight: "20px"
    letterSpacing: "-0.09px"
  post-h3:
    fontFamily: "Inter, system-ui, sans-serif"
    fontSize: "13px"
    fontWeight: 600
    lineHeight: "18px"
    letterSpacing: "-0.05px"
  post-caption:
    fontFamily: "Inter, system-ui, sans-serif"
    fontSize: "12px"
    fontWeight: 460
    lineHeight: "16px"
  code-block:
    fontFamily: "JetBrains Mono, SF Mono, ui-monospace, monospace"
    fontSize: "13px"
    lineHeight: "20px"
  code-inline:
    fontFamily: "JetBrains Mono, SF Mono, ui-monospace, monospace"
    fontSize: "12px"
    lineHeight: "16px"
rounded:
  inline: "4px"
  block: "8px"
spacing:
  xxs: "2px"
  xs: "4px"
  s: "8px"
  m: "16px"
  l: "24px"
  xl: "32px"
  xxl: "48px"
  3xl: "64px"
components:
  code-block:
    backgroundColor: "{colors.surface-code}"
    textColor: "{colors.ink-primary}"
    typography: "{typography.code-block}"
    rounded: "{rounded.block}"
  inline-code:
    textColor: "{colors.ink-primary}"
    typography: "{typography.code-inline}"
    rounded: "{rounded.inline}"
    padding: "0.08em 0.3em"
  mark-highlight:
    textColor: "{colors.ink-primary}"
    rounded: "{rounded.inline}"
---

# Design System: raquezha.net

## Overview

**Creative North Star: "The Editorial Devlog"**

`raquezha.net` is designed to feel like a calm, high-craft engineering notebook set on warm off-white paper. Layout restraint comes first: generous whitespace, a single readable column, quiet `14px` Inter body text at weight `460`, and deliberate pastel highlighter marks (`<mark>`) and small hand-drawn SVG doodles that carry personality without cluttering the page.

It explicitly rejects interactive UI clutter in reading mode, such as clickable task widgets, noisy inline pill clusters, heavy drop shadows, and generic marketing card grids.

**Key Characteristics:**
- Warm paper canvas (`#fdfdfc`) with crisp charcoal ink (`#111111`) and muted secondary metadata (`#70706c`).
- Single-column reading flow (`550px` index, `680px` essay) with a quiet sticky TOC rail on wide screens.
- Semantic CSS custom properties in `public/site.css` mapped 1:1 to `tokens/raquezha-net.tokens.json`.
- Restrained accents: pastel marker washes and small inline SVG doodles (`18px`) used sparingly to punctuate stories.

## Colors

The palette pairs warm paper and charcoal ink with soft marker washes for editorial emphasis and cool blue only for styled links and focus rings.

### Surfaces & Ink
- **Paper Background** (`#fdfdfc`, `--surface-background`): Primary page canvas.
- **Primary Ink** (`#111111`, `--content-primary`): Body prose, headings, and active links.
- **Name & Lead Ink** (`#20201e`, `#30302e`): Home header name and lead text.
- **Muted / Subtle Ink** (`rgba(0, 0, 0, 0.55)`, `#70706c`): Dates, captions, and footer metadata.
- **Code Surface** (`#f8f8f8`, `--surface-code`): Light surface for `<pre>` code blocks.
- **Terminal Surface** (`#141414`, `--surface-terminal`): Dark surface for terminal captures and video frames.

### Accents & Borders
- **Styled Link Blue** (`#1a68d1`, `--content-link-styled`): Editorial inline links when accented.
- **Focus Ring** (`#0066cc`, `--outline-focus`): `2px` keyboard focus outline.
- **Hairline Rules** (`#f2f2f2`, `#ededed`): Section dividers and table borders.
- **Marker Washes:** Default `#ebd38f`, Mint `#bde8cf`, Sky `#bfddf0`, Lilac `#dccbeb`, Peach `#f5cdbf`, Lemon `#f8ec9c`.

## Typography

Inter drives all prose and navigation at tight, readable sizes (`14px / 20px` at weight `460`), paired with JetBrains Mono for code blocks (`13px / 20px`) and inline code (`12px / 16px`).

- **Home Name:** `16px / 24px`, weight `600`, tracking `-0.1px`.
- **Essay Body:** `14px / 20px`, weight `460`, tracking `-0.09px`.
- **Section H2:** `14px / 20px`, weight `600`, paired with a `1px` `#f2f2f2` hairline rule.
- **Subsection H3:** `13px / 18px`, weight `600`, tracking `-0.05px`.
- **Captions & Footnotes:** `12px / 16px`, muted ink.

## Layout

Built on a `4px / 8px` rhythm (`--layout-spacing-xxs` `2px` through `--layout-spacing-96` `96px`):
- **Home Column:** `550px` max width (`--layout-home-column`), `80px` top inset, `108px` year rail (`--layout-year-rail`).
- **Essay Column:** `680px` max width (`--layout-post-column`), `16px` paragraph gap (`--post-p-gap`), `47px / 43px` figure vertical margins.
- **Desktop TOC Rail:** `160px` wide (`--layout-toc-width`), offset `48px` (`--layout-toc-gap`) beside the essay column.

## Elevation & Depth

Flat tonal layering with zero drop shadows. Hierarchy comes from spacing, `1px` hairline rules (`#f2f2f2`, `#ededed`), and subtle surface shifts (`#fdfdfc` paper vs. `#f8f8f8` code blocks and `#141414` media frames).

## Shapes

- **Inline pills (`code`, `mark`):** `4px` corner radius.
- **Code blocks & figures (`pre`, `figure`):** `8px` corner radius, zero heavy borders.
- **Page & list rows:** `0px` sharp editorial edges.

## Components

- **Code Block (`<pre>`):** `#f8f8f8` background, `8px` radius, `13px` JetBrains Mono, top-right copy button with `Copied` feedback.
- **Inline Code (`:not(pre) > code`):** `12px` JetBrains Mono (`--type-post-code-inline-size`), `0.08em 0.3em` padding, `rgba(0, 0, 0, 0.04)` fill.
- **Read-Only Task List (`.task-list-item`):** `14px x 14px` hand-drawn checkbox SVG aligned at `top: 3px`, `26px` left indent, `10px` vertical spacing, `disabled` and non-clickable.
- **Callout Boxes (`.callout` / `.callout.callout-brush`):** `27px 32px` padding on transparent background (`Figma 59:2116`); `.callout-brush` replaces the `1.5px` straight border with a double-pass handwritten ink brush SVG stroke via `::before`.
- **Highlighter Marks & Doodles:** `<mark>` variants (`sky`, `mint`, `peach`, `lilac`, `lemon`, `torn`, `loose`), `.mark-wavy`, `.mark-circle`, and `18px` inline SVG doodles.

## Do's and Don'ts

- **Do:** Use CSS custom properties from `:root` in `public/site.css` for every color, font size, and spacing step.
- **Do:** Keep inline `<code>` pills sparse in prose so reading rhythm stays smooth.
- **Do:** Keep checklists read-only in articles unless persistent user state exists.
- **Don't:** Add interactive widgets, floating cards, or multi-column marketing grids to reading surfaces.
- **Don't:** Hardcode hex colors or pixel sizes that bypass `:root` tokens.
