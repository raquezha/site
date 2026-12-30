---
title: "So I tried Blood."
date: "2026-12-30"
status: "published"
routeOverride: "/writing/exploring-blood"
---

I wanted to learn [Blood](https://blood-lang.org/)<img src="/doodle-blood.svg" width="18" height="18" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" />.

Blood is an open-source systems language from [Anomaly](https://github.com/anomalyco), still in pre-alpha. It compiles to <mark class="peach">native code and WebAssembly</mark>, with a focus on [memory safety](https://en.wikipedia.org/wiki/Memory_safety) and built-in tools for checking program behavior, such as [model checking](https://github.com/anomalyco/blood/blob/dev/pkg/verify/README.md) and [property tests](https://github.com/anomalyco/blood/blob/dev/README.md#find-a-pagination-error).[^1]

I already had two things I could experiment with: [Kinsena](https://github.com/raquezha/kinsena)<img src="/doodle-kinsena.svg" width="18" height="18" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" />, my payday checklist written in Rust<img src="/doodle-rust.svg" width="18" height="18" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" />, and [this site](https://raquezha.net/)<img src="/doodle-website.svg" width="18" height="18" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" />. I didn't want to put a production app behind a compiler, a UI toolkit, and a deployment process I was still learning.

I wanted to see if I could rebuild this site in Blood <span class="mark-circle">without changing what you see</span>. The [Kitchen Sink article](/writing/kitchen-sink/) was my test.

## Blood to WebAssembly

I wanted to find out whether a function written in Blood could run inside an ordinary website.

<figure>
  <img src="/images/blood/blood-to-browser.svg" alt="Blood function compiled to WebAssembly, called from JavaScript, and displayed in the Kinsena demo." width="640" height="154" style="width: 100%; height: auto;" />
</figure>

### Twelve days until payday

Every payday, I use [Kinsena](https://github.com/raquezha/kinsena) to list the bills I need to cover, set aside the money for them, and check them off after I pay. It leaves me with one question: how much can I spend each day until my next payday? So I tried that calculation in Blood. Rather than rewrite Kinsena, I made a [small demo](/images/blood/Kinsena.html).

### The peso that didn’t exist

With ₱7,151 left and twelve days to go, rounding to the nearest peso gives ₱596 a day. Spend that amount for twelve days and I’m ₱1 short. Even rounding to the nearest centavo overshoots by four centavos.

I used integer centavos and rounded down instead. ₱595.91 a day leaves eight centavos for the next calculation.

<figure>
  <iframe class="scene-iframe" src="/images/blood/blood-live-demo.html" title="Live Blood WebAssembly example" loading="lazy" scrolling="no" style="width: 100%; height: 320px; border: 0;"></iframe>
</figure>

Here’s the Blood function running in that illustration.

```blood
@export("daily")
pub fn daily(remaining: i64, days: i64) -> i64 {
    if days <= 0 || remaining <= 0 { 0 } else { remaining / days }
}
```

The same arithmetic works in Rust or JavaScript.

### Compiling the function

[<code class="hex-badge" style="background-color: #EDEDED; color: #141414;">Blood 0.0.22</code>](https://github.com/anomalyco/blood/releases/tag/v0.0.22)[^2] accepted the function, but my first three tests failed. I hadn't declared `daily` as an exported symbol in `package.blood`. That declaration makes the function available to code outside Blood.

```text
ffi: Ffi { symbols: ["daily"] }
```

After that, all three tests passed. I used Clang 19 and LLD 19 to compile it for WebAssembly.

```sh
blood check
blood test
blood build --target wasm32 --emit cdylib --opt z -o ../daily.wasm
```

The result was a <mark>1,803-byte WebAssembly module</mark> with no imports. The browser doesn't need Blood installed. JavaScript passes the remaining balance in centavos and the number of days to the compiled function, then displays the result. The calculation itself runs in Blood, compiled to WebAssembly. The [original demo](/images/blood/Kinsena.html) has a JavaScript fallback.

## Finding a bug with Blood

After trying Blood in the browser, I wanted to see if it could help me find bugs in Kinsena.

When I pay a bill, I check it off. Kinsena isn't paying the bill for me. It's just a checkbox. But what if my internet connection drops and my phone sends the same request twice?

I tried this with Blood’s [`verify`](https://github.com/anomalyco/blood/blob/dev/pkg/verify/README.md) package. I wrote a [small model](/images/blood/model.test.blood) and intentionally added two bugs to see if Blood could catch them. It caught both.

So I went back to [my Rust code](https://github.com/raquezha/kinsena/blob/8db2c0d/backend/src/services/mod.rs). Turns out I was flipping the checkbox every time a request came in. Send it twice and my paid bill becomes unpaid.

I [changed the Rust code](https://github.com/raquezha/kinsena/commit/b656f7b)[^3] and added tests. I now tell the server whether the bill is paid or unpaid instead of telling it to flip the checkbox. The old endpoint still has the same problem.

[Try the simulated retry](/images/blood/blood-payment-replay.html) or check the [Rust reference tests](/images/blood/reference.rs). This was a test of the model, not the entire app.

## Bloody rewrite

I asked my AI agent to rewrite this site’s generator in <code class="hex-badge" style="background-color: #EDEDED; color: #141414;">Blood 0.0.25</code>, without changing the design. It reads Markdown and frontmatter, generates <span style="white-space: nowrap;">HTML<img src="/doodle-html.svg" width="16" height="16" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" /></span>, <span style="white-space: nowrap;">RSS<img src="/doodle-rss.svg" width="16" height="16" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" /></span> and a sitemap, and copies the existing assets. Astro<img src="/doodle-astro.svg" width="18" height="18" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" /> was the reference.

The first build produced the same ten routes, seven RSS entries and 55 public assets. All fourteen original tests passed, but nine isolated code blocks still differed from Astro.

The native Blood highlighter was initially missing language support and token colors. After adding <span style="white-space: nowrap;">XML<img src="/doodle-xml.svg" width="16" height="16" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" /></span>, <span style="white-space: nowrap;">CSS<img src="/doodle-css.svg" width="16" height="16" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" /></span>, <span style="white-space: nowrap;">shell<img src="/doodle-shell.svg" width="16" height="16" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" /></span> and <span style="white-space: nowrap;">YAML<img src="/doodle-yaml.svg" width="16" height="16" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" /></span> support and adjusting <span style="white-space: nowrap;">Kotlin<img src="/doodle-kotlin.svg" width="16" height="16" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" /></span> and <span style="white-space: nowrap;">Swift<img src="/doodle-swift.svg" width="16" height="16" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" /></span> highlighting, all fourteen existing code blocks matched. The screenshot gate passed 81 comparisons, 63 pixel for pixel.

<figure>
  <iframe class="scene-iframe" src="/images/blood/blood-code-compare.html" title="Compare Blood syntax highlighting before and after" loading="lazy" scrolling="no" style="width: 100%; height: 270px; border: 0;"></iframe>
  <figcaption>Actual XML code block captures. Switch between before and after.</figcaption>
</figure>

One thing I learned from the rewrite: <mark class="peach">familiar Rust-like syntax does not mean familiar behavior</mark>. Blood made the agent deal explicitly with string ownership, effect declarations, workspace setup and linking.

## Bloody test

A site can look identical today and <mark class="peach">still break on tomorrow’s Markdown</mark>. I asked the agent to try new headings, footnotes, code blocks and links. It found six mismatches, then fixed them without changing any of the 69 existing output files.

A bigger issue surfaced in a synthetic test. <mark class="lemon">Invalid draft metadata could publish a page that Astro would reject</mark>. No actual draft was exposed. The generator now rejects bad metadata, unsafe or duplicated routes, and stale output directories before writing anything.

The resulting gate passed 94 new Markdown fixtures and rejected all eleven invalid metadata cases. It tests my site’s current and anticipated content, not every feature Astro has accumulated over the years.

## Bloody savior

I could have kept building my own generator. Then I found [<mark class="peach">blood-web</mark>](https://github.com/anomalyco/blood-web)<img src="/doodle-github.svg" width="18" height="18" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" />. It already provides reusable components, layouts and static generation. It feels familiar if you’ve used Astro, even though its tooling is still young.[^4]

So I tried all three: Astro, native Blood and Blood-web. The third version uses the official framework’s component and site-building APIs while keeping the native Blood Markdown and highlighting.

<style>
.blood-bench{position:relative;margin:24px 0}
.blood-bench .bench-options{display:flex;gap:20px;align-items:center;flex-wrap:wrap;margin-bottom:10px}
.blood-bench .bench-options button{min-height:38px;color:var(--content-muted);padding:4px 0;text-decoration:underline;text-decoration-color:var(--outline-rule);text-underline-offset:4px}
.blood-bench .bench-options button[aria-pressed="true"]{color:var(--content-primary);font-weight:500;text-decoration:none}
.blood-bench .bench-context{font-size:13px;color:var(--content-muted);margin:0 0 12px}
.article .blood-bench .bench-summary th:first-child,.article .blood-bench .bench-summary th:not(:first-child),.article .blood-bench .bench-summary td{width:33.333%;text-align:left;padding-right:18px;font-size:var(--type-post-body-size);white-space:nowrap}
.blood-bench .bench-summary td:last-child,.blood-bench .bench-summary th:last-child{padding-right:0}
.blood-bench .bench-summary .bench-ink svg{margin-left:0}
.blood-bench .bench-all{margin-top:16px}.blood-bench .bench-all summary{font-size:12px;color:var(--content-muted);cursor:pointer;text-decoration:underline;text-decoration-color:var(--outline-rule);text-underline-offset:3px}.blood-bench .bench-all table{margin-top:10px}
@media(max-width:520px){.blood-bench .bench-options{gap:12px}.blood-bench .bench-options button{font-size:12px}.article .blood-bench .bench-summary th:first-child,.article .blood-bench .bench-summary th:not(:first-child),.article .blood-bench .bench-summary td{font-size:12px;padding-right:10px}}

.article .blood-bench table{display:table;table-layout:fixed;overflow:visible;width:100%;margin:0 0 8px}
.article .blood-bench th,.article .blood-bench td{padding:7px 7px 7px 0;min-width:0;font-variant-numeric:tabular-nums}
.article .blood-bench th:first-child{width:43%;text-align:left;white-space:normal}
.article .blood-bench th:not(:first-child),.article .blood-bench td{text-align:right;width:19%;white-space:nowrap}
.article .blood-bench td:last-child,.article .blood-bench th:last-child{padding-right:0}
.blood-bench tr[data-i]{cursor:pointer}.blood-bench button{background:none;border:0;color:inherit;font:inherit;line-height:inherit;text-align:left;cursor:pointer;padding:0;font-weight:400}
.blood-bench button:hover{color:var(--content-primary);text-decoration:underline;text-decoration-color:var(--outline-rule);text-underline-offset:3px}.blood-bench button:focus-visible{outline:2px solid var(--outline-focus);outline-offset:2px}
.blood-bench [aria-pressed="true"]{font-weight:500}.blood-bench .bench-number{display:inline-block;position:relative;white-space:nowrap}
.blood-bench .bench-ink{display:none;position:relative;width:100%;height:6px;margin-top:2px}
.blood-bench tr[data-selected] .bench-ink{display:block}
.blood-bench .bench-ink svg{display:block;width:var(--pct);height:6px;margin-left:auto;overflow:visible;transform-origin:left;transform:scaleX(0)}
.blood-bench tr[data-selected] .bench-ink svg{animation:bench-draw .75s ease-out forwards}
@keyframes bench-draw{to{transform:scaleX(1)}}
.blood-bench .bench-detail{font-size:var(--type-post-body-size);line-height:var(--type-post-body-lh);margin:8px 0 0;color:var(--content-primary)}
.blood-bench .bench-direction{font-size:12px;line-height:16px;color:var(--content-muted);margin:0 0 6px}
.blood-bench .bench-tap{display:none}
@media(max-width:1119px){.blood-bench .bench-tap{display:inline}}
@media(max-width:520px){.article .blood-bench table{font-size:12px;line-height:17px}.article .blood-bench th:first-child{width:40%}.article .blood-bench th:not(:first-child),.article .blood-bench td{width:20%;white-space:normal}.article .blood-bench th,.article .blood-bench td{padding-right:3px}.article .blood-bench td{white-space:nowrap;font-size:11px}.blood-bench .bench-detail{font-size:13px;line-height:18px}}
@media(prefers-reduced-motion:reduce){.blood-bench tr[data-selected] .bench-ink svg{animation:none;transform:none}}

@media(max-width:520px){.blood-bench .blood-compare-cue{display:none}}
</style>

<figure>
  <iframe class="scene-iframe" src="/images/blood/blood-site-compare.html" title="Compare Astro and Blood-web screenshots" loading="lazy" scrolling="no" style="width: 100%; height: 480px; border: 0;"></iframe>
  <figcaption>Actual 390px Kitchen Sink screenshots.</figcaption>
</figure>

### How fast is it?

We measured 30 builds from scratch and 360 browser loads with the same content, browser, fonts and network conditions.

<div class="blood-bench" id="blood-bench">
<div class="bench-options" role="group" aria-label="Compare benchmark scenarios"><button type="button" data-option="0" aria-pressed="false">Build from scratch</button><button type="button" data-option="1" aria-pressed="false">Add an article</button><button type="button" data-option="2" aria-pressed="false">Load the site</button><span class="blood-compare-cue" aria-hidden="true"><svg viewBox="0 0 44 20" width="44" height="20" aria-hidden="true" fill="none"><path d="M42 4 C30 1 20 7 3 13 M3 13 L12 5 M3 13 L15 16" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round"/></svg><span>click to compare</span></span></div>
<p class="bench-context" id="bench-context">A clean build, including compilation.</p>
<table class="bench-summary" aria-label="Selected benchmark"><thead><tr><th scope="col">Astro</th><th scope="col">Native Blood</th><th scope="col">Blood-web</th></tr></thead><tbody><tr><td><span class="bench-number">2.09 s</span><span class="bench-ink" aria-hidden="true"><svg style="--pct:9.3890%" viewBox="0 0 120 8" preserveAspectRatio="none"><path d="M1 5.5 Q 32 2.5, 64 4.8 T 119 3.8" fill="none" stroke="#2A2A28" stroke-width="1.6" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg></span></td><td><span class="bench-number">20.24 s</span><span class="bench-ink" aria-hidden="true"><svg style="--pct:90.9254%" viewBox="0 0 120 8" preserveAspectRatio="none"><path d="M1 5.5 Q 32 2.5, 64 4.8 T 119 3.8" fill="none" stroke="#2A2A28" stroke-width="1.6" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg></span></td><td><span class="bench-number">22.26 s</span><span class="bench-ink" aria-hidden="true"><svg style="--pct:100.0000%" viewBox="0 0 120 8" preserveAspectRatio="none"><path d="M1 5.5 Q 32 2.5, 64 4.8 T 119 3.8" fill="none" stroke="#2A2A28" stroke-width="1.6" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg></span></td></tr></tbody></table>
<p class="bench-detail" id="bench-detail" aria-live="polite">Astro is fastest.</p>
<details class="bench-all"><summary>All benchmark measurements</summary><table aria-label="All measured medians"><thead><tr><th scope="col">Measurement (median)</th><th scope="col">Astro</th><th scope="col">Native Blood</th><th scope="col">Blood-web</th></tr></thead><tbody><tr><th scope="row">Cold build</th><td>2.09 s</td><td>20.24 s</td><td>22.26 s</td></tr><tr><th scope="row">Generation with cached compiler output</th><td>1,789 ms</td><td>34.9 ms</td><td>31.0 ms</td></tr><tr><th scope="row">Add an article (warm)</th><td>1,763.5 ms</td><td>38.2 ms</td><td>34.3 ms</td></tr><tr><th scope="row">Cold build peak child RSS</th><td>418.6 MiB</td><td>614.3 MiB</td><td>650.4 MiB</td></tr><tr><th scope="row">Output size</th><td>8.636 MB</td><td>8.654 MB</td><td>8.652 MB</td></tr><tr><th scope="row">Desktop homepage load</th><td>35.9 ms</td><td>35.8 ms</td><td>35.7 ms</td></tr><tr><th scope="row">Throttled mobile homepage</th><td>712.3 ms</td><td>711.5 ms</td><td>707.9 ms</td></tr><tr><th scope="row">Original mobile Kitchen Sink</th><td>3,047.5 ms</td><td>3,064.6 ms</td><td>3,389.5 ms</td></tr><tr><th scope="row">Corrected mobile Kitchen Sink</th><td>3,043.0 ms</td><td>3,065.8 ms</td><td>3,050.8 ms</td></tr></tbody></table></details>
</div>

<script>
(()=>{const root=document.getElementById("blood-bench"),buttons=[...root.querySelectorAll("[data-option]")],row=root.querySelector(".bench-summary tbody tr"),data=[["Cold build", [2.09, 20.24, 22.26], ["2.09 s", "20.24 s", "22.26 s"], "Astro is fastest. A fresh Blood build compiles the generator first.", "time"], ["Generation with cached compiler output", [1789, 34.9, 31.0], ["1,789 ms", "34.9 ms", "31.0 ms"], "Blood-web: 31 ms with the compiler output cached.", "time"], ["Add an article (warm)", [1763.5, 38.2, 34.3], ["1,763.5 ms", "38.2 ms", "34.3 ms"], "Blood-web: about 51× faster here. Deployment excluded.", "time"], ["Cold build peak child RSS", [418.6, 614.3, 650.4], ["418.6 MiB", "614.3 MiB", "650.4 MiB"], "Astro uses less peak memory.", "memory"], ["Output size", [8.636, 8.654, 8.652], ["8.636 MB", "8.654 MB", "8.652 MB"], "Almost identical output sizes.", "size"], ["Desktop homepage load", [35.9, 35.8, 35.7], ["35.9 ms", "35.8 ms", "35.7 ms"], "Almost identical desktop load times.", "time"], ["Throttled mobile homepage", [712.3, 711.5, 707.9], ["712.3 ms", "711.5 ms", "707.9 ms"], "Almost identical mobile load times.", "time"], ["Original mobile Kitchen Sink", [3047.5, 3064.6, 3389.5], ["3,047.5 ms", "3,064.6 ms", "3,389.5 ms"], "Blood-web: about 342 ms slower before the fix.", "time"], ["Corrected mobile Kitchen Sink", [3043.0, 3065.8, 3050.8], ["3,043.0 ms", "3,065.8 ms", "3,050.8 ms"], "After the fix: only about 8 ms apart.", "time"]],scenarios=[["Build from scratch", 0, "A clean build, including compilation.", "Astro is fastest."], ["Add an article", 2, "Rebuild the site after adding one article.", "Blood-web is about 51× faster here. Deployment excluded."], ["Load the site", 8, "Kitchen Sink on a throttled mobile connection, after the fix.", "Almost identical load times."]];let played=false;
function pick(i){played=true;const opt=scenarios[i],values=data[opt[1]][1],labels=data[opt[1]][2],min=Math.min(...values),max=Math.max(...values);buttons.forEach((b,j)=>{b.setAttribute("aria-pressed",String(i===j));b.classList.toggle("mark-underline",i===j)});row.removeAttribute("data-selected");row.querySelectorAll("td").forEach((cell,j)=>{const n=cell.querySelector(".bench-number");n.textContent=labels[j];if(values[j]<=min*1.015){const m=document.createElement("mark");m.className="mint bench-best";m.textContent=labels[j];n.replaceChildren(m)}cell.querySelector("svg").style.setProperty("--pct",(100*values[j]/max)+"%")});void row.offsetWidth;row.setAttribute("data-selected","");document.getElementById("bench-context").textContent=opt[2];document.getElementById("bench-detail").textContent=opt[3]}
buttons.forEach((b,i)=>b.addEventListener("click",()=>pick(i)));
let watch=new IntersectionObserver(entries=>{if(entries.some(e=>e.isIntersecting)){if(!played)pick(0);watch.disconnect()}},{threshold:.1});watch.observe(root);
})();
</script>


The warm generator is fast. A completely fresh build still takes much longer because Blood has to compile it first. Visitors receive almost the same files, so the homepage load time barely changes.


Ten runs per version also generated the site after adding another article. All produced the new page, homepage entry, RSS and sitemap. That is local generation time, not deployment time.

### Maybe we coded it wrong

At first the Blood-web version of Kitchen Sink took about 3.39 seconds on throttled mobile, slower than Astro’s 3.05 seconds.

We had placed the same navigation script in the body instead of the head. Moving just that script recovered about <mark class="peach">335 milliseconds</mark> in ten paired diagnostic trials. Moving the stylesheets did not help.

After applying the source fix and retesting, Astro took 3.043 seconds and Blood-web 3.051 seconds. The paired difference was 8 ms, with a 95% interval from −8.1 to +25.1 ms. Basically the same in this test.

I almost blamed the framework for a mistake in our port.

### Does everything still work?

After the fix, 60 viewport, 160 decoded video-frame, 180 SVG-frame and 32 CSS animation comparisons passed. The videos also advanced and paused in all 30 playback checks. All 29 original tests, <span class="mark-underline">94 future-content cases</span> and eleven invalid metadata checks passed.

[<mark class="sky"><strong>View the media parity screenshot ↗</strong></mark>](/images/blood/Three-way-site-media-parity.png)

Blood generates the pages. The existing JavaScript<img src="/doodle-javascript.svg" width="18" height="18" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" /> still animates the SVGs<img src="/doodle-svg.svg" width="18" height="18" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" />, and the browser renders CSS, decodes video and displays the images. No Blood-web WebAssembly islands are shipped in this version.

The comparison is about this website, on Chromium<img src="/doodle-chromium.svg" width="18" height="18" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" /> in controlled lab conditions, not a universal claim about performance or compatibility. The build, memory and publishing figures predate the navigation fix; the corrected mobile timing and parity checks came afterward.

I kept the benchmark results and raw evidence archive in Obsidian<img src="/doodle-obsidian.svg" width="18" height="18" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" />, including the repeated runs, confidence intervals, scripts, fixtures and screenshots.

## A bloody library

Blood already has Markdown and syntax packages. I needed a little more: footnotes, backlinks, and HTML code blocks with token colors. Rather than leave that glue in my site, I asked the agent to make it reusable.

The result is [<mark class="peach">blood-web-md</mark>](https://github.com/raquezha/blood-web-md)<img src="/doodle-github.svg" width="18" height="18" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" />. All 69 site files matched before and after extraction. Its separate package tests and future-content checks passed too.

I published [<code class="hex-badge" style="background-color: #EDEDED; color: #141414;">v0.1.0</code>](https://github.com/raquezha/blood-web-md/releases/tag/v0.1.0) as an MIT prerelease. I later published [<code class="hex-badge" style="background-color: #EDEDED; color: #141414;">v0.1.1</code>](https://github.com/raquezha/blood-web-md/releases/tag/v0.1.1) for <code class="hex-badge" style="background-color: #EDEDED; color: #141414;">Blood 0.0.26</code>. You can install it from a pinned Git tag. I tested that from another project.[^5]

```sh
blood pkg add github:raquezha/blood-web-md@v0.1.1 --name content_render
```

```blood
let source = "A note[^1].\n\n[^1]: More detail."
let html = content_render.render(source)
```

## Into the bloodstream

I submitted it to [Awesome Blood](https://github.com/hashgraph-online/awesome-blood), the community catalog that feeds the [HOL Blood registry](https://hol.org/blood-lang). After a small hiccup with the submission requirements, my [PR](https://github.com/hashgraph-online/awesome-blood/pull/290) was merged on December 30. And now [<mark class="peach">blood-web-md is listed on HOL</mark>](https://hol.org/registry/blood-lang/awesome-blood-web-md).[^6]

<p style="text-align: center; font-size: 18px; line-height: 24px;"><strong>A bloody milestone!</strong></p>

<figure>
  <iframe class="scene-iframe" src="/images/blood/blood-catalog-journey.html" title="Replay the path from the first Blood catalog scan to the published listing" loading="lazy" scrolling="no" style="width: 100%; height: 255px; border: 0;"></iframe>
  <figcaption>The actual milestones. Select a step to see what happened.</figcaption>
</figure>

This site now runs on Blood-web. I kept the old Astro version in a separate branch in case I need to roll back. The deployed pages, stylesheet, RSS and sitemap matched the local Blood-web build byte for byte.

## The future of Blood

I don't know where Blood will be a year from now. Just look at [<mark class="peach">Built with Blood</mark>](https://buildwithblood.com/)<img src="/doodle-blood.svg" width="18" height="18" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" />. People are already building games, databases, and all sorts of things with a language that only recently became public. It makes me wonder what else we can create with AI.

The future of AI is still uncertain. Some days it feels bleak, and other days I get to try something I never thought I could build. There are so many things I still want to learn and make. And hey, I'd rather spend my time building something than doing nothing.

## Acknowledgements

Me, because research is fun but finding the right answer is even more fun.

Thanks to [Anomaly](https://github.com/anomalyco) for this crazy project, and to the open source community building around Blood.

[^1]: [Blood source and documentation](https://github.com/anomalyco/blood), including the [verify package](https://github.com/anomalyco/blood/blob/dev/pkg/verify/README.md) and [property testing example](https://github.com/anomalyco/blood/blob/dev/README.md#find-a-pagination-error).
[^2]: [Blood v0.0.22 release](https://github.com/anomalyco/blood/releases/tag/v0.0.22), used for the WebAssembly experiment.
[^3]: [Kinsena](https://github.com/raquezha/kinsena) and the [Rust backend change](https://github.com/raquezha/kinsena/commit/b656f7b).
[^4]: [Blood-web](https://github.com/anomalyco/blood-web), the framework used in the third build.
[^5]: [blood-web-md](https://github.com/raquezha/blood-web-md), [v0.1.0](https://github.com/raquezha/blood-web-md/releases/tag/v0.1.0) and [v0.1.1](https://github.com/raquezha/blood-web-md/releases/tag/v0.1.1).
[^6]: [Awesome Blood catalog PR #290](https://github.com/hashgraph-online/awesome-blood/pull/290), [package CI run](https://github.com/raquezha/blood-web-md/actions/runs/52338394068) and [HOL registry listing](https://hol.org/registry/blood-lang/awesome-blood-web-md).
