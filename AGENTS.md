# AGENTS.md

Guidelines for agents working in `raquezha/site`.

## Environment & Deployment

- **Live source of truth:** `macmini:~/RQZ/personal/site` (SSH host `macmini`).
- If editing from another machine (e.g. Arch Linux), sync changes with `rsync`, run tests on `macmini`, and commit/push from `macmini`:
  ```sh
  rsync -avz <local-file> macmini:~/RQZ/personal/site/<local-file>
  ssh macmini "cd ~/RQZ/personal/site && PATH=/opt/homebrew/bin:/usr/bin:/bin npm test"
  ```
- Pushing to `main` deploys to GitHub Pages via `.github/workflows/deploy.yml`.

## Commit Hygiene & Release Rules

- **One commit per article publish:** When publishing a new article, bundle the article Markdown (`status: "published"`), its unignored public media assets, and any dedicated test/scene fixtures into exactly **one** clean commit (e.g. `content: publish <Title> article and deterministic media pipeline`). Do not pollute git history with intermediate wording tweaks or drafting WIP commits.
- **Kitchen Sink exception:** `src/content/writing/kitchen-sink.md` is an active test fixture and component catalog; it can be updated alongside UI feature commits or standalone test changes.
- **Updating existing articles:** Polishing or updating previously published articles over time is completely fine; keep revisions focused in a single clean commit per update.
- **Separate UI and foundations:** Always isolate site CSS, token updates, new doodle badges, and core layout changes into their own `feat(ui): ...` commit, separate from article content commits.

## Content & Media Rules

- Posts live in `src/content/writing/*.md`. Keep unfinished posts as `status: "draft"` so they are excluded from production builds.
- `public/images/*` is gitignored by default; explicitly unignore (`!public/images/<asset>`) only media referenced by published posts.
- **Self-contained diagram SVGs:** Diagram SVGs using custom fonts (`Caveat`, `Inter`) must embed base64 WOFF2 `@font-face` rules inside `<style>` so they render identically on macOS, Linux, and Obsidian without system font fallbacks.
- **Mirror media to Obsidian:** Whenever an SVG, image, or video in `public/` is added or updated for an article, copy the exact file to the matching `~/RQZ/notes/articles/.../assets/` folder in the same turn so both repos stay byte-identical.

## Local Authoring Preflight (before user review)

- A rendered private preview is **not** Astro/Blood-web parity. When introducing or editing fenced code, syntax-highlighted source, visual components, or interactions, run the focused preflight **before** asking the user to review it. Fix relevant differences at authoring time rather than first discovering them in release CI.
- From an isolated checkout of the current renderer, using Node 24 and the verified pinned Blood compiler:
  ```sh
  BLOOD=/absolute/verified-toolchain/blood python3 blood-web-port/author-preflight.py \
    my-article /absolute/private-draft.md
  ```
  The slug is the intended writing route, not the draft filename. The preflight snapshots only tracked source/public files; it marks only the selected copy as published in a disposable non-Git build input. It installs the locked Astro dependencies, compiles the exact checked-out Blood-web renderer, compares selected code text/language/color using the strict release checker, validates local assets and links, and applies existing production payload guards. It never modifies the source draft, stages files, uploads evidence, starts a public server, or deploys.
- If an unpublished image or SVG is not yet tracked, add explicit `--asset /absolute/file public/desired.svg` arguments. Never copy all ignored media. To compare a different isolated source/worktree, pass `--checkout /absolute/checkout`.
- Figures/images trigger the scoped desktop/390px/320px browser checks. Use `--visual` for other UI changes. For reusable components, add `--component component-id` (repeat as needed): it requires the specimen in both article and Kitchen Sink, including scoped visual/code checks. Article-specific art need not duplicate the entire composition in Kitchen Sink.
- New interactions require a deterministic tracked release fixture, not just a successful static screenshot. Pass `--fixture blood-web-port/bench/example.mjs#verifyExample` (repeat as needed), reusing the release fixture contract `(page, width, engineName, evidenceDir, baseURL)`. Test actual states, reduced motion, pause/accessibility where applicable, and completeness. For video or iframe additions preserve existing release fixture coverage and its registration. Use the existing pinned font fixture; private browser requests stay on localhost except for locally fulfilled pinned dependencies.
- The local native generator cache holds **only executables**, keyed on exact resolved source tag, pinned Blood-web commit, compiler binary/store, build source, platform and toolchain identity/environment. Cached bytes are checksum-verified; `--no-cache` forces a fresh compile. The locked dependency install still runs in the temporary workspace. Never reuse a stale hand-built preview generator as parity evidence.
- A passing preflight is scoped authoring evidence only. **The complete existing protected build/parity, payload limits, future corpus, native reference, browser/media/animation tests and post-deploy live verification remain mandatory before/after publication.** Do not skip or replace them to make an article deploy faster.

## Showing Images To The User

When the user asks to **see**, **show**, or **compare** images, do not claim they rendered in chat unless the user confirms pixels appeared.

On Cursor↔pi bridge runs, `Read` / `image()` often returns a **text description** of the PNG to the model. Markdown `![](...)` links also do not render local scratch files. Writing “here they are” after a description-only tool result is a lie.

### Required tool call (macOS Preview)

Locate or write the PNG under the repo, then call **Shell** exactly like this (absolute paths):

```text
Shell
command: open /Users/raquezha/RQZ/personal/site/scratch/article-figures/side-by-side/fixed-home.png /Users/raquezha/RQZ/personal/site/scratch/article-figures/side-by-side/compact-parity.png
```

Then tell the user the absolute paths and that Preview should have opened. Ask once whether they can see the images. Do not keep re-calling the same show path hoping chat will suddenly paint pixels.

### Secondary tool calls (inspect only unless the user confirms pixels)

**Read** absolute PNG path — for the agent to inspect composition. Treat the result as a description unless the user says they saw the image:

```text
Read
path: /Users/raquezha/RQZ/personal/site/scratch/article-figures/side-by-side/fixed-home.png
```

**pi__codemode** `tools.read` + `image()` — may attach pixels on some pi surfaces; still not a substitute for Preview on Cursor↔pi bridge:

```js
const block = await tools.read({ path: "/Users/raquezha/RQZ/personal/site/scratch/article-figures/side-by-side/fixed-home.png" });
image(block);
```

If Preview is unavailable: serve a temp copy from the local Astro preview and give a `http://127.0.0.1:4321/...` URL, or paste the absolute path for the user to open.

### Deterministic figure parity

For article-figure parity proofs, also follow `topics/deterministic-media/Deterministic Image Standard.md` in the notes vault: compose historical evidence, do not recreate it, and show side-by-sides with the required `open` Shell tool call above.

## Footnotes & Typography Conventions

Follow the `benji.org` footnote styling in `public/site.css` (`.post sup` and `.post .footnotes`), which applies globally across all articles:

- **Inline footnote references:** `.post sup` uses `color: var(--content-nav-default)`, `font-size: 0.6em`, `font-weight: 460`, `line-height: 1`, and `padding: 0 0 0 0.35em`. `.post sup a` inherits that muted color with `text-decoration: none` and transitions to `var(--content-primary)` on `:hover`.
- **Uniform muted style:** Footnotes use `11px` / `15px` in `var(--content-nav-default)`. `.post .footnotes :is(p, strong, code)` inherits font, size, weight, and color with transparent background. Avoid adding bold or pill code styling inside footnotes.
- **Exponent numbers:** `.post .footnotes ol` uses `list-style: none` with `li::before` (`content: counter(list); font-size: 0.45rem;`) positioned at `right: 100%; top: 0` to render superscript-style footnote numbers.
- **Clickable row backref (no `↩` arrow):** `.post .footnotes a.data-footnote-backref` is visually hidden (`text-indent: -9999px; overflow: hidden`) and stretched over the footnote item (`position: absolute; inset: 0; bottom: 0.5em; z-index: 1`) so clicking anywhere on the footnote line jumps back to the inline reference.
- **Inline footnote links:** `.post .footnotes a` uses `color: inherit`, and `.post .footnotes li p a:not(.data-footnote-backref)` sits at `position: relative; z-index: 2` so inline links remain clickable above the row backref overlay.

## Article Bottom Order & Acknowledgements (benji.org Conventions)

The bottom of an article strictly follows this flow order:
1. **Article Body:** Main prose, headings, code, and figures.
2. **`## Acknowledgements` (if present):** Must be written as an `## Acknowledgements` section heading directly in Markdown. Never use frontmatter `acknowledgements: [...]`.
   - Because it is an `H2`, it automatically appears in the sticky Table of Contents rail (`.post-toc`).
   - It renders cleanly above footnotes, without a section ruler (`display: none` on `::after`).
   - Paragraphs inside are styled at 11px / 15px muted text.
   - Only include Acknowledgements if you are thanking real collaborators, reviewers, or colleagues. If none, omit the heading entirely. Never use filler or specimen credits.
3. **Footnotes (`.footnotes`):** Footnotes sit at the very bottom after Acknowledgements.
   - Preceded only by a 50px hairline divider rule (`var(--outline-rule)`).
   - Footnotes have no section heading and never appear in the Table of Contents.

## Section Spacing, Media & Viewport Fade (benji.org Conventions)

Follow these global layout and breathing room conventions in `public/site.css`:

- **Top viewport scroll dissolve:** `body.is-post::before` renders a 128px (8rem) fixed overlay with `pointer-events: none` and `z-index: 30`. It uses a 12-stop eased linear gradient so text and media floating upward dissolve smoothly into the top edge as the user scrolls.
- **Section breathing room (`h2`):** `.post h2` uses 64px (`--layout-spacing-3xl`) above the heading and 24px (`--layout-spacing-l`) below it.
- **Hairline section ruler:** `.post h2::after` renders a 1px `#f2f2f2` (`var(--outline-subtle)`) horizontal rule that extends from the heading text out to the right margin.
- **Media and figure breathing room:** `.post figure` uses 40px (`var(--layout-spacing-40)`) above and 48px (`var(--layout-spacing-xxl)`) below. Captions are centered, muted, and sized at 13px.
- **Code block spacing:** Code blocks use 32px (`var(--layout-spacing-xl)`) top margin with 8px border radius and tokenized border colors.
