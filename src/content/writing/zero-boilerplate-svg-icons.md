---
title: "SVG Icons in Compose Multiplatform"
shortTitle: "SVG icon pack"
type: "article"
area: "Android Team"
project: "mobile-team-toolbox"
status: "published"
created: "2026-10-03"
updated: "2026-12-30"
description: "How I used Gradle to turn Figma SVG exports into typed, reusable icons in Compose Multiplatform."
routeOverride: "/writing/zero-boilerplate-svg-icons"
confidentiality: "public"
tags:
  - "kmp"
  - "compose-multiplatform"
  - "svg"
  - "imagevector"
  - "mobile-team-toolbox"
  - "gradle"
---
<figure id="svg-icon-flow" style="margin: 18px 0 24px;">
<div class="svgpack-strip">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="-8 -6 916 200" width="916" height="200" role="img" aria-labelledby="svgpack-title svgpack-desc" style="width:100%;height:auto;display:block;">
<title id="svgpack-title">From SVG to typed Compose icon</title>
<desc id="svgpack-desc">A search SVG drops into a folder, Gradle sync generates a new Search member in DemoAppIconPack, and Android Studio autocomplete completes DemoAppIconPack.Search in an Icon call.</desc>
<defs>
  <g id="search-mark" fill="none" stroke="#383936" stroke-width="4.8" stroke-linecap="round"><path d="M-3-13C-10-14-15-9-14-2C-13 6-7 9 0 8C7 7 11 1 10-5C9-11 4-14-3-13Z"/><path d="m7 6 12 13"/></g>
  <g id="studio-mark" stroke-linecap="round" stroke-linejoin="round">
    <path d="M11.6 9.7c.3-3.8 3.7-4.3 5.4-2.1 1.1 1.3 1.3 3.1.8 4.5l-6.1-.1z" fill="#58c56b" stroke="#3e9850" stroke-width=".65"/><path d="m14 7.3-.8-1.5m3.5 2.1 1.2-1.1" fill="none" stroke="#3e9850" stroke-width=".8"/><circle cx="16.7" cy="9.4" r=".65" fill="#203842"/><path d="M4 10.1c2.1 3.7 6.4 4.2 10 2.6" fill="none" stroke="#3a89f2" stroke-width="2.5"/><path d="M9.8 3.1v1.4m-.6 2.7L5.1 17m5.1-9.8 4.4 9.6" fill="none" stroke="#387ddb" stroke-width="3.1"/><circle cx="9.8" cy="5.8" r="1.7" fill="#fff" stroke="#273944" stroke-width="1.35"/>
  </g>
</defs>
<style>
#svg-icon-flow [data-motion] { animation-duration:3.12s; animation-iteration-count:infinite; }
#flow-file { animation-name:svgpack-drop-file; animation-timing-function:ease-in-out; }
#flow-sync { transform-origin:493px 96px; animation-name:svgpack-sync; animation-timing-function:ease-in-out; }
#flow-new-icon { transform-origin:624px 111px; animation-name:svgpack-pop; animation-timing-function:ease-in-out; }
#flow-burst { animation-name:svgpack-burst; animation-timing-function:ease-out; }
#flow-partial { animation-name:svgpack-type; animation-timing-function:linear; }
#flow-suggestion { animation-name:svgpack-suggest; animation-timing-function:linear; }
#flow-complete { animation-name:svgpack-complete; animation-timing-function:linear; }
#flow-stage-one {transform-origin:105px 78px;animation-name:svgpack-card-one;}
#flow-stage-two {transform-origin:337px 78px;animation-name:svgpack-card-two;}
#flow-stage-three {transform-origin:569px 78px;animation-name:svgpack-card-three;}
#flow-stage-four {transform-origin:800px 78px;animation-name:svgpack-card-four;}
#svg-icon-flow .svgpack-card { animation-timing-function:ease-in-out; }
@keyframes svgpack-card-one { 0%,25%,100%{transform:none} 4%{transform:scale(.96) rotate(-.55deg)} 11%{transform:scale(1.016) rotate(.55deg)} 17%{transform:scale(.998) rotate(-.18deg)} 21%{transform:none} }
@keyframes svgpack-card-two { 0%,25%,50%,100%{transform:none} 29%{transform:scale(.96) rotate(-.55deg)} 36%{transform:scale(1.016) rotate(.55deg)} 42%{transform:scale(.998) rotate(-.18deg)} 46%{transform:none} }
@keyframes svgpack-card-three { 0%,50%,75%,100%{transform:none} 54%{transform:scale(.96) rotate(-.55deg)} 61%{transform:scale(1.016) rotate(.55deg)} 67%{transform:scale(.998) rotate(-.18deg)} 71%{transform:none} }
@keyframes svgpack-card-four { 0%,75%,100%{transform:none} 79%{transform:scale(.96) rotate(-.55deg)} 86%{transform:scale(1.016) rotate(.55deg)} 92%{transform:scale(.998) rotate(-.18deg)} 96%{transform:none} }
@keyframes svgpack-drop-file { 0%,1%{transform:translateY(-20px)} 21%,99.9%{transform:translateY(17px)} 100%{transform:translateY(-20px)} }
@keyframes svgpack-sync { 0%,25%{transform:rotate(0deg)} 49%,100%{transform:rotate(360deg)} }
@keyframes svgpack-pop { 0%,57%{opacity:0;transform:scale(.5)} 61%{opacity:1;transform:scale(1.10)} 67%,99.9%{opacity:1;transform:scale(1)} 100%{opacity:0;transform:scale(.5)} }
@keyframes svgpack-burst { 0%,58%,72%,100%{opacity:0} 61%,64%{opacity:1} }
@keyframes svgpack-type { 0%,75%{opacity:0;clip-path:inset(0 100% 0 0)} 75.1%{opacity:1;clip-path:inset(0 100% 0 0);animation-timing-function:steps(19,end)} 84%,88%{opacity:1;clip-path:inset(0 0% 0 0)} 88.1%,100%{opacity:0;clip-path:inset(0 0% 0 0)} }
@keyframes svgpack-suggest { 0%,83.9%,88.1%,100%{opacity:0} 84%,88%{opacity:1} }
@keyframes svgpack-complete { 0%,88%,100%{opacity:0} 88.1%,99.9%{opacity:1} }
#svg-icon-flow .svgpack-arrow-pulse {opacity:0;stroke-dasharray:1;stroke-dashoffset:1;animation-timing-function:linear;}
#flow-arrow-one {animation-name:svgpack-arrow-one;}
#flow-arrow-two {animation-name:svgpack-arrow-two;}
#flow-arrow-three {animation-name:svgpack-arrow-three;}
@keyframes svgpack-arrow-one {0%,16%,100%{opacity:0;stroke-dashoffset:1} 16.1%{opacity:1;stroke-dashoffset:1} 24%{opacity:1;stroke-dashoffset:0} 27%{opacity:0;stroke-dashoffset:0}}
@keyframes svgpack-arrow-two {0%,41%,100%{opacity:0;stroke-dashoffset:1} 41.1%{opacity:1;stroke-dashoffset:1} 49%{opacity:1;stroke-dashoffset:0} 52%{opacity:0;stroke-dashoffset:0}}
@keyframes svgpack-arrow-three {0%,66%,100%{opacity:0;stroke-dashoffset:1} 66.1%{opacity:1;stroke-dashoffset:1} 74%{opacity:1;stroke-dashoffset:0} 77%{opacity:0;stroke-dashoffset:0}}
#svg-icon-flow[data-paused="true"] [data-motion] {animation-play-state:paused;}
#svg-icon-flow .svgpack-strip {width:100%;max-width:100%;min-width:0;}
#svg-icon-flow .svgpack-strip > svg {width:100%;height:auto;min-width:0;max-width:100%;display:block;}
#svg-icon-flow .svgpack-loop-return {display:none;}
@media(max-width:600px) {
 #svg-icon-flow[data-grid="true"] .svgpack-lower-right {transform:translate(-232px,212px);}
 #svg-icon-flow[data-grid="true"] .svgpack-lower-left {transform:translate(-695px,212px);}
 #svg-icon-flow[data-grid="true"] .svgpack-middle-arrow {transform:translate(415px,-256px) rotate(90deg);}
 #svg-icon-flow[data-grid="true"] .svgpack-return-arrow {transform:translate(906px,368px) rotate(180deg);}
 #svg-icon-flow[data-grid="true"] .svgpack-labels {font-size:17px;}
 #svg-icon-flow[data-grid="true"] .svgpack-loop-return {display:block;}
 #svg-icon-flow[data-grid="true"] #flow-arrow-return {animation-name:svgpack-arrow-return;}
 @keyframes svgpack-arrow-return {0%,94%,100%{opacity:0;stroke-dashoffset:1} 94.1%{opacity:1;stroke-dashoffset:1} 98%{opacity:1;stroke-dashoffset:0}}
}
/* No visible playback UI; keyboard users retain a focus-visible pause mechanism. */
#svg-icon-flow .svgpack-control:not(:focus-visible) {position:absolute;width:1px;height:1px;padding:0;overflow:hidden;clip-path:inset(50%);white-space:nowrap;border:0;}
#svg-icon-flow .svgpack-control:focus-visible {font:inherit;}
#svg-icon-flow .svgpack-control[hidden] {display:none;}
@media(prefers-reduced-motion:reduce){
 #svg-icon-flow:not([data-play="true"]) [data-motion]{animation:none!important}
 #svg-icon-flow:not([data-play="true"]) #flow-file{transform:translateY(17px)}
 #svg-icon-flow:not([data-play="true"]) #flow-new-icon,
 #svg-icon-flow:not([data-play="true"]) #flow-complete{opacity:1;transform:none}
 #svg-icon-flow:not([data-play="true"]) #flow-burst,
 #svg-icon-flow:not([data-play="true"]) #flow-partial,
 #svg-icon-flow:not([data-play="true"]) #flow-suggestion{opacity:0}
}
</style>
<rect x="-8" y="-6" width="916" height="200" fill="#fdfdfc"/>
<g id="flow-stage-one" class="svgpack-card" data-motion="">
<g fill="#fff" stroke="#84867a" stroke-width="1.8" stroke-linejoin="round"><path d="M7 9q0-6 7-6l183 .4q7 0 7 7l-1 138q0 6-7 6l-183-.6q-7 0-7-7z"/></g>
<!-- Step one: simple folder, same glyph on SVG page. -->
<g transform="translate(105 77) scale(.82) translate(-106 -95)" stroke="#393a35" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">
  <path d="M42 104 44 67Q44 63 50 63L82 62 96 74 161 74Q167 74 167 81L165 157 41 156Z" fill="#f2d59c"/>
  <g id="flow-file" data-motion=""><g transform="translate(98 67) rotate(-7)">
    <path d="M-26-41 8-42 27-24 27 38-26 39Z" fill="#fff"/>
    <path d="m8-42 1 18 18 0" fill="#f6eee1"/>
    <text x="-10" y="-27" text-anchor="middle" fill="#84643b" stroke="none" font-family="system-ui,sans-serif" font-size="11" font-weight="700">SVG</text>
    <g transform="translate(0 -2) scale(.75)"><use href="#search-mark"/></g>
  </g></g>
  <path d="M43 94Q45 90 51 91l114 0q7-1 7 6l-7 54q-1 5-8 5L47 155Q41 155 39 148Z" fill="#f9e6bf"/>
  <path d="M137 46q12 7 13 20m-7-5 8 7 4-10" fill="none" stroke="#9f8e71" stroke-width="1.6"/>
</g>
</g>
<!-- Connector arrows, contained within the horizontal strip. -->
<g fill="none" stroke="#a39d8d" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
  <path d="M210 78q9-1 22 0m-6-5 6 5-6 5"/>
  <g class="svgpack-middle-arrow"><path d="M442 78q9-1 22 0m-6-5 6 5-6 5" transform="translate(-1 0)"/></g>
  <g class="svgpack-return-arrow"><path d="M674 78q9-1 22 0m-6-5 6 5-6 5" transform="translate(-1 0)"/></g>
</g>
<g fill="none" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
 <path id="flow-arrow-one" data-motion="" class="svgpack-arrow-pulse" pathLength="1" d="M210 78q9-1 22 0m-6-5 6 5-6 5" stroke="#488eaa"/>
 <g class="svgpack-middle-arrow"><path id="flow-arrow-two" data-motion="" class="svgpack-arrow-pulse" pathLength="1" d="M442 78q9-1 22 0m-6-5 6 5-6 5" transform="translate(-1 0)" stroke="#60ae87"/></g>
 <g class="svgpack-return-arrow"><path id="flow-arrow-three" data-motion="" class="svgpack-arrow-pulse" pathLength="1" d="M674 78q9-1 22 0m-6-5 6 5-6 5" transform="translate(-1 0)" stroke="#9275b8"/></g>
</g>
<g id="flow-stage-two" class="svgpack-card" data-motion="">
<g fill="#fff" stroke="#84867a" stroke-width="1.8" stroke-linejoin="round"><path d="M239 9q0-6 7-6l183 .4q7 0 7 7l-1 138q0 6-7 6l-183-.6q-7 0-7-7z"/></g>
<!-- Step two: preserve Gradle and its sync ring. -->
<g transform="translate(336 76) scale(.85) translate(-493 -96)" stroke-linejoin="round" stroke-linecap="round">
  <g id="flow-sync" data-motion="">
    <path d="M436 96c-1-35 25-60 57-60 27 0 44 13 54 30" fill="none" stroke="#5e999f" stroke-width="8"/>
    <path d="m547 66-1-18m1 18-18-1" fill="none" stroke="#477b82" stroke-width="3.1"/>
    <path d="M550 100c0 36-25 61-57 61-27 0-45-14-55-31" fill="none" stroke="#bad1d2" stroke-width="8"/>
    <path d="m438 130 2 18m-2-18 18 2" fill="none" stroke="#477b82" stroke-width="3.1"/>
  </g>
  <g transform="translate(493 99) scale(1.2) translate(-325 -108)">
    <path d="M294 113c1-16 11-27 26-27q13 0 21 9c3 3 7 1 7-3 0-3-2-5-5-6l3-5c10 2 13 12 10 19-2 5-7 8-13 8l1 15h-12l-1-8-8 1-1 7h-11l-1-8-7 8h-10z" fill="#15575d" stroke="#124348" stroke-width="1.8"/>
    <path d="m333 97 2 4 4 .4-3 2.8.8 4-3.8-2-3.7 2 .8-4-3-2.6 4-.4z" fill="#fff"/>
  </g>
</g>
</g>
<g class="svgpack-lower-right"><g id="flow-stage-three" class="svgpack-card" data-motion="">
<!-- Step three: the matching standalone collection and same new-icon pop. -->
<g id="flow-pack" stroke-linejoin="round" stroke-linecap="round">
  <path d="M471 9q0-6 7-6l183 .4q7 0 7 7l-1 138q0 6-7 6l-183-.6q-7 0-7-7z" fill="#fff" stroke="#84867a" stroke-width="1.8"/>
  <text x="569" y="25" text-anchor="middle" font-family="ui-monospace,monospace" font-size="14.5" font-weight="600" fill="#53554c">DemoAppIconPack</text>
  <path d="M482 35h175" stroke="#e2e2dc" stroke-width="1.2"/>
  <g fill="none" stroke="#383936" stroke-width="3.2">
    <path d="M496 58l16-14 16 14m-28-2v20h10v-11h6v11h9V56"/>
    <path d="M624 45c-10-10-23 3-14 13l14 13 14-13c9-10-4-23-14-13z"/>
    <path d="M498 125q4-5 4-13c0-7 4-11 10-11s10 4 10 11q0 8 4 13zm10 3q4 6 8 0"/>
  </g>
  <rect x="594" y="88" width="60" height="58" rx="10" fill="none" stroke="#aac6b5" stroke-width="1.6" stroke-dasharray="5 4"/>
  <g id="flow-new-icon" data-motion="">
    <path d="M596 89q25-3 54 .8l3 9-1 42-8 4-45-2-5-6z" fill="#d8efe2"/>
    <g transform="translate(623 111) scale(.88)"><use href="#search-mark"/></g>
    <text x="624" y="139" text-anchor="middle" font-family="system-ui,sans-serif" font-size="13" font-weight="600" fill="#40584a">Search</text>
  </g>
  <g id="flow-burst" data-motion="" fill="none" stroke="#60ae87" stroke-width="2.2">
    <path d="M590 89l-8-8m18-2-2-10m54 14 8-8m-2 31 8-3m-10 32 7 6m-72 2-6 6"/>
  </g>
</g>
</g>
</g><g class="svgpack-lower-left"><g id="flow-stage-four" class="svgpack-card" data-motion="">
<!-- Step four: identical outer frame, same typed autocomplete and final Kotlin call. -->
<g stroke="#84867a" stroke-width="1.8" stroke-linejoin="round">
  <path d="M702 9q0-6 7-6l183 .4q7 0 7 7l-1 138q0 6-7 6l-183-.6q-7 0-7-7z" fill="#fff"/>
  <path d="M703 10q0-6 6-6l183 .4q7 0 7 7v22H703z" fill="#f3f2ec" stroke="none"/>
  <path d="M703 33h195" stroke="#d4d3c9" stroke-width="1.2"/>
  <g transform="translate(708 8) scale(.95)"><use href="#studio-mark" stroke="none"/></g>
  <text x="730" y="23" stroke="none" fill="#40413b" font-family="system-ui,sans-serif" font-size="12.5" font-weight="600">Android Studio</text>
  <text x="890" y="23" text-anchor="end" stroke="none" fill="#6e7066" font-family="ui-monospace,monospace" font-size="11">Main.kt</text>
  <g font-family="ui-monospace,monospace" font-size="12.4" stroke="none">
    <text x="710" y="57" fill="#77569f">Icon(</text>
    <g id="flow-partial" data-motion="">
      <text x="714" y="78" fill="#376b91">DemoAppIconPack.Sea</text>
      <path d="M856 66v15" stroke="#555c51" stroke-width="1.7"/>
    </g>
    <g id="flow-suggestion" data-motion="">
      <path d="M723 85h160q4 0 4 5v18q0 4-4 4H723q-4 0-4-4V90q0-5 4-5z" fill="#e1efe7" stroke="#91b39e" stroke-width="1.2"/>
      <text x="727" y="103" fill="#365e4c" font-weight="700">Search</text>
      <text x="880" y="103" text-anchor="end" fill="#637568" font-size="10">ImageVector</text>
    </g>
    <g id="flow-complete" data-motion="">
      <text x="714" y="78" fill="#376b91">DemoAppIconPack.<tspan fill="#397952" font-weight="650">Search</tspan>,</text>
      <text x="714" y="99" fill="#7e6040">"Search"</text>
      <text x="710" y="120" fill="#77569f">)</text>
    </g>
  </g>
</g>
</g>
</g><g class="svgpack-loop-return" aria-hidden="true" fill="none" stroke-linecap="round" stroke-linejoin="round">
 <path d="M105 205v-18m-5 5 5-5 5 5" stroke="#a39d8d" stroke-width="1.9"/>
 <path id="flow-arrow-return" data-motion="" class="svgpack-arrow-pulse" pathLength="1" d="M105 205v-18m-5 5 5-5 5 5" stroke="#9275b8" stroke-width="3.1"/>
</g>
<g class="svgpack-labels" fill="#41413b" font-family="system-ui,sans-serif" font-size="17" font-weight="550" text-anchor="middle">
  <text x="105" y="177">1. Drop SVG</text>
  <text x="337" y="177">2. Gradle sync</text>
  <text class="svgpack-lower-right" x="569" y="177">3. Your icon pack</text>
  <text class="svgpack-lower-left" x="800" y="177">4. Use in Kotlin</text>
</g>
</svg>
</div>
  <figcaption><code>Icon(DemoAppIconPack.Search, "Search")</code> <button type="button" hidden class="svgpack-control" aria-label="Pause animation">Pause</button></figcaption>
</figure>
<script>
(function() {
  const flow = document.getElementById("svg-icon-flow");
  if (!flow) return;
  const layout = window.matchMedia("(max-width: 600px)");
  const canvas = flow.querySelector(".svgpack-strip > svg");
  function fitGrid() {
    const mobile = layout.matches;
    flow.setAttribute("data-grid", mobile ? "true" : "false");
    canvas.setAttribute("viewBox", mobile ? "-8 -6 452 412" : "-8 -6 916 200");
    canvas.setAttribute("width", mobile ? "452" : "916");
    canvas.setAttribute("height", mobile ? "412" : "200");
  }
  layout.addEventListener("change", fitGrid);
  fitGrid();
  const button = flow.querySelector(".svgpack-control");
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let playing = !reduced;
  button.hidden = false;
  function sync() {
    flow.setAttribute("data-paused", playing ? "false" : "true");
    if (reduced) flow.setAttribute("data-play", playing ? "true" : "false");
    button.textContent = playing ? "Pause" : "Play";
    button.setAttribute("aria-label", playing ? "Pause animation" : "Play animation");
  }
  button.addEventListener("click", function() { playing = !playing; sync(); });
  sync();
})();
</script>

Zero boilerplate. That was the idea when I started working on SVG icons for our Compose Multiplatform apps. Whenever a designer exports an icon from Figma, we already have the file. Why should I have to convert it and write more code just to use it?

As an Android developer, I'm used to importing an <span style="white-space: nowrap;">SVG<img src="/doodle-svg.svg" width="18" height="18" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" /></span> into <span style="white-space: nowrap;">Android Studio<img src="/doodle-android-studio.svg" width="18" height="18" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" /></span> and getting an XML vector drawable out of it. Now that we share more of our UI between <span style="white-space: nowrap;">Android<img src="/doodle-android.svg" width="18" height="18" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" /></span> and <span style="white-space: nowrap;">iOS<img src="/doodle-ios.svg" width="18" height="18" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" /></span>, I wanted to use the same icon directly from `commonMain`.

So I tried to make <span style="white-space: nowrap;">Gradle<img src="/doodle-gradle.svg" width="18" height="18" alt="" aria-hidden="true" class="inline-doodle" style="margin-inline: 0;" /></span> do the conversion for us. I wanted the original export to remain the only thing we maintain when adding an icon.

## Figma exports

The original Figma export is the file we maintain. Gradle generates the Kotlin code from it, so there is no second version to write by hand.

An `ImageVector` describes the shape with paths and coordinates. Compose can draw it at different sizes without upscaling a bitmap. It's the same reason SVG works well for many UI icons on the web.[^1]

I still use raster images for photographs and complex illustrations. And Compose's `ImageVector` supports a subset of SVG commands,[^2] so I can't assume every export will convert correctly.

## Toolbox Icon Pack

<figure id="icon-pack-cutaway" style="margin: 22px auto 30px; max-width: 460px;">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 228" width="420" height="228" role="img" aria-labelledby="pack-cutaway-title pack-cutaway-desc" style="width:100%;height:auto;display:block;">
<title id="pack-cutaway-title">An inside look at toolboxIconPack</title>
<desc id="pack-cutaway-desc">Our Gradle convention validates SVG files, creates the marker object and runs the reused SVG to Compose converter on Gradle sync, generating typed ImageVectors in commonMain.</desc>
<g font-family="system-ui,sans-serif" fill="#3d403c" text-anchor="middle" stroke-linecap="round" stroke-linejoin="round">
  <path d="M15 12Q9 12 10 20L11 172Q12 181 21 181L399 180Q410 180 410 171L409 22Q409 11 398 11Z" fill="#fffdfa" stroke="#9b9381" stroke-width="1.8"/>
  <image href="/doodle-gradle.svg" x="113" y="17" width="21" height="21" aria-hidden="true"/><text x="224" y="33" font-size="19" font-weight="650" fill="#3d403c">Toolbox Icon Pack</text>
  <text x="210" y="52" font-size="12.5" fill="#827867">our Gradle convention plugin</text>
  <path d="M117 36Q209 39 304 36" fill="none" stroke="#e0a56c" stroke-width="2" opacity=".75"/>
  <g font-size="14" font-weight="550">
    <text x="78" y="86">Validate</text><text x="78" y="103" font-size="12" font-weight="400">SVG files</text>
    <text x="210" y="86">Create</text><text x="210" y="103" font-size="12" font-weight="400">icon pack</text>
    <text x="342" y="86">Run on</text><text x="342" y="103" font-size="12" font-weight="400">Gradle sync</text>
  </g>
  <g fill="none" stroke="#a8a092" stroke-width="1.5">
    <path d="M78 111v8q0 4 5 5l20 3m-5-5 5 5-7 3"/>
    <path d="M210 110v17m-4-5 4 5 4-5"/>
    <path d="M342 111v8q0 4-5 5l-20 3m5-5-5 5 7 3"/>
  </g>
  <path d="M114 129q0-4 7-4l178 1q7 0 7 6l-1 38-192 0z" fill="#e2f0e5" stroke="#80ae91" stroke-width="1.6"/>
  <image href="/doodle-svg.svg" x="124" y="132" width="17" height="17" aria-hidden="true"/><text x="220" y="145" font-size="17" font-weight="650" fill="#365d45">SVG to Compose</text>
  <text x="210" y="162" font-size="12" fill="#526c57">open-source converter</text>
  <path d="M210 183v14m-5-5 5 5 5-5" fill="none" stroke="#849483" stroke-width="1.7"/>
  <image href="/doodle-kotlin.svg" x="319" y="201" width="17" height="17" aria-hidden="true"/><image href="/doodle-compose.svg" x="340" y="201" width="17" height="17" aria-hidden="true"/><text x="201" y="215" font-family="ui-monospace,monospace" font-size="14" font-weight="550" fill="#43594b">ImageVector → commonMain</text>
</g>
</svg>
<figcaption>Our convention handles the setup. The converter handles the SVG.</figcaption>
</figure>

I didn't write a parser. In our mobile team's internal tooling, we built a <mark class="peach">small Gradle convention plugin</mark> around Rafael Tonholo's open source SVG to Compose plugin.[^3] His plugin handles the conversion. Ours sets up the icon pack and runs the converter when we sync Gradle. We call it `toolboxIconPack`.

## Drop it in

Let's try it with a search icon.[^4]

<figure id="svg-studio-window" aria-label="Illustrative Android Studio source and preview" style="margin:20px 0 24px">
<div class="svgstudio-title"><span class="svgstudio-lights" aria-hidden="true"><i style="background:#ef796f"></i><i style="background:#edc06c"></i><i style="background:#79c678"></i></span><span class="svgstudio-brand"><img src="/doodle-android-studio.svg" width="14" height="14" alt="" aria-hidden="true" />Android Studio</span></div>
<div class="svgstudio-toolbar"><span class="svgstudio-tabs svgstudio-active-tab"><img src="/doodle-svg.svg" width="14" height="14" alt="" aria-hidden="true" />Search.svg</span><span class="svgstudio-actions"><span class="svgstudio-glyph" role="img" aria-label="Run" title="Run"><svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M5 3.2 12.5 8 5 12.8Z" stroke="#70b873" stroke-width="1.35" stroke-linejoin="round"/></svg></span><span class="svgstudio-glyph" role="img" aria-label="Sync project with Gradle files" title="Sync project with Gradle files"><svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M2 9.8c.1-3.5 2.5-5.7 5.4-5.7 1.8 0 3 .6 4 2.1.6.7 1.1.2 1.1-.5 0-.5-.3-.9-.8-1.2l.7-.8c1.6.4 2.2 1.9 1.7 3.3-.4 1.2-1.4 1.7-2.4 1.9v3H9.6l-.2-1.6-1.4.2v1.4H5.8l-.2-1.5-1.5 1.5H2Z" stroke="currentColor" stroke-width="1" stroke-linejoin="round"/><path d="M9 2.8a4 4 0 0 1 4.8-.3m.2-1.6v2.2l-2.2-.1" stroke="#77a9e6" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"/></svg></span></span><span class="svgstudio-viewmodes" aria-label="Editor in split mode"><span class="svgstudio-glyph" role="img" aria-label="Code" title="Code"><svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M3 4h10M3 7h10M3 10h10M3 13h10" stroke="currentColor" stroke-width="1"/></svg></span><span class="svgstudio-glyph svgstudio-selected" role="img" aria-label="Split (selected)" title="Split"><svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M2.5 3.5h5M2.5 6.5h5M2.5 9.5h5M2.5 12.5h5M9.5 3.5h4v9h-4z" stroke="currentColor" stroke-width="1" stroke-linejoin="round"/></svg></span><span class="svgstudio-glyph" role="img" aria-label="Design" title="Design"><svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><rect x="2.5" y="3" width="11" height="10" rx="1" stroke="currentColor" stroke-width="1"/><path d="m3 11 3-3 2 2 2.5-3 2.6 4" stroke="currentColor" stroke-width="1" stroke-linejoin="round"/><circle cx="6" cy="5.7" r=".8" fill="currentColor"/></svg></span></span></div>
<div class="svgstudio-split"><div class="svgstudio-code" role="group" aria-label="SVG source"><pre class="astro-code github-light" style="background-color:#fff;color:#24292e; overflow-x: auto;" tabindex="0" data-language="xml"><code><span class="line"><span style="color:#24292E">&lt;</span><span style="color:#22863A">svg</span><span style="color:#24292E"> </span><span style="color:#6F42C1">xmlns</span><span style="color:#24292E">=</span><span style="color:#032F62">&quot;http://www.w3.org/2000/svg&quot;</span><span style="color:#24292E"> </span><span style="color:#6F42C1">width</span><span style="color:#24292E">=</span><span style="color:#032F62">&quot;24&quot;</span><span style="color:#24292E"> </span><span style="color:#6F42C1">height</span><span style="color:#24292E">=</span><span style="color:#032F62">&quot;24&quot;</span><span style="color:#24292E"> </span><span style="color:#6F42C1">viewBox</span><span style="color:#24292E">=</span><span style="color:#032F62">&quot;0 0 24 24&quot;</span><span style="color:#24292E"> </span><span style="color:#6F42C1">fill</span><span style="color:#24292E">=</span><span style="color:#032F62">&quot;none&quot;</span><span style="color:#24292E">&gt;</span></span>
<span class="line"><span style="color:#24292E">  </span><span style="color:#24292E">&lt;</span><span style="color:#22863A">path</span></span>
<span class="line"><span style="color:#24292E"> </span><span style="color:#24292E"> </span><span style="color:#24292E"> </span><span style="color:#24292E"> </span><span style="color:#6F42C1">fill</span><span style="color:#24292E">=</span><span style="color:#032F62">&quot;#000000&quot;</span></span>
<span class="line"><span style="color:#24292E"> </span><span style="color:#24292E"> </span><span style="color:#24292E"> </span><span style="color:#24292E"> </span><span style="color:#6F42C1">d</span><span style="color:#24292E">=</span><span style="color:#032F62">&quot;M15.5 14h-.79l-.28-.27A6.471 6.471 0 0 0 16 9.5 6.5 6.5 0 1 0 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z&quot;</span></span>
<span class="line"><span style="color:#24292E"> </span><span style="color:#24292E"> </span><span style="color:#24292E">/</span><span style="color:#24292E">&gt;</span></span>
<span class="line"><span style="color:#24292E">&lt;/</span><span style="color:#22863A">svg</span><span style="color:#24292E">&gt;</span></span></code></pre></div><div class="svgstudio-preview"><div class="svgstudio-preview-label"><span>Preview</span><span>24 × 24</span></div><div class="svgstudio-canvas"><div class="svgstudio-board" role="img" aria-label="Rendered black search icon"><svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none">
  <path
    fill="#000000"
    d="M15.5 14h-.79l-.28-.27A6.471 6.471 0 0 0 16 9.5 6.5 6.5 0 1 0 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"
  />
</svg></div></div></div></div>
</figure>

We only need to register a pack once in the app module's `build.gradle.kts`:

```kotlin
plugins {
    id("com.example.icon-pack")
}

toolboxIconPack {
    register("DemoAppIconPack")
}
```

The plugin ID and generated package in these examples are illustrative. We pinned SVG to Compose version 2.1.3 for this experiment, which requires JDK 21. The convention also expects a Kotlin Multiplatform module with an Android namespace.

Then we put the file in the folder with the same name as the pack:

```text
src/commonMain/resources/icons/DemoAppIconPack/
   └── Search.svg
```

After a Gradle sync, we can use the icon from Compose:

```kotlin
import androidx.compose.foundation.Image
import com.example.app.icons.demoappiconpack.DemoAppIconPack
import com.example.app.icons.demoappiconpack.Search

Image(
    imageVector = DemoAppIconPack.Search,
    contentDescription = "Search",
)
```

<mark>That's the part I wanted to be simple.</mark> From now on, I just add another file and sync. There is no Kotlin code to write for each new icon.

## What Gradle generates

So where did `DemoAppIconPack.Search` come from? The convention first creates a marker object if the app doesn't already have one.

```kotlin
package com.example.app.icons.demoappiconpack

public object DemoAppIconPack
```

The converter generates an extension property for each icon. Here's the resulting Kotlin for Search, with most path commands left out.

```kotlin
val DemoAppIconPack.Search: ImageVector
    get() {
        val current = _search
        if (current != null) return current

        return ImageVector.Builder(
            name = ".Search",
            defaultWidth = 24.0.dp,
            defaultHeight = 24.0.dp,
            viewportWidth = 24.0f,
            viewportHeight = 24.0f,
        ).apply {
            path(fill = SolidColor(Color(0xFF000000))) {
                moveTo(x = 15.5f, y = 14.0f)
                horizontalLineToRelative(dx = -0.79f)
                lineToRelative(dx = -0.28f, dy = -0.27f)
                // Remaining path commands omitted.
            }
        }.build().also { _search = it }
    }

private var _search: ImageVector? = null
```

The generated code lives under `build/generated/` and is included in `commonMain`. The empty object is just the namespace for the properties, while the getter caches the constructed vector for reuse.

I wanted autocomplete without having to build the whole app, so we hooked into these tasks:

```kotlin
tasks.matching {
    it.name == "prepareKotlinIdeaImport" || it.name == "preBuild"
}.configureEach {
    dependsOn("parseSvgToComposeIcon")
}
```

The convention also catches invalid pack names, empty folders, and SVG filenames that would generate duplicate Kotlin property names.

For a monochrome icon, I can use a color from the app theme:

```kotlin
Icon(
    imageVector = DemoAppIconPack.Search,
    contentDescription = "Search",
    tint = MaterialTheme.colorScheme.primary,
)
```

For multicolor artwork, I'd use `tint = Color.Unspecified` to preserve the original colors.

Generating individual properties instead of a registry containing every icon may also help R8 remove unreachable code on Android.[^5] That depends on the release build and its keep rules. I haven't measured the package size, so I can't say how much gets removed or whether the result is smaller on every platform.

## Code generation vs shared resources

Compose Multiplatform already supports shared image resources,[^6] including Android XML vector drawables. SVG resources are supported on platforms other than Android.

For an app that already uses shared image resources, I'd probably stick with those. The difference for us is having named Kotlin properties with autocomplete. The sample app has Android, iOS and WebAssembly targets configured, but I haven't run a fresh compatibility test across all three for this article.

Now the designer can keep exporting icons, and I can drop them into a folder, sync Gradle, and get back to building the app. A pretty boring workflow, which is exactly what I wanted.

[^1]: [Icons](https://web.dev/learn/design/icons) from web.dev explains when and why to use vector formats for UI icons.
[^2]: [Image formats in Jetpack Compose](https://developer.android.com/develop/ui/compose/graphics/images/compare) describes the supported vector features.
[^3]: Rafael Tonholo's [SVG to Compose](https://github.com/rafaeltonholo/svg-to-compose) converter and Gradle plugin.
[^4]: The editor illustration uses [Android Studio's New UI](https://developer.android.com/studio/intro/new-ui) and [Layout Editor](https://developer.android.com/studio/views/layout-editor) as visual references. The search path is adapted to a black fill from [Google Material Icons Search](https://github.com/marella/material-design-icons/blob/main/svg/filled/search.svg) ([Apache 2.0 license](/licenses/material-icons-APACHE-2.0.txt)).
[^5]: [Enable app optimization with R8](https://developer.android.com/topic/performance/app-optimization/enable-app-optimization) from Android Developers.
[^6]: [Compose Multiplatform resources](https://kotlinlang.org/docs/multiplatform/compose-multiplatform-resources-setup.html) in the Kotlin documentation.
