---
title: "Self-hosting Penpot"
shortTitle: "Self-hosting Penpot"
date: "2026-12-10"
status: "published"
description: "Self-hosting Penpot 2.20 on an Ubuntu droplet: Caddy HTTPS while DNS caught up, why MCP dropped connections, two Docker Compose gotchas, and how to lock it down."
routeOverride: "/writing/self-hosting-penpot"
tags:
  - "penpot"
  - "self-hosted"
  - "devops"
  - "docker"
---
<figure>
  <img src="/images/penpot-fullstack-design.webp" alt="Penpot Full-stack Design graphic showing the Penpot logo, toolbar icons, and editable design canvas" loading="eager" decoding="async" />
  <figcaption>Penpot: open source, self hostable design tooling built around full stack workflows. Image from <a href="https://penpot.app/">penpot.app</a>.</figcaption>
</figure>

<mark>I wanted our design system to work with an AI agent without paying for a seat just to read a button.</mark> That pushed me to self host Penpot so I could test our Figma Design System tokens on <img src="/doodle-spaces.svg" width="18" height="18" alt="" aria-hidden="true" class="inline-doodle" /> **Spaces** and run MCP freely, which I wrote about in [Penpot? Penpot!!](/writing/penpot-penpot-penpot).

Our CTO gave me a fresh Ubuntu droplet for the R&D, so I spun up Penpot `2.20` on its own subdomain with Caddy HTTPS, company email whitelisting, and MCP turned on <img src="/doodle-sweat-smile.svg" width="18" height="18" alt="" aria-hidden="true" class="inline-doodle" />. Like [Self-hosting Outline](/writing/self-hosting-outline), this is the setup log, with hostnames, IPs, and company domains generalized.

## Why Penpot

Figma is still king for UX/UI work, and our design team uses it every day. On the dev side, though, self hosting [Penpot](https://penpot.app/)[^1] solved my biggest bottleneck: <mark class="mint">unlimited MCP calls and zero rate limits</mark>. For a small company like ours with just a handful of devs, maybe, just maybe, Penpot is what we need <span class="mark-wavy">(open source, self hostable, native design tokens, and no seat limits)</span>.

<figure>
  <img src="/images/penpot-mcp-ui.webp" alt="Penpot interface showing the Design System Tokens panel, an MCP Client prompt, and live CSS code inspection" loading="lazy" decoding="async" />
  <figcaption>Penpot 2.20 brings native design tokens, WebGL rendering, and an MCP bridge into one self hosted canvas. Image from <a href="https://penpot.app/blog/">penpot.app</a>.</figcaption>
</figure>

### Why Penpot 2.20

[Penpot `2.20.0`](https://github.com/penpot/penpot/releases/tag/2.20.0) is the release that makes switching worth it. The headline reason is the bundled `penpotapp/mcp:2.20` container <img src="/doodle-plugin.svg" width="18" height="18" alt="" aria-hidden="true" class="inline-doodle" />:

| What | Before | With Penpot `2.20` |
| :--- | :--- | :--- |
| **AI & MCP** | Standalone repo, single open file | <mark class="sky">**Multi-file MCP in core**</mark>: works with **ChatGPT Business** and **Claude Business** |
| **Canvas** | Slower CPU rendering on large files | **WebGL on by default** for new accounts |
| **Exports & Tokens** | Exports freeze the editor | **Non-blocking exports** and **API-ready tokens** for CI |

### Server specs

I kept the migration simple: instead of cloning an old database, I imported a clean `.penpot` export straight into `2.20`.

The droplet is small, so I added a `2 GB` swapfile to keep Postgres alive during big `.penpot` imports or JVM spikes:

```text
OS      Ubuntu 22.04.5 LTS (supported until April 2027; skipped 24.04 upgrade)
CPU     2 vCPU
RAM     7.8 GB + 2 GB swapfile
Disk    25 GB
```

## Caddy and DNS

After clearing a few Ubuntu `22.04` `apt` and swapfile snags, I used Caddy[^2] for automatic HTTPS. The trick was the order of things.

DNS was not pointed at the droplet yet, so I started Caddy on `:80` and had it proxy to `127.0.0.1:9001`. That way Let's Encrypt would not fail its challenge while I waited on DNS.

Then I updated the record and watched it with `dig`. `1.1.1.1` showed the new droplet IP right away. `8.8.8.8` and my local DNS kept the old IP until their TTLs ran out. Let's Encrypt asks the authoritative nameservers directly, so I did not have to wait for all of that. I switched Caddy to the real domain right away:

```text
penpot.example.com {
    encode zstd gzip

    reverse_proxy 127.0.0.1:9001 {
        flush_interval -1
    }
}
```

`encode zstd gzip` compresses HTML, JS, CSS, JSON, and SVG on the fly, and it skips images that are already compressed. `flush_interval -1` keeps WebSockets and large `.penpot` uploads streaming smoothly.

## Why MCP failed

I wired the Penpot MCP server straight into our **ChatGPT Business** and **Claude Business** accounts so our developers can query designs without needing paid Figma seats.

My first test used the raw droplet IP. That worked locally when my own machine connected directly, and the Penpot site loaded fine in a browser, <mark class="peach">but ChatGPT and Claude rejected it immediately</mark>. Cloud MCP clients verify the server certificate and drop any raw IP or untrusted TLS connection. <u>A real domain with Let's Encrypt fixed it.</u>

Even with HTTPS working, tool calls said `No Penpot instance connected for user token`. Enabling MCP[^3] on the server is only the first layer. Someone still has to <mark>open the design file in a browser tab, click Connect in the toolbar, and keep that tab awake</mark>. If the tab sleeps, the agent goes blind.

<mark class="mint">Try the interactive workspace below:</mark> click the `Tab`, `HTTPS` URL bar, or `MCP` button to see how each layer breaks the bridge.

<figure class="mcp-demo-figure">
  <div class="mcp-demo" data-tls="https" data-tab="awake" data-mcp="on">
    <div class="mcp-chrome">
      <div class="mcp-lights" aria-hidden="true">
        <span class="mcp-tl is-red"></span>
        <span class="mcp-tl is-yellow"></span>
        <span class="mcp-tl is-green"></span>
      </div>
      <button type="button" class="mcp-tab" aria-pressed="true" title="Click to toggle tab awake or sleeping">
        <span class="mcp-tab-dot"></span>
        <span class="mcp-tab-label">Tab: Awake</span>
      </button>
      <button type="button" class="mcp-url" aria-pressed="true" title="Click to toggle HTTPS domain or raw IP">
        <span class="mcp-url-lock">HTTPS</span>
        <span class="mcp-url-text">penpot.example.com</span>
      </button>
    </div>
    <div class="mcp-workspace">
      <aside class="mcp-panel is-left" aria-hidden="true">
        <div class="mcp-panel-tabs">
          <span class="is-on">LAYERS</span>
          <span>TOKENS</span>
        </div>
        <div class="mcp-layer is-sel">Login / 430×932</div>
        <div class="mcp-layer is-sub">Spaces Logo</div>
        <div class="mcp-layer is-sub">Company ID</div>
        <div class="mcp-layer is-sub">Continue CTA</div>
      </aside>
      <div class="mcp-canvas">
        <div class="mcp-toolbar" role="group" aria-label="Penpot toolbar">
          <span class="mcp-tool is-active" aria-hidden="true">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m4 4 7 17 2.5-6.5L20 12Z"/></svg>
          </span>
          <span class="mcp-tool" aria-hidden="true">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 8V4h4M20 8V4h-4M4 16v4h4M20 16v4h-4"/></svg>
          </span>
          <span class="mcp-tool" aria-hidden="true">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="4" y="4" width="16" height="16" rx="2"/></svg>
          </span>
          <span class="mcp-tool" aria-hidden="true">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="8"/></svg>
          </span>
          <span class="mcp-tool" aria-hidden="true">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M5 6h14M12 6v13"/></svg>
          </span>
          <span class="mcp-sep" aria-hidden="true"></span>
          <button type="button" class="mcp-btn" aria-pressed="true" title="Click to toggle Penpot MCP bridge">
            <span class="mcp-btn-dot"></span>
            <span>MCP</span>
          </button>
        </div>
        <div class="mcp-artboard" aria-hidden="true">
          <div class="mcp-artboard-name">Login / 430×932</div>
          <div class="mcp-artboard-card">
            <div class="mcp-mini-logo">spaces</div>
            <div class="mcp-mini-input">Company ID</div>
            <div class="mcp-mini-input">Company email</div>
            <div class="mcp-mini-cta">Continue</div>
          </div>
        </div>
        <div class="mcp-status" aria-live="polite">
          <div class="mcp-status-row">
            <span class="mcp-status-title">ChatGPT / Claude MCP: 200 OK</span>
            <span class="mcp-status-badge">All 3 layers live</span>
          </div>
          <div class="mcp-status-code">Reading Login (430×932) and Design Tokens over TLS</div>
        </div>
      </div>
      <aside class="mcp-panel is-right" aria-hidden="true">
        <div class="mcp-panel-tabs">
          <span class="is-on">DESIGN</span>
          <span>INSPECT</span>
        </div>
        <div class="mcp-prop"><span>W</span><span>430</span></div>
        <div class="mcp-prop"><span>H</span><span>932</span></div>
        <div class="mcp-prop"><span>Fill</span><span>#0A0A0D</span></div>
        <div class="mcp-prop"><span>Zoom</span><span>100%</span></div>
      </aside>
    </div>
  </div>
  <figcaption>Click the <code>Tab</code>, <code>HTTPS</code> URL bar, or <code>MCP</code> button above to test all three bridge layers.</figcaption>
</figure>

<style>
  .mcp-demo {
    border-radius: 10px;
    overflow: hidden;
    background: #f5f4f0;
    box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.08);
    font-family: inherit;
  }
  .mcp-chrome {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 12px;
    background: #f5f4f0;
    border-bottom: 1px solid #e5e3dc;
    flex-wrap: wrap;
  }
  .mcp-lights { display: flex; gap: 6px; flex-shrink: 0; }
  .mcp-tl { width: 10px; height: 10px; border-radius: 50%; display: block; }
  .mcp-tl.is-red { background: #ff5f56; }
  .mcp-tl.is-yellow { background: #ffbd2e; }
  .mcp-tl.is-green { background: #27c93f; }
  .mcp-tab {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 10px;
    border-radius: 6px;
    border: 1px solid #d5d2c8;
    background: #ffffff;
    color: var(--content-primary);
    font: inherit;
    font-size: 11.5px;
    font-weight: 500;
    cursor: pointer;
  }
  .mcp-tab-dot { width: 7px; height: 7px; border-radius: 50%; background: #1d9a6c; }
  .mcp-demo[data-tab="sleeping"] .mcp-tab { background: #e8e6e0; color: var(--content-muted); }
  .mcp-demo[data-tab="sleeping"] .mcp-tab-dot { background: #c45c4a; }
  .mcp-url {
    flex: 1;
    min-width: 170px;
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 4px 10px;
    border-radius: 6px;
    border: 1px solid transparent;
    background: #e9e7e0;
    color: var(--content-lead);
    font-family: "JetBrains Mono", ui-monospace, monospace;
    font-size: 11px;
    cursor: pointer;
    text-align: left;
  }
  .mcp-url:hover { border-color: #d0cdc3; }
  .mcp-url-lock {
    font-family: -apple-system, BlinkMacSystemFont, sans-serif;
    font-size: 10px;
    font-weight: 600;
    padding: 1px 6px;
    border-radius: 4px;
    background: #dff3ea;
    color: #0f6b4b;
    flex-shrink: 0;
  }
  .mcp-demo[data-tls="raw"] .mcp-url-lock { background: #fbe3df; color: #a63626; }
  .mcp-url-text { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .mcp-workspace {
    display: grid;
    grid-template-columns: 126px 1fr 118px;
    background: #18191d;
  }
  @media (max-width: 600px) {
    .mcp-workspace { grid-template-columns: 1fr; }
    .mcp-panel { display: none; }
  }
  .mcp-panel {
    background: #1b1c20;
    padding: 10px 9px;
    display: flex;
    flex-direction: column;
    gap: 6px;
    font-size: 10px;
    color: #9ba0a8;
  }
  .mcp-panel.is-left { border-right: 1px solid #2b2d34; }
  .mcp-panel.is-right { border-left: 1px solid #2b2d34; }
  .mcp-panel-tabs {
    display: flex;
    gap: 8px;
    font-size: 9px;
    font-weight: 600;
    letter-spacing: 0.05em;
    color: #6d727d;
    padding-bottom: 5px;
    border-bottom: 1px solid #2b2d34;
  }
  .mcp-panel-tabs .is-on { color: #e6e7ea; }
  .mcp-layer {
    padding: 3px 6px;
    border-radius: 4px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .mcp-layer.is-sel { background: #262932; color: #31efb8; font-weight: 500; }
  .mcp-layer.is-sub { padding-left: 14px; color: #8c919b; }
  .mcp-prop {
    display: flex;
    justify-content: space-between;
    font-family: "JetBrains Mono", ui-monospace, monospace;
    font-size: 10px;
    padding: 2px 4px;
    color: #c2c6ce;
  }
  .mcp-prop span:first-child { color: #6d727d; }
  .mcp-canvas {
    padding: 14px 14px 16px;
    background: #232428;
    background-image: radial-gradient(#32343b 1px, transparent 1px);
    background-size: 16px 16px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
    transition: opacity 180ms ease;
  }
  .mcp-demo[data-tab="sleeping"] .mcp-canvas { opacity: 0.55; }
  .mcp-toolbar {
    display: inline-flex;
    align-items: center;
    gap: 3px;
    padding: 4px 6px;
    border-radius: 9px;
    background: #1b1c20;
    border: 1px solid #32343b;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.25);
  }
  .mcp-tool {
    width: 24px;
    height: 24px;
    border-radius: 5px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    color: #8c919b;
  }
  .mcp-tool.is-active { background: #2a2d35; color: #31efb8; }
  .mcp-sep { width: 1px; height: 15px; background: #32343b; margin: 0 3px; }
  .mcp-btn {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 4px 9px;
    border-radius: 6px;
    border: 1px solid rgba(49, 239, 184, 0.45);
    background: rgba(49, 239, 184, 0.12);
    color: #effff9;
    font: inherit;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.03em;
    cursor: pointer;
  }
  .mcp-btn-dot { width: 6px; height: 6px; border-radius: 50%; background: #31efb8; }
  .mcp-demo[data-mcp="off"] .mcp-btn,
  .mcp-demo[data-tab="sleeping"] .mcp-btn {
    border-color: #3c3f48;
    background: transparent;
    color: #9ba0a8;
  }
  .mcp-demo[data-mcp="off"] .mcp-btn-dot,
  .mcp-demo[data-tab="sleeping"] .mcp-btn-dot { background: #6b707b; }
  .mcp-artboard {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }
  .mcp-artboard-name {
    font-family: "JetBrains Mono", ui-monospace, monospace;
    font-size: 10px;
    color: #31efb8;
  }
  .mcp-artboard-card {
    width: 148px;
    padding: 12px 12px;
    border-radius: 8px;
    background: #0d0d10;
    border: 1px solid #31efb8;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 5px;
  }
  .mcp-demo[data-mcp="off"] .mcp-artboard-card,
  .mcp-demo[data-tab="sleeping"] .mcp-artboard-card,
  .mcp-demo[data-tls="raw"] .mcp-artboard-card { border-color: #363942; }
  .mcp-demo[data-mcp="off"] .mcp-artboard-name,
  .mcp-demo[data-tab="sleeping"] .mcp-artboard-name,
  .mcp-demo[data-tls="raw"] .mcp-artboard-name { color: #8c919b; }
  .mcp-mini-logo {
    font-family: Georgia, serif;
    font-size: 14px;
    font-weight: 700;
    color: #fffaed;
    margin-bottom: 2px;
  }
  .mcp-mini-input {
    width: 100%;
    padding: 3px 6px;
    border-radius: 4px;
    background: #1b1c20;
    border: 1px solid #2b2d34;
    font-size: 8.5px;
    color: #7c818c;
  }
  .mcp-mini-cta {
    width: 100%;
    padding: 4px 0;
    margin-top: 2px;
    border-radius: 4px;
    background: #1495f5;
    font-size: 9px;
    font-weight: 600;
    color: #ffffff;
    text-align: center;
  }
  .mcp-status {
    width: 100%;
    padding: 9px 12px;
    border-radius: 7px;
    border: 1px solid #295f4d;
    background: #142620;
    display: flex;
    flex-direction: column;
    gap: 3px;
    font-size: 11.5px;
  }
  .mcp-status.is-err { border-color: #63332b; background: #261715; }
  .mcp-status-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .mcp-status-title { font-weight: 600; color: #eef2f0; }
  .mcp-status-badge {
    font-size: 10px;
    font-weight: 600;
    padding: 1px 6px;
    border-radius: 4px;
    background: rgba(49, 239, 184, 0.14);
    color: #5ce0b8;
  }
  .mcp-status.is-err .mcp-status-badge { background: rgba(245, 146, 132, 0.14); color: #f59284; }
  .mcp-status-code {
    font-family: "JetBrains Mono", ui-monospace, monospace;
    font-size: 10.5px;
    color: #9ed8c4;
  }
  .mcp-status.is-err .mcp-status-code { color: #f59284; }
</style>

<script>
  (() => {
    const root = document.querySelector(".mcp-demo");
    if (!root) return;
    const tabBtn = root.querySelector(".mcp-tab");
    const tabLabel = root.querySelector(".mcp-tab-label");
    const urlBtn = root.querySelector(".mcp-url");
    const urlLock = root.querySelector(".mcp-url-lock");
    const urlText = root.querySelector(".mcp-url-text");
    const mcpBtn = root.querySelector(".mcp-btn");
    const status = root.querySelector(".mcp-status");
    const statusTitle = root.querySelector(".mcp-status-title");
    const statusBadge = root.querySelector(".mcp-status-badge");
    const statusCode = root.querySelector(".mcp-status-code");

    function render() {
      const https = root.dataset.tls === "https";
      const awake = root.dataset.tab === "awake";
      const mcpOn = root.dataset.mcp === "on";
      tabBtn.setAttribute("aria-pressed", String(awake));
      urlBtn.setAttribute("aria-pressed", String(https));
      mcpBtn.setAttribute("aria-pressed", String(mcpOn));
      tabLabel.textContent = awake ? "Tab: Awake" : "Tab: Sleeping";
      urlLock.textContent = https ? "HTTPS" : "Raw IP";
      urlText.textContent = https ? "penpot.example.com" : "203.0.113.10:9001";

      if (!https) {
        status.classList.add("is-err");
        statusTitle.textContent = "ChatGPT / Claude MCP: TLS dropped";
        statusBadge.textContent = "Layer 1 failed";
        statusCode.textContent = "Untrusted cert on raw IP; cloud MCP client refused connection";
      } else if (!awake) {
        status.classList.add("is-err");
        statusTitle.textContent = "ChatGPT / Claude MCP: Tab sleeping";
        statusBadge.textContent = "Layer 2 failed";
        statusCode.textContent = "No Penpot instance connected for user token";
      } else if (!mcpOn) {
        status.classList.add("is-err");
        statusTitle.textContent = "ChatGPT / Claude MCP: Disconnected";
        statusBadge.textContent = "Layer 3 failed";
        statusCode.textContent = "No Penpot instance connected for user token";
      } else {
        status.classList.remove("is-err");
        statusTitle.textContent = "ChatGPT / Claude MCP: 200 OK";
        statusBadge.textContent = "All 3 layers live";
        statusCode.textContent = "Reading Login (430×932) and Design Tokens over TLS";
      }
    }

    tabBtn.addEventListener("click", () => {
      root.dataset.tab = root.dataset.tab === "awake" ? "sleeping" : "awake";
      render();
    });
    urlBtn.addEventListener("click", () => {
      root.dataset.tls = root.dataset.tls === "https" ? "raw" : "https";
      render();
    });
    mcpBtn.addEventListener("click", () => {
      root.dataset.mcp = root.dataset.mcp === "on" ? "off" : "on";
      render();
    });
  })();
</script>

## Docker Compose <img src="/doodle-docker.svg" width="28" height="20" alt="" aria-hidden="true" class="post-doodle" />

I started from Penpot's [official Docker Compose guide](https://help.penpot.app/technical-guide/getting-started/docker/).[^4] Their default `docker-compose.yaml` keeps the shared `PENPOT_FLAGS` in one YAML anchor at the top. Since this box is on HTTPS, I stripped out the dev flags (`disable-secure-session-cookies`, `enable-prepl-server`) and kept the ones I needed:

```yaml
PENPOT_FLAGS: >-
  enable-mcp
  disable-email-verification
  disable-registration
  enable-login-with-password
  enable-email-whitelist
```

## Who gets to log in

Instead of wiring up Microsoft Entra ID and OIDC, I kept auth simple for the internal R&D pilot with our CTO. I set `PENPOT_REGISTRATION_DOMAIN_WHITELIST: "example-company.com"` under `penpot-backend` so signups bind to our company email domain.

Combined with the dedicated subdomain, Caddy HTTPS, and `enable-mcp`, the setup was solid enough for real internal work. Once everyone who needed access had an account, I flipped `enable-registration` to `disable-registration` so no outside signups could sneak in.

## Two Compose gotchas <img src="/doodle-blue-cat.svg" width="44" height="28" alt="" aria-hidden="true" class="post-doodle" />

**1. `services.penpot-frontend.ports must be a array`.** I wanted `penpot-frontend` bound to localhost with `127.0.0.1:9001:8080`. Compose wants that as a YAML list item, so it needs to look like `- "127.0.0.1:9001:8080"`.

**2. A `502 Bad Gateway` and `FATAL: password authentication failed for user "penpot"`.** This one was sneaky. The browser showed Penpot's maintenance `502` page, while `penpot-backend` quietly crash looped about every three minutes.

The reason is that <mark class="sky">HikariPool starts with `min-size=0`</mark>. So the Postgres login did not fail until `app.migrations` ran.

The fix was to make `POSTGRES_PASSWORD` and `PENPOT_DATABASE_PASSWORD` match in `docker-compose.yaml`. Postgres had already created its empty volume with the wrong password, so I wiped it:

```bash
docker compose down -v && docker compose up -d
```

On a 2 vCPU box, the JVM and the Clojure backend take about 30 to 45 seconds to warm up. Then the migrations finish and <mark class="mint">all 8 containers come up healthy</mark>: `frontend`, `backend`, `exporter`, `mcp`, `admin-console`, `postgres`, `valkey`, and `mailpit`.

## Lock it down

Once `.penpot` imports, WebGL rendering, Caddy HTTPS, and Penpot MCP are working, lock down the three things that are easy to miss on a fresh box:

- **Bind internal ports to localhost.** Docker bypasses `ufw`, so keep `penpot-frontend` (`127.0.0.1:9001:8080`) and `penpot-mailpit` (`127.0.0.1:8025:8025`) off `0.0.0.0`.
- **Close public signups.** Flip `enable-registration` to `disable-registration` once your team is in, or put OIDC in front of it.
- **Keep TLS and DB clean from day one.** Point DNS before requesting a certificate, and match your Postgres passwords before the first `docker compose up`.

With that locked down, I finally have what I set out for: my own Penpot `2.20` box on HTTPS with unlimited MCP calls, zero rate limits, and no seat limits. Now back to [Spaces](https://github.com/raquezha/spaces).

## Acknowledgements

Thanks to our CTO for backing this R&D, spinning up the Ubuntu droplet and subdomain, and testing the self hosted Penpot workflow alongside me.

[^1]: [Penpot](https://penpot.app/) and its [source on GitHub](https://github.com/penpot/penpot).
[^2]: [Caddy Automatic HTTPS](https://caddyserver.com/docs/automatic-https) handles TLS certificates automatically.
[^3]: Penpot's bundled MCP server now lives in the main [`penpot/penpot`](https://github.com/penpot/penpot) repository (the older standalone `penpot/penpot-mcp` repo was archived in October 2026) and bridges AI agents to an open Penpot browser session.
[^4]: [Penpot Docker Compose Guide](https://help.penpot.app/technical-guide/getting-started/docker/) documents the base `docker-compose.yaml` and environment flags.
