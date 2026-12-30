# raquezha.net

[![Deploy GitHub Pages](https://github.com/raquezha/site/actions/workflows/deploy.yml/badge.svg)](https://github.com/raquezha/site/actions/workflows/deploy.yml)

Personal site and essays at [raquezha.net](https://raquezha.net), generated with [Blood-web](https://github.com/anomalyco/blood-web). Layout and typography inspired by [Benji Taylor](https://benji.org).

## Writing a post

Add a Markdown file in `src/content/writing/`:

```md
---
title: "Post title"
shortTitle: "Short TOC title"
date: "YYYY-MM-DD"
status: "published"
description: "Short summary for search and sharing."
---

Your article in Markdown.
```

Posts show up on the home page sorted newest first. Optional frontmatter fields:

- `section: "writing" | "personal"` (defaults to `writing`)
- `format: "prose" | "poetry"` (preserves line breaks when set to `poetry`)
- `routeOverride: "/writing/custom-slug"`

To add acknowledgements, write an `## Acknowledgements` section directly in the Markdown prose right before footnotes. It appears in the sticky table of contents and sits cleanly above the footnote divider.

## Local development

See [Blood-web build and parity checks](blood-web-port/README.md) for compiler setup. Build into a new empty output directory.

```sh
blood-web-port/build.sh dist
python blood-web-port/bench/serve-range.py 4321 dist
```

Open `http://localhost:4321`. Astro remains solely as a regression reference during migration; its npm development and build commands do not generate the deployed site.

## Build and test

The production output is generated into `dist/` by Blood-web. The separate parity workflow compares the original Astro reference, native Blood and Blood-web.

## Deployment

Every push to `main` builds with Blood-web and deploys to GitHub Pages via `.github/workflows/deploy.yml`.

GitHub Pages is enough for this site. It serves static HTML from `dist/` with free HTTPS and respects `public/CNAME` (`raquezha.net`) once your domain DNS records point to GitHub Pages.
