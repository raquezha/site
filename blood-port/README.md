# Blood site experiment

This is an independent native Blood static generator for the existing site, based on Astro commit `a364da6e13283c9e5ebca518918f90b68ee0a058`. It does not invoke Astro or copy its generated output. The existing Astro build remains the reference and default deployment path; the experiment is not a cutover.

## Run it

Install Blood 0.0.25 from the official release, Clang 16+, and Git. On macOS, you can use an installed LLVM toolchain and set BLOOD_CC to its clang binary. The script verifies the compiler version and clones the exact upstream source revision (427981f4d5a53da52eaa1f70b75170bd23c2de46).

```sh
BLOOD=/absolute/path/to/blood BLOODSITE_BIN=/absolute/path/to/bloodsite ./blood-port/build.sh /absolute/path/to/new-empty-output
python blood-port/serve.py 4322 /absolute/path/to/new-empty-output
```

The compiler uses its pinned native Blood YAML, Markdown, HTML and syntax packages; no npm, Astro or pre-rendered pages are used by the Blood build. The existing CSS, SVG/media, HTML layout snippets and browser-native JavaScript (including the transpiled iframe scene implementation) are deliberately preserved. This is **not** a claim that every line of client code is Blood or that this is a browser Wasm runtime.

The native generator reads Markdown frontmatter, excludes drafts, resolves dates and routes, sorts posts, renders article content, adds footnotes, heading IDs, TOC and code token colors, writes the homepage, articles, 404, iframe host, RSS and sitemap, and copies public assets. It does not publish telemetry from the experimental build.

## Evidence and reproduction

Use Node 24, Python 3 with Pillow and Chromium. Install the existing locked site dependencies (`npm ci`), then build the Astro baseline (`npm run build`). Build Blood into a fresh `blood-dist` directory. Run:

```sh
python blood-port/check-output.py .
python blood-port/check-fixture.py /path/to/compiled/bloodsite
blood-port/fetch-font-fixture.sh
# In two terminals:
python blood-port/serve.py 4321 dist
python blood-port/serve.py 4322 blood-dist
# In a third terminal:
CHROMIUM=/path/to/chromium node blood-port/compare.mjs blood-port/evidence-v3
python blood-port/compare-pixels.py blood-port/evidence-v3
# Stop the servers before running the existing UX & layout suite:
CHROMIUM=/path/to/chromium blood-port/run-tests.sh
```

The test-only font fixture vendors the previously verified Google Fonts Inter v21 CSS and 14 WOFF2 subsets, with the SIL Open Font License in `font-fixture/OFL.txt`. The original hashes in `font-fixture.sha256` are unchanged; the gate verifies them offline so upstream CSS negotiation or font revisions cannot change the visual comparison. Production font loading is unchanged. The test-only route fixture also prevents analytics requests. Screenshots are taken at device scale 1 with reduced motion. The existing Playwright tests are copied verbatim except for the fixture import (same assertions). The static test server serves the existing 404 document with a 404 status.

## Measured results (2026-12-28)

- Native build and generation succeeded on Linux x86_64 with Blood 0.0.25 and Clang 19.1.7. Astro baseline built successfully.
- 10 identical HTML route paths (home, 7 articles, 404, iframe), 7 identical RSS item records and sitemap route set, 55/55 public assets byte identical.
- Four synthetic content records: both draft flags excluded, date fallback and precedence and route normalization passed; same-day order passed for the fixture. This fixture asserts the expected behavior, not a second independently run Astro fixture.
- All 60 page loads (two variants, 10 routes, 3 widths: 1440, 390, 320) loaded Inter, had no page-level JS errors or horizontal overflow, and matched page scroll heights, heading lists/IDs and link text/hrefs.
- 54 full-viewport screenshot pairs: 43 pixel-identical, 54 within 2% pixel difference, maximum 0.200855%.
- 27 separate desktop component screenshot pairs: 13 exact, 18 within 2%; 9 code-block samples exceed the threshold. Maximum 6.878064% (Kitchen Sink code sample).
- All 14 existing targeted UX and parity/stress tests passed on both implementations. Includes keyboard focus, browser zoom, TOC scroll/footnotes/copy, disabled task checkboxes, layout at six widths and 404. The font and analytics resources were fixture-controlled as described above.

Pixel comparisons count every non-identical RGB pixel, not perceptual differences. Results cover the defined screenshots and test assertions, not all possible future content or browser/device combinations.

## What is not equivalent yet

In the first pass, Blood's native syntax lexer approximated GitHub Light, and component screenshots exposed differences. The native follow-up below fixes the measured code-color gap without Shiki; span boundaries and raster output still need not be identical. YAML/Markdown adapters are bounded to the current site: full Astro schema/error behavior, all GFM/Markdown edge cases, full smart punctuation grammar, draft development previews, SEO byte-for-byte equivalence and production analytics were not reproduced or exhaustively tested. Browser JS is preserved, not ported to Blood Wasm. No deployment or main change has been made.

The important result is that a genuine Blood generator can build the current site and pass substantive parity checks without copying Astro-produced HTML. It is not 100% equivalent, and it should not replace production yet.

## Native highlighter follow-up (same day)

No Shiki or Node runtime was added to the generator. `highlight.blood` implements bounded native tokenizers for XML, CSS, shell and YAML. Plain text inherits the existing code color; the original Blood lexer handles Kotlin and Swift with language-specific GitHub Light color mapping. These tokenizers are not general-purpose replacements for every TextMate grammar.

The final browser run, using the same pinned font fixture and browser, produced:
- 81/81 screenshot pairs within the existing 2% threshold; 63/81 exact.
- 54 viewport pairs: 45 exact; maximum 0.131945% difference.
- 27 component pairs: 18 exact; maximum 1.495444% difference.
- All 14 code block screenshots within 2%; 5 exact. All 14 also match text and non-whitespace inline foreground color per character, verified by `check-code-colors.py`.
- The XML example improved from 6.771% to 0.915%. The worst remaining pixel difference is a shell code block (1.495444%).
- The 14 existing UX/layout tests passed again on the final Blood output. All 60 page loads used Inter, no page-level JS errors or overflow, and matching scroll heights, headings, IDs and links.

```sh
python blood-port/check-code-colors.py dist blood-dist
```

The screenshot gate passes for the current site, not literal pixel-perfect parity or a proof for future syntax. The retained browser JS, HTML, CSS and assets are unchanged. No production cutover.

## Following the actual design instructions and testing new content

The site's DESIGN.md, AGENTS.md, and Kitchen Sink are authoritative. CSS/token files, images and source media scenes are unchanged. The 55 copied public assets retain their original bytes, not regenerated approximations.

Extended checks on the native highlighter build:
- All seven original screenshot tests passed against freshly captured Astro references in an isolated snapshot directory. No historical snapshots were committed in the baseline; no production goldens updated.
- Five original token/static checks, two media guardrail checks, and the original standalone NoCapture visual scene layout check passed. The cloud run has no Obsidian mirror; that conditional comparison was not run there.
- 31 extra screenshot pairs: 15 full article interiors (seven articles at 1440 and 390, plus Kitchen Sink at 320), six widget screenshots, and all five embedded SVG scenes at desktop and mobile widths. 31/31 within 2%, 20 exact, maximum pixel difference 0.056385%. Videos were paused at frame zero, images were loaded, all five iframes resized, and the widget toggled from Connected to Disconnected at every tested width. No missing images or page JS errors.
- Each of the 14 rendered code blocks copied exactly the original text, and actual clipboard contents matched Astro.
- The earlier synthetic frontmatter test excludes both draft markers from routes and RSS.

More important than another screenshot count: a new synthetic article caught six differences that the production pages did not expose. The fixture contains duplicate headings, a heading with an accented letter and emoji, repeated and multiline footnotes, a footnote-looking string inside code spans and fences, a bare URL ending in balanced parentheses, read-only tasks, and poetry format. Independent Astro and Blood builds initially disagreed on heading slug, reference count, continuation, two literal code cases and URL. Native fixes now pass all eight comparison fields, with no changes to any of the 69 existing generated files (byte-for-byte comparison with the prior measured Blood output). This preserves the earlier visual and interaction results.

Re-run extended checks:
```sh
CHROMIUM=/path/to/chromium blood-port/run-extended-tests.sh
```
For the new-content fixture, copy `fixtures/blood-unknown-fixture.md` into `src/content/writing` in a **disposable checkout only**. Independently build Astro and Blood there. Then:
```sh
python blood-port/check-unknown-fixture.py /path/to/astro-dist /path/to/blood-dist
```

These results do not establish the full CommonMark/GFM, TextMate, browser, SVG/video animation timing, or arbitrary future input contract. The complete site is still not a production cutover. New visual components and Markdown dialect cases need to enter the parity suite as they are added.

## Future-content contract and fail-closed publishing gate

The original site's visual parity was necessary, but it was not sufficient. A broader differential corpus initially matched only 12/25 valid fixture cases. It also found that malformed draft metadata could be treated as published. The latest generator enforces a stricter production boundary:

- Reject missing or malformed frontmatter, invalid known field types, duplicate YAML keys, invalid dates/sections/formats, unsafe or duplicate routes. Validate every record before writing public output; only valid boolean draft and string status flags control publication.
- Reject a nonempty output directory in the native binary itself, not only the shell wrapper. Never reuse a previous build folder that can contain stale published pages.
- Reject ignored/untracked public assets in a Git checkout. This enforces the site's existing media rule (only explicitly tracked published assets).
- Handle CRLF, optional metadata, duplicate/Unicode headings, escaped and case-insensitive footnote references, indented/tilde/longer fences, raw HTML headings and literal code/raw references, balanced URLs, email and www links, single-tilde strike, smart punctuation, unknown and unlabeled fences. Template replacement is single-pass, so data such as literal `{{CONTENT}}` or `{{OG_TYPE}}` cannot be reinterpreted as a template token.

Measured on the final native build:
- 30/30 named content fixtures match Astro on text, heading IDs, links, code text, footnotes, tasks, component structure, TOC and metadata; independent route set, RSS records and sitemap match. Both valid draft markers are excluded.
- 64/64 deterministic seeded mixed-content cases match on their text, headings, links, code text and task controls.
- 11/11 malformed or unsafe metadata fixtures fail closed, no output files; two intentionally reject unsafe/duplicate routes even when Astro accepts. The stale-output and ignored-public-asset guards reject test inputs.
- All 11 additional syntax samples now match exact non-whitespace inline colors and code text. The Astro reference registers a limited Blood TextMate grammar in `src/lib/blood-shiki.mjs`. The strict parity gate also rejects an intentionally injected color mismatch in a disposable Blood syntax fixture.
- All 69 current generated files are still byte identical to the previous tested Blood output, preserving the earlier actual-site screenshot and interaction evidence.

### One repeatable gate for future changes

```sh
# Required: Blood 0.0.25, Clang >=16, Node/npm, Git, Chromium, Python with Pillow and lxml.
# Use an empty output directory. Run locally or wire into CI deliberately.
BLOOD=/path/to/blood CHROMIUM=/path/to/chromium \
  blood-port/run-parity-gate.sh /absolute/path/to/new-evidence-directory
```

The gate copies current working sources to a disposable checkout, builds the trusted Astro reference and native Blood candidate independently, checks route/RSS/sitemap/assets, discovers all generated article routes (rather than today's seven), runs strict browser/screenshot/color/clipboard/media checks and the original regression tests, then runs the named, seeded, negative and deliberate-mismatch synthetic corpus. Missing screenshot pairs, dimension changes, more than 2% RGB difference, missing fonts, page errors, overflow or strict code-color divergence fail the gate. It does not alter main, deploy, update production goldens, or publish fixtures. Keep the Astro reference until an intentional cutover decision.

The gate is evidence for the tested contract, not a proof for arbitrary future Markdown, TextMate grammars, raw authored scripts, browser engines, media timing or font changes. It covers production mode; draft-inclusive Astro dev preview and cross-browser Safari/Firefox runs are separate unchecked areas. Native syntax remains bounded, not a universal TextMate reimplementation. Future changes must pass this gate or have their differences explicitly reviewed.
