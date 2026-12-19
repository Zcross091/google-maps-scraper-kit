# Security Policy

This document describes what security issues are in scope for [Zcross091/google-maps-scraper-kit](https://github.com/Zcross091/google-maps-scraper-kit), how to report them, and what is out of scope.

## What to report

Report any issue that could expose the local engine, leak credentials or scraped data, bypass SSRF/origin checks, or execute unintended code. Examples:

- Any way to reach the engine API beyond `127.0.0.1` / `localhost` / `[::1]` (Host header / DNS rebinding / CORS / CSRF bypass).
- Any bypass of SSRF protections when fetching business websites (private, loopback, or link-local IP access, redirect bypasses, or missing timeouts/size caps).
- Any leak of `SCRAPER_API_KEY` or proxy credentials (proxy passwords must always be masked as `***` in API responses, UI, and logs).
- Any bypass of the pinned SHA-256 verification when downloading Chrome for Testing in `engine/browser.py`.
- Unsafe handling of scraped CSV/JSON output (formula injection in CSV downloads or XSS in the Web UI).

## Security model

- **Local-only binding:** `engine/serve.py` listens on `127.0.0.1` (and `[::1]`) only. Do not expose port `8080` to a public or untrusted network.
- **Optional API key:** Setting `SCRAPER_API_KEY` in `.env` requires `X-API-Key` on API endpoints including `/api/v1/jobs`, `/api/v1/cities`, `/api/v1/locations`, and `/api/v1/registry`.
- **Host & Origin checks:** Foreign `Host` headers receive `421` and foreign `Origin` headers receive `403`.
- **Data endpoints:** Bulk deletion (`DELETE /api/v1/jobs?status=pending|active`) and registry clearing (`DELETE /api/v1/registry`) share the same `guard()` checks.
- **No telemetry:** The engine talks only to Google Maps, business websites (when email/social checks are enabled), and `dns.google` (when `verify_emails` is enabled). The Web UI in the browser also fetches the pinned business category list, sponsor JSON, and latest release info from GitHub unless disabled (`SCRAPER_NO_UPDATE_CHECK=1`).

## Where to report

Please report vulnerabilities privately using GitHub's security advisory form for this fork:

- **Fork advisories:** [https://github.com/Zcross091/google-maps-scraper-kit/security/advisories/new](https://github.com/Zcross091/google-maps-scraper-kit/security/advisories/new)

If the issue affects the upstream engine itself, you may also report it privately to upstream:

- **Upstream advisories:** [https://github.com/Mahanaicoach/google-maps-scraper-kit/security/advisories/new](https://github.com/Mahanaicoach/google-maps-scraper-kit/security/advisories/new)

Do not open a public GitHub issue for security vulnerabilities.

## Out of scope

- Issues caused by intentionally exposing the local API to an external network.
- Vulnerabilities in Chrome, Chromium, Edge, Brave, or base Docker images (report those upstream to their maintainers).
- Google rate-limiting or temporarily blocking your IP address (expected behavior when scraping without proxies).
