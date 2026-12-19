# Contributing

Thanks for contributing to this fork of Google Maps Scraper Kit ([Zcross091/google-maps-scraper-kit](https://github.com/Zcross091/google-maps-scraper-kit)).

## How to contribute

- **Report bugs** with an issue containing your OS, Python version, the exact command (or Web UI settings), and the full error output.
- **Keep pull requests small** and focused on one change each.
- **Keep the core portable.** `engine/` and `scripts/scrape.py` use the Python standard library only by default — do not add required `pip` dependencies.
- **Add offline tests** for any change:
  - Engine changes go in `engine/` with tests in `engine/test_engine.py` (no network, no real Chrome).
  - CLI changes go in `scripts/` with tests in `scripts/test_scrape.py`.
- **Run tests before opening a PR:**
  - Windows (PowerShell):
    ```powershell
    py scripts/test_scrape.py
    py engine/test_engine.py
    py engine/test_cdp.py
    ```
  - macOS / Linux:
    ```bash
    python3 scripts/test_scrape.py
    python3 engine/test_engine.py
    python3 engine/test_cdp.py
    ```
- **Never commit scrape output.** CSV, JSON, and `.engine/` result files are git-ignored because they can contain personal or business contact data.

## License & Attribution for Contributions and Forks

This repository is licensed under the **GNU Affero General Public License v3.0 (AGPL-3.0)** (see [LICENSE](LICENSE)). Earlier upstream code up to `v2.3.2` remains under the MIT License (see [LICENSES/MIT-v2.3.2-and-earlier.txt](LICENSES/MIT-v2.3.2-and-earlier.txt)), and city data is from GeoNames under CC BY 4.0 (see [CREDITS.md](CREDITS.md)).

By opening a pull request to this repository, you agree that:
1. Your contribution is your own work (or properly attributed under a compatible license) and is licensed under **AGPL-3.0**.
2. Your changes preserve all existing copyright, license, and attribution notices.

If you **fork, redistribute, or build upon** this repository:
- Comply with **AGPL-3.0** (publish source code for modified versions and network services).
- Keep the existing **upstream attribution** ([Mahanaicoach/google-maps-scraper-kit](https://github.com/Mahanaicoach/google-maps-scraper-kit), GeoNames CC BY 4.0, and prior MIT contributors in [CREDITS.md](CREDITS.md)).
- Keep the **fork attribution** in [NOTICE](NOTICE) crediting **Zcross091** and linking back to `https://github.com/Zcross091/google-maps-scraper-kit` as the source of the fork's modifications (as permitted under AGPL-3.0 Section 7(b)).
