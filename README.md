# Google Maps Scraper Kit (Zcross091 Edition)

<p align="center">
  <img src="assets/banner.svg" alt="Google Maps Scraper Kit: local Google Maps lead generation with Web UI, CLI, and REST API" width="100%">
</p>

<p align="center">
  <a href="https://github.com/Zcross091/google-maps-scraper-kit"><img alt="Repository" src="https://img.shields.io/badge/GitHub-Zcross091%2Fgoogle--maps--scraper--kit-0b1220?style=flat-square&logo=github"></a>
  <a href="LICENSE"><img alt="License: AGPL-3.0" src="https://img.shields.io/badge/license-AGPL--3.0-059669?style=flat-square"></a>
  <img alt="Runs 100% locally" src="https://img.shields.io/badge/runs-100%25%20local-059669?style=flat-square">
  <img alt="No API keys" src="https://img.shields.io/badge/API%20keys-none-334155?style=flat-square">
  <img alt="Python 3.9+" src="https://img.shields.io/badge/python-3.9%2B-3776ab?style=flat-square&logo=python&logoColor=white">
  <img alt="Windows | macOS | Linux" src="https://img.shields.io/badge/Windows%20%7C%20macOS%20%7C%20Linux-supported-475569?style=flat-square">
</p>

A local, open-source **Google Maps scraper** for **B2B lead generation**. Extract local business names, phone numbers, emails, websites, ratings, review counts, and social profiles, then export leads to CSV — with **zero API keys**, **zero required `pip` installs**, a **Web UI**, a **CLI**, and a **local REST API**. Runs directly on your machine using Python's standard library and your installed Chrome, Edge, Brave, or Chromium (or optional Docker).

> **Launch video:** [Watch the looping walkthrough (`brag-output/brag.gif`)](brag-output/brag.gif)

<p align="center">
  <a href="brag-output/brag.gif">
    <img src="brag-output/brag.gif" alt="Google Maps Scraper Kit — looping walkthrough" width="100%">
  </a>
</p>

This fork extends Google Maps Scraper Kit with **worldwide continent/country/city browsing**, a **phone-or-email-required filter** across both CLI and Web UI, a **global duplicate-skip registry with per-job toggle**, a **one-click `Cancel all` button**, and **pre-selected default business categories**.

---

## Quick Start

Requires **Python 3.9+** and **Google Chrome** (or Edge, Brave, or Chromium). If no browser is found, the first start downloads Chrome for Testing once (~100 MB, SHA-256 verified).

### Windows (PowerShell)
```powershell
git clone https://github.com/Zcross091/google-maps-scraper-kit.git
cd google-maps-scraper-kit
py scripts/engine.py start
```

### macOS / Linux
```bash
git clone https://github.com/Zcross091/google-maps-scraper-kit.git
cd google-maps-scraper-kit
python3 scripts/engine.py start
```

Then open **http://localhost:8080** in your browser, or run scrapes from the terminal.

* **Stop the engine:** `py scripts/engine.py stop` (or `python3`)
* **Restart the engine:** `py scripts/engine.py restart` *(in-progress jobs automatically resume from their last finished keyword)*
* **Port 8080 already in use?** Copy `.env.example` to `.env` and set `SCRAPER_PORT=8081`.
* **Prefer Docker?** Run `docker compose up -d` instead of `engine.py start`.

---

## What's Added in This Fork

| Feature | Where | What it does |
| :--- | :--- | :--- |
| **Continent, Country & City Browser** | Web UI + `engine/locations.py` + `/api/v1/locations` | Covers all **246 GeoNames country codes** and **7 continents**. Browse or filter by continent/country, bulk-add `Top 1`–`Top 250` cities (round-robin across countries when adding a whole continent), or search directly by city, country name (`Austria`, `Germany`), alias (`UK`, `USA`, `UAE`), or continent (`Europe`, `Asia`). |
| **Phone or Email Required (`--has-contact`)** | Web UI (default **on**) + Engine + `scripts/scrape.py` + `scripts/leads.py` | Keeps businesses **regardless of whether they have a website**, as long as they have a **phone number, a real email, or both** (junk emails and failed MX domains are dropped first). Works on new jobs and on `Leads CSV` / `Full CSV` / `JSON` downloads from older jobs. |
| **Global Duplicate-Skip Registry** | Web UI + `registry.db` + `/api/v1/registry` | Tracks place IDs scraped across all jobs so repeated runs only collect new leads. Includes a **`Skip already scraped`** per-job checkbox (default **on**; uncheck to re-scrape a city while still registering new IDs) and a **Clear registry** button. |
| **One-Click `Cancel all`** | Web UI + `DELETE /api/v1/jobs?status=active\|pending` | Stops and deletes all waiting/running jobs at once while keeping completed (`ok`) results untouched. |
| **One-Click `Download all CSV`** | Web UI + `GET /api/v1/jobs/download` | Merges all jobs' stored CSVs in chronological order into one deduplicated `all-leads.csv` (respects `Phone or email required`). |
| **Stdio MCP Server** | `scripts/mcp_server.py` | Zero-dependency MCP server exposing 9 tools (`scrape_leads`, `list_locations`, `search_cities`, `download_all_csv`, `cancel_jobs`, `filter_leads`, etc.) for Claude Desktop, Cursor, Antigravity, and VS Code. |
| **Default Business Categories** | Web UI (`What`) | Pre-selects 5 common categories on first load (`Coffee Shops`, `Italian Restaurants`, `Plumbers`, `Digital Marketing Agencies`, `Fitness Centers`), matching `engine/presets/business-types.json`. |
| **Repo Links & Governance** | Web UI + Docs | **Star on GitHub** points to `Zcross091/google-maps-scraper-kit`. Includes updated [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and [NOTICE](NOTICE). |

---

## Using the Web UI (`http://localhost:8080`)

1. **What:** Default business categories are pre-selected as removable pills. Type to add more from the preset list (or Google Business Profile categories when online).
2. **Where:**
   * **Search directly:** Type a city (`Austin`), country (`Austria`), alias (`UK`), or continent (`Europe`).
   * **Browse & bulk-add:** Choose a **Continent** and/or **Country**, pick `Top 1` to `Top 250`, and click **`+ Add <Country/Continent>`**. Repeat to combine multiple countries or continents, and click **Clear all** to reset.
3. **Collect toggles:**
   * **Emails** *(on)* — Crawls business websites for email addresses.
   * **Social accounts** *(on)* — Extracts Instagram, Facebook, LinkedIn, TikTok, YouTube, and X links.
   * **Render websites (Playwright)** *(off)* — Optional JS fallback (see [SETUP.md](SETUP.md)).
   * **Phone or email required** *(on)* — Filters jobs and downloads to businesses with at least a phone number or real email, with or without a website.
   * **Skip already scraped** *(on)* — Skips place IDs already in the global registry; uncheck to re-scrape.
4. **Advanced options:** Set `Depth` (~20 places per step), `Time limit, seconds` (raise for large multi-keyword jobs or when reading reviews), `Reviews per place` (`0`–`5`), and optional DNS MX email verification.
5. **Jobs:**
   * Active and waiting jobs show a **`Cancel all (N)`** button in the section header (completed jobs are kept).
   * Once a job has collected rows, download **Leads CSV** (8 core lead fields + socials, junk emails dropped), **Full CSV** (36+ raw columns), or **JSON**.

---

## Using the CLI

*(Use `py` on Windows PowerShell, `python3` on macOS/Linux.)*

### Basic scrape (keeps businesses with or without a website, requiring phone or email)
```powershell
py scripts/scrape.py "dentists in Vienna" --city "Vienna, Austria" --depth 5 --has-contact --out vienna-dentists.csv
```

### Whole-city coverage (past Google's ~120-result cap)
```powershell
# 3x3 map grid (deduped)
py scripts/scrape.py "dentists in Denver CO" --city "Denver, CO" --grid 3 --has-contact

# Deeper adaptive grid (splits capped tiles into sub-tiles; slower)
py scripts/scrape.py "restaurants in Denver CO" --city "Denver, CO" --deep-scan --has-contact
```

### High-intent ad-tech & email verification
```powershell
py scripts/scrape.py "roofing contractors in Phoenix AZ" --city "Phoenix, AZ" --depth 3 --tech --verify-emails --min-rating 4.0 --has-contact --out roofers.csv
```

### Filter an existing CSV or JSON without re-scraping
```powershell
py scripts/leads.py results.csv --has-contact --out contactable.csv
```

### Common CLI Flags

| Flag | Description |
| :--- | :--- |
| `--has-contact` | Keep rows with a phone number, a real email, or both (regardless of website). Runs after email crawling and `--verify-emails`. |
| `--has-phone` / `--has-email` | Require phone / require email (AND-combined if both are passed). |
| `--no-website` | Keep only businesses without a website. |
| `--tech` | Detect Meta Pixel, Google Ads tag, analytics, Bing/LinkedIn/TikTok pixels, CMS, mobile support, and sort by `intent_score` (0–100). |
| `--verify-emails` | Check DNS MX records via `dns.google`, drop dead domains, and add `email_host`. |
| `--min-rating X` / `--min-reviews N` | Filter by minimum rating or review count. |
| `--reviews 1..5 --full` | Fetch review text, star histogram, opening hours, coordinates, place IDs, and all raw columns. |
| `--exclude old.csv` | Skip places already present in an earlier CSV/JSON file. |
| `--no-socials` / `--no-email` | Skip social or email website crawling for faster runs. |
| `--browser-sites` | Retry JS-heavy websites with Playwright (requires optional setup in [SETUP.md](SETUP.md)). |
| `--proxy URL` | Rotate HTTP/HTTPS/SOCKS5 proxies across keywords (repeatable). |
| `--out path.csv\|.json` | Custom output file path and format. |

---

## Local REST API

The engine binds strictly to `127.0.0.1` (`localhost:8080`). Interactive docs are available at **http://localhost:8080/api/docs** (OpenAPI JSON at `/api/openapi.json`).

| Method & Path | Description |
| :--- | :--- |
| `GET /api/v1/jobs` | List jobs, newest first (`null` when empty). |
| `POST /api/v1/jobs` | Create a job (supports `has_contact`, `skip_scraped`, `email`, `socials`, `verify_emails`, `browser_sites`, `reviews_max`, `proxies`). |
| `DELETE /api/v1/jobs?status=active\|pending` | Bulk-cancel active (`pending` + `working`) or waiting-only (`pending`) jobs; keeps completed (`ok`) jobs. |
| `GET /api/v1/jobs/{id}` / `DELETE /api/v1/jobs/{id}` | Inspect or delete a single job. |
| `GET /api/v1/jobs/{id}/download` | Download results (`?format=csv\|leads\|json`, optional `&has_contact=1`). |
| `GET /api/v1/locations` | List all 7 continents and 246 countries with city counts. |
| `GET /api/v1/cities` | Search cities (`?q=`, `&country=AT,DE`, `&continent=Europe`, `&limit=1..500`, `&spread=1`). |
| `GET /api/v1/registry` / `DELETE /api/v1/registry` | View count/sample or clear the global duplicate-skip registry. |

---

## MCP Server (AI Agent Integration)

`scripts/mcp_server.py` is a zero-dependency **Model Context Protocol (MCP)** stdio server that lets AI clients (Claude Desktop, Cursor, Antigravity, Windsurf, VS Code) drive the scraper safely without exposing raw scraped rows into the model's context.

### Exposed MCP Tools
* `engine_status` / `engine_start` — Check or start the local engine
* `list_locations` / `search_cities` — Browse continents, countries, and cities
* `scrape_leads` — Run a scrape (`has_contact` defaults to `true`, supports `grid`, `deep_scan`, `tech`, `verify_emails`, `reviews`)
* `list_jobs` / `cancel_jobs` — Inspect or bulk-cancel `pending` / `active` jobs
* `download_all_csv` — Merge all jobs into one deduplicated CSV inside the kit folder
* `filter_leads` — Filter/sort an existing saved CSV/JSON file with `scripts/leads.py`

### Client Configuration Example
Add this to your MCP client config (replace the path with your local clone path; use `python3` on macOS/Linux):

```json
{
  "mcpServers": {
    "google-maps-scraper-kit": {
      "command": "py",
      "args": [
        "C:/Users/afaqa/OneDrive/Documents/Development/Business Management/Email miner/google-maps-scraper-kit/scripts/mcp_server.py"
      ]
    }
  }
}
```

---

## Running Tests

All core tests run offline with no network or Chrome required:

```powershell
py scripts/test_scrape.py
py scripts/test_mcp.py
py engine/test_engine.py
py engine/test_cdp.py
```

---

## Documentation

* [SETUP.md](SETUP.md) — Platform notes, optional Playwright setup, Docker, and troubleshooting
* [docs/README.md](docs/README.md) — Worked recipes and usage guides
* [CONTRIBUTING.md](CONTRIBUTING.md) — Contribution guidelines and fork attribution rules
* [SECURITY.md](SECURITY.md) — Security model and private vulnerability reporting
* [NOTICE](NOTICE) — Fork provenance and required attribution notices
* [CREDITS.md](CREDITS.md) — Upstream author and third-party dataset credits

---

## Attribution & License

* **Fork & Modifications:** Maintained by **Zcross091** ([https://github.com/Zcross091/google-maps-scraper-kit](https://github.com/Zcross091/google-maps-scraper-kit)). See [NOTICE](NOTICE) for the list of changes in this fork. When redistributing or forking this repository, please preserve the attribution to **Zcross091** and the link back to this repo alongside the upstream notices below.
* **Upstream Base:** Built on [Google Maps Scraper Kit](https://github.com/Mahanaicoach/google-maps-scraper-kit) by Mahan ([@Mahanaicoach](https://github.com/Mahanaicoach)). Releases up to `v2.3.2` were published under the MIT License ([LICENSES/MIT-v2.3.2-and-earlier.txt](LICENSES/MIT-v2.3.2-and-earlier.txt)); see [CREDITS.md](CREDITS.md) for full contributor history.
* **City Dataset:** GeoNames `cities1000` ([geonames.org](https://www.geonames.org/)), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (see [engine/presets/NOTICE.md](engine/presets/NOTICE.md)).
* **License:** Licensed under the **GNU Affero General Public License v3.0 (AGPL-3.0)** — see [LICENSE](LICENSE).
