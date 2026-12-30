# raquezha.net on blood-web
This third experimental build uses Anomaly's actual `web.View`, `web.Head`, `web.Document` and `web_build.Site` APIs. The homepage introduction, post lists, article shell and 404 are typed views. Trusted existing Markdown is rendered by the native Blood Markdown/highlighter from `blood-port`; the validated frontmatter parser, dates and RSS are guarded against unnoticed divergence. Static assets are copied without mutation. No Node/Astro is consulted in the candidate build.

**This is not a JavaScript-free browser rewrite.** It emits the existing navigation, copy/scroll-spy, iframe SVG renderer, and author-script snippets to preserve behavior. The framework reports tier 0 because no Blood-web runtime is required; that report does not count the retained user JavaScript. The five SVG scenes are JS/SVG, not WebGL, and MP4s are existing browser-decoded media, not encoded in Blood. The compiler/library are explicitly pre-alpha.

## Reproduce
- Prerequisites: Git, curl, Blood version in `pins.env`, Clang 16+, Python 3 (Pillow, lxml for tests), Node/npm, Chromium, ffprobe. Linux x86_64 official binary installation to an unused directory: `blood-web-port/setup-toolchain.sh /absolute/toolchain`. Use `BLOOD=/absolute/toolchain/blood` if not on PATH.
- `BLOODWEB_BIN=/absolute/new-binary blood-web-port/build.sh /absolute/new-output` builds from a tag resolved to exact source commit plus the pinned framework commit. It refuses stale output and checks tracked media in the original checkout. Do not point at production output.
- `BLOOD=/absolute/toolchain/blood CHROMIUM=/absolute/chromium BENCHMARK=1 blood-web-port/run-gate.sh /absolute/new-evidence` is the proposed combined runner: independent Astro and two Blood builds, strict code-color, future-corpus/draft safety, browser, video and CSS/SVG animation frame tests, and original Playwright tests. This combined wrapper was assembled from the individually executed verification commands; the remote CI workflow and one-shot wrapper were not exercised end to end. No deployment.
- `bench/build.py` performs interleaved 8-run static-generation trials, ignores first warmup, and measures 7-run medians/ranges. Blood binaries must already be compiled. `bench/browser.mjs` includes 8 browser navigation repetitions route/variant and compares actual decoded media; browser frame sampling uses ffprobe timestamps, not an assumed frame rate. `bench/css-motion.mjs` explicitly seeks existing CSS animations. Assets and font bytes are pinned for the comparison.

## Dependency maintenance
`renovate.json` uses git-tags for the compiler version and git-refs for the framework branch digest, with grouped PRs and no automerge. Renovate 45.56.4 extracted the actual pins and, in a disposable local lookup, proposed v0.0.24 → v0.0.25 and c5a0403… → 0cad9e7…. The initial github-releases approach required a token; git-tags resolved without it. The compiler installer refuses a tag without an official matching checksum-verified release binary. The exact resolved commit and binary checksum for each experiment should be recorded before publishing. No custom updater was needed, and no hosted Renovate app or workflow was enabled. To activate it, configure the hosted Renovate installation to target the separate experimental branch and require the parity check before merges.

## December 29 compatibility check

Blood 0.0.26 and Blood-web dev commit `49f7dca595840836a4edbdd2894113de9f5e3cd0` compiled in an isolated Linux copy. The new web generator produced 72 files identical to the previous generator on the same input (the extra three files are local doodles). The native and web generators each passed 94 positive Markdown cases, 11 invalid metadata cases, the stale output guard and the deliberate syntax mismatch test. All 29 original browser tests, the interior and clipboard checks, and the 14 code color comparisons passed. This is a compatibility check, not a new performance benchmark. Earlier 0.0.25 results remain tied to those pins.

The parity workflow now runs for pull requests targeting main or the experimental branch. The repository's existing Renovate configuration manages both Blood pins, groups their changes, and keeps automerge disabled. The site now runs on Blood-web, with the Astro rollback branch preserved. Main requires the GitHub Actions build and parity checks on an up-to-date pull request.

### Browser payload and navigation guardrails

`payload-budget.json` records reviewable per-page raw HTML and inline-JS ceilings
from deployed commit `c42b5488f389ae79ced17d847cc3906a705b2627` (12% HTML / 15%
JS margin, with small fixed minima). New normal article routes have a bounded
80 KiB HTML / 12 KiB inline-JS allowance. New embedded pages and external scripts
require explicit review. The two existing WASM demos are separately checked for
the exact 1,803-byte module digest. This is a regression guard, not an arbitrary
media library cap or general-purpose security scanner.

`check-production.py` verifies the final artifact; the parity gate also runs the
payload checks and adversarial fixtures. Existing interleaved browser load trials
now enforce request/byte caps and a broad same-run Astro-relative median timing
ceiling. The latest successful hosted baseline (PR #8) measured a maximum of 5 / 42 resources and 75,733 / 2,081,648 resource bytes on home / Kitchen Sink; the guard allows 10 / 52 and 100,000 / 2,600,000 respectively. Two representative mobile article links also receive three fresh-context
cold/warm trials, using 150 ms RTT and 250 KiB/s controlled loopback, cacheable
gzip HTML, and the existing pinned font fixtures. The 2026-12-30 deployed artifact
measured cold medians 821 / 954 ms and warm 431 / 422 ms (Figma / Penpot),
8,888 / 11,194 encoded HTML bytes, 13 / 9–10 resource entries, and zero warm
document transfer or redirects. Limits intentionally tolerate CI variance; they
detect substantial regressions, not small performance changes. They are not
claims about Internet latency or mobile device speeds. Review changes to budgets
alongside the feature that warrants them.
