/**
 * PlanetScale-style article iframe scenes.
 * Hash picks a scene; RAF drives SVG while the iframe is on-screen.
 */
const PAPER = "#fafafa";
const INK = "#111111";
const MUTED = "rgba(18, 18, 18, 0.45)";
const WELL = "#ebebeb";
const GO = "#27b648";
const SLOW = "#fd8770";
/** Play only when intersecting, tab visible, and motion is allowed. */
function observePlayback(target, onChange) {
    const frame = window.frameElement;
    // Prefer the parent's Observer so the iframe element itself can be the target.
    const parentWindow = frame ? window.parent : null;
    const Observer = parentWindow?.IntersectionObserver ?? IntersectionObserver;
    const reducedMq = matchMedia("(prefers-reduced-motion: reduce)");
    let intersecting = false;
    const sync = () => {
        onChange(intersecting && !document.hidden && !reducedMq.matches, reducedMq.matches);
    };
    const observer = new Observer((entries) => {
        const entry = entries[0];
        if (!entry)
            return;
        intersecting = entry.isIntersecting;
        sync();
    });
    observer.observe(frame ?? target);
    document.addEventListener("visibilitychange", sync);
    reducedMq.addEventListener("change", sync);
    sync();
    return () => {
        observer.disconnect();
        document.removeEventListener("visibilitychange", sync);
        reducedMq.removeEventListener("change", sync);
    };
}
/** Looping timeline in seconds. Reduced motion jumps to a static frame. */
function loopTimeline(target, durationSec, staticAt, draw) {
    let start;
    let raf = 0;
    let t = 0;
    const tick = (now) => {
        t = (t + (now - (start ?? now)) / 1000) % durationSec;
        start = now;
        draw(t);
        raf = requestAnimationFrame(tick);
    };
    draw(0);
    const stopObserve = observePlayback(target, (playing, reduced) => {
        cancelAnimationFrame(raf);
        start = undefined;
        if (reduced) {
            draw(staticAt);
            return;
        }
        if (playing)
            raf = requestAnimationFrame(tick);
    });
    return () => {
        stopObserve();
        cancelAnimationFrame(raf);
    };
}
/** Tell the parent article to size this iframe to content height. */
function reportHeight() {
    if (window.self === window.top)
        return;
    const root = document.documentElement;
    const push = () => {
        const { height, width } = root.getBoundingClientRect();
        window.parent.postMessage({ type: "iframe-resized", height: Math.ceil(height), width: Math.ceil(width) }, "*");
    };
    new ResizeObserver(push).observe(root);
    window.addEventListener("message", (event) => {
        if (event.source === window.parent && event.data?.type === "iframe-child-init")
            push();
    });
    push();
}
const sharedSceneStyles = `
  :root {
    color-scheme: light;
    --paper: ${PAPER};
    --ink: ${INK};
    --muted: ${MUTED};
    --well: ${WELL};
    --go: ${GO};
    --slow: ${SLOW};
  }
  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    background: var(--paper);
    color: var(--ink);
    font-family: Inter, ui-sans-serif, system-ui, sans-serif;
  }
  #app { display: block; width: 100%; }
  #app > svg {
    display: block;
    width: 100%;
    height: auto;
  }
  text {
    fill: var(--ink);
    font-family: Inter, ui-sans-serif, system-ui, sans-serif;
  }
  .label { font-size: 13px; font-weight: 600; }
  .caption { font-size: 12px; font-weight: 460; fill: var(--muted); }
  .timer { font-size: 22px; font-weight: 500; }
`;
function clamp01(n) {
    return Math.max(0, Math.min(1, n));
}
function smoothstep(n) {
    const x = clamp01(n);
    return x * x * (3 - 2 * x);
}
/** Side-by-side bar race: interpreted pays every run; compiled pays once. */
function mountCpuRace(root) {
    const cycle = 4.2;
    const staticAt = 2.4;
    root.innerHTML = `
    <svg viewBox="0 0 720 220" role="img" aria-label="Interpreted code pays translation cost every run; compiled code pays once, then runs native.">
      <rect x="0" y="0" width="720" height="220" fill="var(--paper)" />
      <text class="label" x="24" y="28">Interpreted</text>
      <text class="label" x="384" y="28">Compiled</text>
      <text class="caption" x="24" y="48">translate → execute → repeat</text>
      <text class="caption" x="384" y="48">build once → run native</text>

      <rect class="track" x="24" y="78" width="300" height="18" rx="4" fill="var(--well)" />
      <rect class="track" x="384" y="78" width="300" height="18" rx="4" fill="var(--well)" />
      <rect id="bar-slow" x="24" y="78" width="0" height="18" rx="4" fill="var(--slow)" />
      <rect id="bar-fast" x="384" y="78" width="0" height="18" rx="4" fill="var(--go)" />

      <g id="packets"></g>

      <text id="timer-slow" class="timer" x="24" y="140">0.00s</text>
      <text id="timer-fast" class="timer" x="384" y="140">0.00s</text>
      <text class="caption" x="24" y="168">runtime tax every call</text>
      <text class="caption" x="384" y="168">upfront cost, then cheap</text>
      <text class="caption" x="24" y="198">Kitchen Sink sample · SVG + requestAnimationFrame</text>
    </svg>
  `;
    const svg = root.querySelector("svg");
    const barSlow = root.querySelector("#bar-slow");
    const barFast = root.querySelector("#bar-fast");
    const timerSlow = root.querySelector("#timer-slow");
    const timerFast = root.querySelector("#timer-fast");
    const packets = root.querySelector("#packets");
    const draw = (t) => {
        // Slow side: three short translate+run pulses each cycle.
        const pulse = (t % 1.4) / 1.4;
        const slowProgress = smoothstep(pulse < 0.55 ? pulse / 0.55 : (1 - pulse) / 0.45);
        barSlow.setAttribute("width", String(36 + slowProgress * 264));
        timerSlow.textContent = `${(t % 1.4).toFixed(2)}s / call`;
        // Fast side: one build ramp, then full bar.
        const build = clamp01(t / 1.1);
        const run = t < 1.1 ? 0 : clamp01((t - 1.1) / 0.35);
        const fastProgress = build < 1 ? build * 0.55 : 0.55 + run * 0.45;
        barFast.setAttribute("width", String(36 + fastProgress * 264));
        timerFast.textContent = t < 1.1 ? `build ${t.toFixed(2)}s` : "native · ready";
        // Tiny moving "bytecode" ticks on the slow track.
        const dots = [];
        for (let i = 0; i < 5; i++) {
            const phase = (pulse + i / 5) % 1;
            const x = 28 + phase * 292;
            const opacity = phase < 0.1 || phase > 0.9 ? 0.15 : 0.7;
            dots.push(`<circle cx="${x.toFixed(1)}" cy="87" r="2.5" fill="var(--ink)" opacity="${opacity}" />`);
        }
        packets.innerHTML = dots.join("");
    };
    return loopTimeline(svg, cycle, staticAt, draw);
}
/** Stack grow / free pulse — ownership drop vs accumulating garbage. */
function mountMemoryPulse(root) {
    const cycle = 5;
    const staticAt = 3.2;
    root.innerHTML = `
    <svg viewBox="0 0 720 200" role="img" aria-label="Owned memory frees as values drop; garbage accumulates until a sweep clears it.">
      <rect width="720" height="200" fill="var(--paper)" />
      <text class="label" x="24" y="28">Ownership drop</text>
      <text class="label" x="384" y="28">Garbage collect</text>
      <text class="caption" x="24" y="48">free at scope end</text>
      <text class="caption" x="384" y="48">accumulate → pause → sweep</text>

      <g id="owned"></g>
      <g id="garbage"></g>
      <rect id="sweep" x="384" y="70" width="8" height="72" fill="var(--go)" opacity="0" />

      <text id="owned-caption" class="caption" x="24" y="172">live cells only</text>
      <text id="gc-caption" class="caption" x="384" y="172">hatched cells wait for GC</text>
    </svg>
  `;
    const svg = root.querySelector("svg");
    const owned = root.querySelector("#owned");
    const garbage = root.querySelector("#garbage");
    const sweep = root.querySelector("#sweep");
    const ownedCaption = root.querySelector("#owned-caption");
    const gcCaption = root.querySelector("#gc-caption");
    const cell = (x, y, fill, opacity = 1, hatch = false) => `<g opacity="${opacity}">
      <rect x="${x}" y="${y}" width="28" height="28" rx="3" fill="${fill}" stroke="var(--ink)" stroke-width="1" />
      ${hatch ? `<path d="M${x + 4} ${y + 24} L${x + 24} ${y + 4}" stroke="var(--ink)" stroke-opacity="0.25" />` : ""}
    </g>`;
    const draw = (t) => {
        const ownPhase = (t % 2.2) / 2.2;
        const live = ownPhase < 0.45 ? 2 : ownPhase < 0.7 ? 1 : 0;
        const ownedCells = [];
        for (let i = 0; i < 2; i++) {
            const on = i < live;
            ownedCells.push(cell(24 + i * 36, 86, "var(--go)", on ? 1 : 0.12));
        }
        owned.innerHTML = ownedCells.join("");
        ownedCaption.textContent = live === 2 ? "alloc → borrow" : live === 1 ? "one owner left" : "dropped · freed";
        const gcPhase = clamp01((t % cycle) / 3.2);
        const pending = Math.min(6, Math.floor(gcPhase * 7));
        const sweeping = t % cycle > 3.2 && t % cycle < 4.1;
        const sweepProgress = sweeping ? clamp01(((t % cycle) - 3.2) / 0.9) : 0;
        const cleared = sweeping ? Math.floor(sweepProgress * 7) : 0;
        const garbageCells = [];
        for (let i = 0; i < 6; i++) {
            const visible = i < pending && i >= cleared;
            garbageCells.push(cell(384 + (i % 3) * 36, 70 + Math.floor(i / 3) * 36, "var(--well)", visible ? 1 : 0.08, true));
        }
        garbage.innerHTML = garbageCells.join("");
        sweep.setAttribute("opacity", sweeping ? "0.9" : "0");
        sweep.setAttribute("transform", `translate(${sweepProgress * 108} 0)`);
        gcCaption.textContent = sweeping ? "mark-and-sweep" : pending ? `${pending} unreachable cells` : "heap quiet";
    };
    return loopTimeline(svg, cycle, staticAt, draw);
}
/** Cold build race: Go finishes fast; Rust pays LLVM + borrow checks. */
function mountColdBuild(root) {
    const cycle = 6.5;
    const staticAt = 4.8;
    const goDoneAt = 1.8;
    const rustDoneAt = 5.4;
    root.innerHTML = `
    <svg viewBox="0 0 720 240" role="img" aria-label="Go cold builds finish quickly; Rust spends longer on borrow checks and LLVM optimization.">
      <rect width="720" height="240" fill="var(--paper)" />
      <text class="label" x="24" y="28">Go · cmd/compile</text>
      <text class="label" x="384" y="28">Rust · rustc + LLVM</text>
      <text class="caption" x="24" y="48">fast parse, light opts</text>
      <text class="caption" x="384" y="48">borrow check → heavy opts</text>

      <rect x="24" y="78" width="300" height="14" rx="4" fill="var(--well)" />
      <rect x="384" y="78" width="300" height="14" rx="4" fill="var(--well)" />
      <rect id="go-bar" x="24" y="78" width="0" height="14" rx="4" fill="var(--go)" />
      <rect id="rust-bar" x="384" y="78" width="0" height="14" rx="4" fill="var(--slow)" />

      <g id="go-stages"></g>
      <g id="rust-stages"></g>

      <text id="go-timer" class="timer" x="24" y="168">0.00s</text>
      <text id="rust-timer" class="timer" x="384" y="168">0.00s</text>
      <text id="go-caption" class="caption" x="24" y="196">parsing…</text>
      <text id="rust-caption" class="caption" x="384" y="196">type + borrow check…</text>
      <text class="caption" x="24" y="222">Cold build race · same machine, different compilers</text>
    </svg>
  `;
    const svg = root.querySelector("svg");
    const goBar = root.querySelector("#go-bar");
    const rustBar = root.querySelector("#rust-bar");
    const goTimer = root.querySelector("#go-timer");
    const rustTimer = root.querySelector("#rust-timer");
    const goCaption = root.querySelector("#go-caption");
    const rustCaption = root.querySelector("#rust-caption");
    const goStages = root.querySelector("#go-stages");
    const rustStages = root.querySelector("#rust-stages");
    const stageChip = (x, y, label, active, done) => {
        const fill = done ? "var(--go)" : active ? "var(--ink)" : "var(--well)";
        const textFill = done || active ? "#fafafa" : "var(--muted)";
        const w = Math.max(56, 16 + label.length * 7.6);
        return `<g>
      <rect x="${x}" y="${y}" width="${w}" height="22" rx="4" fill="${fill}" />
      <text x="${x + 8}" y="${y + 15}" font-size="11" font-weight="560" fill="${textFill}">${label}</text>
    </g>`;
    };
    const draw = (t) => {
        const goProgress = clamp01(t / goDoneAt);
        const rustProgress = clamp01(t / rustDoneAt);
        goBar.setAttribute("width", String(goProgress * 300));
        rustBar.setAttribute("width", String(rustProgress * 300));
        const goTime = Math.min(t, goDoneAt);
        const rustTime = Math.min(t, rustDoneAt);
        goTimer.textContent = t >= goDoneAt ? "1m 04s · done" : `${(goTime * (64 / goDoneAt)).toFixed(0)}s`;
        rustTimer.textContent = t >= rustDoneAt ? "3m 01s · done" : `${(rustTime * (181 / rustDoneAt)).toFixed(0)}s`;
        const goPhase = t < 0.55 ? "parse" : t < 1.2 ? "inline" : t < goDoneAt ? "emit" : "done";
        const rustPhase = t < 1.4 ? "check" : t < 2.6 ? "mir" : t < 4.2 ? "llvm" : t < rustDoneAt ? "link" : "done";
        goCaption.textContent =
            goPhase === "parse"
                ? "parsing…"
                : goPhase === "inline"
                    ? "inline + deadcode"
                    : goPhase === "emit"
                        ? "emitting binary"
                        : "runtime bundled · ready";
        rustCaption.textContent =
            rustPhase === "check"
                ? "type + borrow check…"
                : rustPhase === "mir"
                    ? "MIR → LLVM IR"
                    : rustPhase === "llvm"
                        ? "LLVM optimization passes"
                        : rustPhase === "link"
                            ? "linking bare binary"
                            : "no runtime · ready";
        goStages.innerHTML = [
            stageChip(24, 108, "parse", goPhase === "parse", goProgress > 0.3),
            stageChip(96, 108, "opts", goPhase === "inline", goProgress > 0.65),
            stageChip(160, 108, "emit", goPhase === "emit" || goPhase === "done", goProgress >= 1),
        ].join("");
        rustStages.innerHTML = [
            stageChip(384, 108, "borrow", rustPhase === "check", rustProgress > 0.25),
            stageChip(458, 108, "MIR", rustPhase === "mir", rustProgress > 0.45),
            stageChip(522, 108, "LLVM", rustPhase === "llvm", rustProgress > 0.75),
            stageChip(590, 108, "link", rustPhase === "link" || rustPhase === "done", rustProgress >= 1),
        ].join("");
    };
    return loopTimeline(svg, cycle, staticAt, draw);
}
/** Concurrency scale: heavy OS threads vs lightweight tasks on a small pool. */
function mountConcurrency(root) {
    const cycle = 5.5;
    const staticAt = 3.4;
    root.innerHTML = `
    <svg viewBox="0 0 720 250" role="img" aria-label="OS threads reserve megabytes each; lightweight tasks share a small pool of OS threads.">
      <rect width="720" height="250" fill="var(--paper)" />
      <text class="label" x="24" y="28">OS threads</text>
      <text class="label" x="384" y="28">Lightweight tasks</text>
      <text class="caption" x="24" y="48">~2 MB stack each</text>
      <text class="caption" x="384" y="48">goroutines / Tokio · tiny stacks</text>

      <g id="os-threads"></g>
      <g id="light-tasks"></g>
      <g id="pool"></g>

      <text id="os-caption" class="caption" x="24" y="204">spawning…</text>
      <text id="light-caption" class="caption" x="384" y="204">scheduling onto pool…</text>
      <text class="caption" x="24" y="230">Concurrency scale · same 10k work units, different cost</text>
    </svg>
  `;
    const svg = root.querySelector("svg");
    const osThreads = root.querySelector("#os-threads");
    const lightTasks = root.querySelector("#light-tasks");
    const pool = root.querySelector("#pool");
    const osCaption = root.querySelector("#os-caption");
    const lightCaption = root.querySelector("#light-caption");
    const draw = (t) => {
        const spawn = clamp01(t / 2.2);
        const osCount = Math.min(12, Math.floor(spawn * 13));
        const lightCount = Math.min(48, Math.floor(spawn * 52));
        const thrashing = t > 2.4 && t < 4.2;
        const scheduled = t > 1.2;
        const osParts = [];
        for (let i = 0; i < osCount; i++) {
            const col = i % 4;
            const row = Math.floor(i / 4);
            const x = 24 + col * 52;
            const y = 70 + row * 36;
            const shake = thrashing ? Math.sin(t * 18 + i) * 2.2 : 0;
            const h = 28;
            osParts.push(`
        <g transform="translate(${shake.toFixed(1)} 0)">
          <rect x="${x}" y="${y}" width="44" height="${h}" rx="3" fill="var(--slow)" stroke="var(--ink)" stroke-width="1" opacity="${thrashing ? 0.85 : 1}" />
          <text x="${x + 6}" y="${y + 18}" font-size="10" fill="#111">2MB</text>
        </g>
      `);
        }
        osThreads.innerHTML = osParts.join("");
        const poolY = 70;
        pool.innerHTML = [0, 1, 2, 3]
            .map((i) => {
            const active = scheduled && (Math.floor(t * 3 + i) % 4 === 0 || Math.floor(t * 2.2 + i) % 3 === 0);
            return `<rect x="${384 + i * 54}" y="${poolY}" width="46" height="22" rx="3" fill="${active ? "var(--go)" : "var(--well)"}" stroke="var(--ink)" stroke-width="1" />`;
        })
            .join("") + `<text x="384" y="108" class="caption" font-size="11">OS thread pool</text>`;
        const lightParts = [];
        for (let i = 0; i < lightCount; i++) {
            const col = i % 12;
            const row = Math.floor(i / 12);
            const x = 384 + col * 22;
            const y = 122 + row * 16;
            const pulse = 0.35 + 0.65 * smoothstep(0.5 + 0.5 * Math.sin(t * 6 + i * 0.4));
            lightParts.push(`<rect x="${x}" y="${y}" width="14" height="10" rx="2" fill="var(--go)" opacity="${pulse.toFixed(2)}" />`);
        }
        lightTasks.innerHTML = lightParts.join("");
        osCaption.textContent = thrashing
            ? `${osCount} threads · OS thrashing / limit`
            : osCount < 12
                ? `spawned ${osCount} · reserving stack`
                : "hit process thread ceiling";
        lightCaption.textContent = scheduled
            ? `${lightCount} tasks on 4 OS threads`
            : "warming scheduler…";
    };
    return loopTimeline(svg, cycle, staticAt, draw);
}
/** Data race: Rust refuse-to-build vs Go race-at-runtime. */
function mountDataRace(root) {
    const cycle = 5.8;
    const staticAt = 2.8;
    root.innerHTML = `
    <svg viewBox="0 0 720 240" role="img" aria-label="Rust rejects two writers at compile time; Go allows the race and needs a race detector at runtime.">
      <defs>
        <pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <line x1="0" y1="0" x2="0" y2="6" stroke="var(--ink)" stroke-opacity="0.18" stroke-width="2" />
        </pattern>
      </defs>
      <rect width="720" height="240" fill="var(--paper)" />
      <text class="label" x="24" y="28">Rust borrow checker</text>
      <text class="label" x="384" y="28">Go runtime</text>
      <text class="caption" x="24" y="48">two writers → compile error</text>
      <text class="caption" x="384" y="48">two writers → silent race</text>

      <rect id="user-rust" x="120" y="90" width="72" height="48" rx="6" fill="var(--well)" stroke="var(--ink)" stroke-width="1.5" />
      <text x="132" y="118" font-size="12" font-weight="600">user</text>
      <g id="rust-writers"></g>
      <rect id="rust-block" x="24" y="160" width="300" height="36" rx="6" fill="var(--slow)" opacity="0" />
      <text id="rust-error" x="36" y="182" font-size="12" font-weight="560" fill="#111" opacity="0">E0499 cannot borrow mutably twice</text>

      <rect id="user-go" x="480" y="90" width="72" height="48" rx="6" fill="var(--well)" stroke="var(--ink)" stroke-width="1.5" />
      <text x="492" y="118" font-size="12" font-weight="600">user</text>
      <g id="go-writers"></g>
      <rect id="go-corrupt" x="480" y="90" width="72" height="48" rx="6" fill="url(#hatch)" opacity="0" />
      <text id="go-status" class="caption" x="384" y="182">compiles · runs</text>
      <text id="go-hint" class="caption" x="384" y="208">need go run -race to catch it</text>
    </svg>
  `;
    const svg = root.querySelector("svg");
    const rustWriters = root.querySelector("#rust-writers");
    const goWriters = root.querySelector("#go-writers");
    const rustBlock = root.querySelector("#rust-block");
    const rustError = root.querySelector("#rust-error");
    const goCorrupt = root.querySelector("#go-corrupt");
    const goStatus = root.querySelector("#go-status");
    const goHint = root.querySelector("#go-hint");
    const userRust = root.querySelector("#user-rust");
    const arrow = (x1, y1, x2, y2, color, opacity) => {
        const mx = (x1 + x2) / 2;
        return `<path d="M${x1} ${y1} Q${mx} ${y1 - 18} ${x2} ${y2}" fill="none" stroke="${color}" stroke-width="2" opacity="${opacity}" marker-end="none" />
      <circle cx="${x1}" cy="${y1}" r="5" fill="${color}" opacity="${opacity}" />`;
    };
    const draw = (t) => {
        const approach = smoothstep(t / 1.1);
        const clash = t > 1.2 && t < 2.6;
        const blocked = t >= 1.6;
        const goClash = t > 1.4 && t < 3.8;
        const corrupt = t > 2.2 && t < 4.6;
        const leftX = 48 + (1 - approach) * 20;
        const rightX = 264 - (1 - approach) * 20;
        rustWriters.innerHTML =
            arrow(leftX, 114, 120, 114, "var(--slow)", approach) +
                arrow(rightX, 114, 192, 114, "var(--slow)", approach) +
                `<text x="${leftX - 8}" y="138" font-size="11" fill="var(--muted)" opacity="${approach}">&mut</text>
       <text x="${rightX - 4}" y="138" font-size="11" fill="var(--muted)" opacity="${approach}">&mut</text>`;
        rustBlock.setAttribute("opacity", blocked ? "0.95" : "0");
        rustError.setAttribute("opacity", blocked ? "1" : "0");
        userRust.setAttribute("fill", clash && !blocked ? "var(--slow)" : "var(--well)");
        if (blocked) {
            userRust.setAttribute("stroke-dasharray", "4 3");
        }
        else {
            userRust.removeAttribute("stroke-dasharray");
        }
        const goLeft = 404 + (1 - approach) * 16;
        const goRight = 620 - (1 - approach) * 16;
        const jitter = goClash ? Math.sin(t * 22) * 3 : 0;
        goWriters.innerHTML =
            arrow(goLeft, 114 + jitter, 480, 114, "var(--go)", approach) +
                arrow(goRight, 114 - jitter, 552, 114, "var(--go)", approach) +
                `<text x="${goLeft - 4}" y="138" font-size="11" fill="var(--muted)" opacity="${approach}">go</text>
       <text x="${goRight - 4}" y="138" font-size="11" fill="var(--muted)" opacity="${approach}">go</text>`;
        goCorrupt.setAttribute("opacity", corrupt ? "0.9" : "0");
        goStatus.textContent = corrupt
            ? "data race · age corrupted"
            : goClash
                ? "both writers live"
                : "compiles · runs";
        goHint.textContent = corrupt ? "caught only with -race / luck" : "need go run -race to catch it";
    };
    return loopTimeline(svg, cycle, staticAt, draw);
}
const scenes = new Map([
    ["cpu-race", { mount: mountCpuRace, styles: sharedSceneStyles }],
    ["memory-pulse", { mount: mountMemoryPulse, styles: sharedSceneStyles }],
    ["cold-build", { mount: mountColdBuild, styles: sharedSceneStyles }],
    ["concurrency", { mount: mountConcurrency, styles: sharedSceneStyles }],
    ["data-race", { mount: mountDataRace, styles: sharedSceneStyles }],
]);
export function bootIframeScenes() {
    const app = document.querySelector("#app");
    if (!(app instanceof HTMLElement))
        return;
    const styleEl = document.head.appendChild(document.createElement("style"));
    let dispose;
    const mount = () => {
        dispose?.();
        app.replaceChildren();
        const key = location.hash.slice(1) || "cpu-race";
        const scene = scenes.get(key) ?? scenes.get("cpu-race");
        styleEl.textContent = scene.styles;
        dispose = scene.mount(app);
    };
    mount();
    window.addEventListener("hashchange", mount);
    reportHeight();
}

bootIframeScenes();
