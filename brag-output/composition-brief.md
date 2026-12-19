# Hyperframes Composition Brief: Google Maps Scraper Kit (Zcross091 Edition)

## Objective
Create a 20-second polished launch-style brag video for **Google Maps Scraper Kit (Zcross091 Edition)**.

## Output
- Composition directory: `brag-output/composition/`
- Rendered video: `brag-output/brag.mp4`
- Format: landscape — 1920x1080 (30fps)
- Duration: 20s

## Source Material
- Project root: `google-maps-scraper-kit`
- Primary files read: `README.md`, `engine/serve.py`, `scripts/scrape.py`, `scripts/mcp_server.py`
- Product name: Google Maps Scraper Kit
- Tagline / strongest claim: "No API keys. No SaaS credits. 100% local on localhost:8080."
- Key UI or visual moment to recreate: `New search` card (`What` + `Where` with Continent/Country picker), `Collect` pill toggles, `Jobs` table with `Download all CSV`
- Copy that must appear verbatim:
  - "No API keys. No SaaS credits."
  - "100% Local · localhost:8080"
  - "Phone or email required"
  - "Skip already scraped"
  - "Download all CSV"
  - "github.com/Zcross091/google-maps-scraper-kit"

## Creative Direction
- Tone preset: `polished`
- Creative direction: quiet, crisp editorial product film matching the app's warm paper, ink, and emerald palette
- Interpretation: high readability, generous settled holds, smooth ease-out slides, restrained tactile SFX.
- Angle: Show the real local workflow—picking any continent/country/city, keeping only contactable leads, skipping duplicates, and exporting one merged CSV—plus MCP support.
- Hook: "No API keys. No SaaS credits." + "100% Local · localhost:8080"
- Outro / punchline: "246 countries · 7 continents · Web UI · CLI · Stdio MCP" + `github.com/Zcross091/google-maps-scraper-kit`
- Avoid:
  - Generic SaaS language
  - Abstract filler visuals
  - Real scraped customer/business rows (use only placeholder names like `Example Roasters`, `Alpine Dental`)

## Visual Identity
- Background: `#f5f3ee` (`--paper`), Card surface: `#fffdf8` (`--sheet`)
- Text: `#17191c` (`--ink`), Muted: `#5b5f66` (`--soft`), Border: `#dcd8ce` (`--rule`)
- Accent: `#0b7a5b` (`--go`), Ring: `#2f8f73`
- Display font: `Georgia, "Iowan Old Style", serif`
- Body font: `system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`
- Mono font: `ui-monospace, Consolas, monospace`
- Visual references from the project: Exact `:root` CSS tokens and `.search`, `.tag`, `.chip`, `.dl-all-btn` styles from `engine/serve.py`.

## Storyboard
1. **Hook** — 3.5s (0.0–3.5s) — "No API keys. No SaaS credits." + "100% Local · localhost:8080"
2. **Pick Anywhere** — 5.5s (3.5–9.0s) — `New search` card: `What` pills + `Where` Continent/Country (`Europe` → `Austria`) + `+ Add Austria` → 3 city pills (`Vienna, AT`, `Graz, AT`, `Linz, AT`)
3. **Smart Filters & Registry** — 4.5s (9.0–13.5s) — `Collect` pills (`Emails`, `Social accounts`, `Phone or email required`, `Skip already scraped`) activating sequentially
4. **One-Click Export** — 3.5s (13.5–17.0s) — `Jobs` table + cursor clicks `Download all CSV` → `all-leads.csv` with placeholder rows
5. **Outro** — 3.0s (17.0–20.0s) — "Google Maps Scraper Kit" + "246 countries · 7 continents · Web UI · CLI · Stdio MCP" + `github.com/Zcross091/google-maps-scraper-kit`

## Audio
- Audio role: warm upbeat bed with restrained UI motion SFX
- Music: `happy-beats-business-moves-vol-1-by-ende-dot-app.mp3`
- Music treatment: start 0s, 0.4s fade-in, 0.28 volume, 1.2s fade-out at end
- Music cue guidance: `happy-beats-business-moves-vol-1-by-ende-dot-app.music-cues.json` (120.19 BPM; strong cues at 16.02s, 17.02s)
- SFX: `impact/impactSoft_medium_001.ogg`, `impact/impactSoft_medium_004.ogg`, `impact/impactBell_heavy_000.ogg`, `interface/click_003.ogg`, `interface/click_002.ogg`, `interface/switch_007.ogg`
- Audio files: copied into `brag-output/composition/assets/`
