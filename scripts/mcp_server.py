#!/usr/bin/env python3
"""Stdio MCP (Model Context Protocol) server for Google Maps Scraper Kit.

Standard library only (no pip installs). Exposes the kit's engine management,
continent/country/city lookup, lead scraping, job control, merged CSV export,
and saved-file filtering as MCP tools over JSON-RPC 2.0 stdio.

Run directly (usually launched by an MCP client such as Claude Desktop, Cursor,
Windsurf, VS Code, or Antigravity):
    py scripts/mcp_server.py          # Windows
    python3 scripts/mcp_server.py     # macOS / Linux
"""
import csv
import importlib.util
import io
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(KIT, "scripts")
SERVER_NAME = "google-maps-scraper-kit"
SERVER_VERSION = "2.5.2"
DEFAULT_PROTOCOL = "2024-11-05"


def _load_script(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(SCRIPTS, f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


scrape = _load_script("scrape")


def _safe_kit_path(rel_or_name, allowed_exts=(".csv", ".json"), must_exist=False):
    """Resolve a user-supplied file path strictly inside KIT with an allowed extension."""
    if not isinstance(rel_or_name, str) or not rel_or_name.strip():
        raise ValueError("file path must be a non-empty string")
    raw = rel_or_name.strip()
    if os.path.isabs(raw):
        target = os.path.abspath(raw)
    else:
        target = os.path.abspath(os.path.join(KIT, raw))
    kit_norm = os.path.normcase(os.path.abspath(KIT))
    target_norm = os.path.normcase(target)
    if target_norm != kit_norm and not target_norm.startswith(kit_norm + os.sep):
        raise ValueError("path must stay inside the kit folder")
    if os.path.splitext(target)[1].lower() not in allowed_exts:
        raise ValueError(f"file must end with {' or '.join(allowed_exts)}")
    if must_exist and not os.path.isfile(target):
        raise ValueError(f"file not found: {rel_or_name}")
    return target


def _run_py(script_name, args, timeout=900):
    """Run one of the kit's scripts with sys.executable, capturing output."""
    cmd = [sys.executable, os.path.join(SCRIPTS, f"{script_name}.py")] + list(args)
    proc = subprocess.run(cmd, cwd=KIT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    output = (proc.stdout or "").strip()
    err = (proc.stderr or "").strip()
    combined = "\n".join(part for part in (output, err) if part)
    return proc.returncode, combined


def _api(method, path):
    try:
        status, raw = scrape.req(method, path)
        return status, raw
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", "replace")[:300]
        raise RuntimeError(f"Engine returned HTTP {e.code}: {msg}") from e
    except OSError as e:
        raise RuntimeError(
            f"Could not reach engine at {scrape.BASE} ({e}). Start it first with engine_start."
        ) from e


def tool_engine_status(_args):
    code, out = _run_py("engine", ["status"], timeout=30)
    return {"running": code == 0, "base_url": scrape.BASE, "output": out}


def tool_engine_start(_args):
    code, out = _run_py("engine", ["start"], timeout=120)
    if code != 0:
        raise RuntimeError(out or "Failed to start engine")
    return {"running": True, "base_url": scrape.BASE, "output": out}


def tool_list_locations(args):
    _, raw = _api("GET", "/api/v1/locations")
    data = json.loads(raw)
    cont = (args.get("continent") or "").strip()
    if cont:
        cont_low = cont.lower()
        countries = [c for c in data.get("countries", []) if c.get("continent", "").lower() == cont_low]
        continents = [c for c in data.get("continents", []) if c.get("name", "").lower() == cont_low]
        return {"continents": continents, "countries": countries}
    return data


def tool_search_cities(args):
    qs = []
    if args.get("query"):
        qs.append(("q", str(args["query"])[:100]))
    if args.get("country"):
        qs.append(("country", str(args["country"])[:200]))
    if args.get("continent"):
        qs.append(("continent", str(args["continent"])[:60]))
    if args.get("limit") is not None:
        limit = max(1, min(int(args["limit"]), 100))
        qs.append(("limit", str(limit)))
    if args.get("spread"):
        qs.append(("spread", "1"))
    path = "/api/v1/cities" + ("?" + urllib.parse.urlencode(qs) if qs else "")
    _, raw = _api("GET", path)
    return {"cities": json.loads(raw)}


def tool_scrape_leads(args):
    keyword = (args.get("keyword") or "").strip()
    if not keyword:
        raise ValueError("keyword is required (e.g. 'dentists in Vienna')")
    cli = [keyword]
    if args.get("city"):
        cli += ["--city", str(args["city"]).strip()]
    elif args.get("lat") is not None and args.get("lon") is not None:
        cli += [str(args["lat"]), str(args["lon"])]
    if args.get("depth") is not None:
        cli += ["--depth", str(int(args["depth"]))]
    if args.get("grid") is not None:
        cli += ["--grid", str(int(args["grid"]))]
    if args.get("deep_scan"):
        cli.append("--deep-scan")
    if args.get("has_contact", True):
        cli.append("--has-contact")
    if args.get("has_phone"):
        cli.append("--has-phone")
    if args.get("has_email"):
        cli.append("--has-email")
    if args.get("no_website"):
        cli.append("--no-website")
    if args.get("no_email"):
        cli.append("--no-email")
    if args.get("no_socials"):
        cli.append("--no-socials")
    if args.get("tech"):
        cli.append("--tech")
    if args.get("verify_emails"):
        cli.append("--verify-emails")
    if args.get("browser_sites"):
        cli.append("--browser-sites")
    if args.get("reviews") is not None:
        cli += ["--reviews", str(int(args["reviews"]))]
    if args.get("min_rating") is not None:
        cli += ["--min-rating", str(float(args["min_rating"]))]
    if args.get("min_reviews") is not None:
        cli += ["--min-reviews", str(int(args["min_reviews"]))]
    if args.get("lang"):
        cli += ["--lang", str(args["lang"]).strip()]
    if args.get("country"):
        cli += ["--country", str(args["country"]).strip()]
    if args.get("limit") is not None:
        cli += ["--limit", str(int(args["limit"]))]
    if args.get("max_time") is not None:
        cli += ["--max-time", str(int(args["max_time"]))]
    if args.get("out"):
        cli += ["--out", _safe_kit_path(args["out"])]

    timeout = max(120, int(args.get("max_time") or 600) + 180)
    code, out = _run_py("scrape", cli, timeout=timeout)
    if code != 0:
        raise RuntimeError(out or f"scrape.py exited with code {code}")
    return {"output": out}


def tool_list_jobs(_args):
    _, raw = _api("GET", "/api/v1/jobs")
    jobs = json.loads(raw) or []
    summary = []
    for j in jobs:
        p = j.get("Progress") or {}
        summary.append({
            "id": j.get("ID"),
            "name": j.get("Name"),
            "status": j.get("Status"),
            "date": j.get("Date"),
            "places": p.get("places", 0),
            "stage": p.get("stage", ""),
            "percent": p.get("percent", 0),
        })
    return {"count": len(summary), "jobs": summary}


def tool_cancel_jobs(args):
    status = (args.get("status") or "pending").strip().lower()
    if status not in ("pending", "active"):
        raise ValueError("status must be 'pending' or 'active'")
    _, raw = _api("DELETE", f"/api/v1/jobs?status={status}")
    return json.loads(raw)


def tool_download_all_csv(args):
    fmt = (args.get("format") or "leads").strip().lower()
    if fmt not in ("leads", "csv"):
        raise ValueError("format must be 'leads' or 'csv'")
    has_contact = bool(args.get("has_contact", True))
    qs = [f"format={fmt}"]
    if has_contact:
        qs.append("has_contact=1")
    _, raw = _api("GET", "/api/v1/jobs/download?" + "&".join(qs))
    default_name = "all-leads.csv" if fmt == "leads" else "all-results.csv"
    out_path = _safe_kit_path(args.get("out") or default_name, allowed_exts=(".csv",))
    with open(out_path, "wb") as f:
        f.write(raw)
    row_count = max(0, sum(1 for _ in csv.reader(io.StringIO(raw.decode("utf-8", "replace")))) - 1)
    return {"saved": out_path, "rows": row_count, "format": fmt, "has_contact": has_contact}


def tool_filter_leads(args):
    src = _safe_kit_path(args.get("file"), must_exist=True)
    cli = [src]
    if args.get("has_contact"):
        cli.append("--has-contact")
    if args.get("has_phone"):
        cli.append("--has-phone")
    if args.get("has_email"):
        cli.append("--has-email")
    if args.get("no_website"):
        cli.append("--no-website")
    if args.get("min_rating") is not None:
        cli += ["--min-rating", str(float(args["min_rating"]))]
    if args.get("min_reviews") is not None:
        cli += ["--min-reviews", str(int(args["min_reviews"]))]
    if args.get("sort"):
        cli += ["--sort", str(args["sort"])]
    if args.get("limit") is not None:
        cli += ["--limit", str(int(args["limit"]))]
    if args.get("out"):
        cli += ["--out", _safe_kit_path(args["out"], allowed_exts=(".csv",))]
    code, out = _run_py("leads", cli, timeout=60)
    if code != 0:
        raise RuntimeError(out or f"leads.py exited with code {code}")
    return {"output": out}


TOOLS = [
    {
        "name": "engine_status",
        "description": "Check if the local Google Maps Scraper Kit engine is running and which browser it uses.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "engine_start",
        "description": "Start the local Google Maps Scraper Kit engine on localhost.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "list_locations",
        "description": "List available continents and countries with city counts (246 GeoNames country codes).",
        "inputSchema": {
            "type": "object",
            "properties": {"continent": {"type": "string", "description": "Optional continent name filter (e.g. Europe)"}},
        },
    },
    {
        "name": "search_cities",
        "description": "Search cities by city name, country name, ISO code, or continent, with optional country/continent scoping.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "City, country name, ISO code, or continent"},
                "country": {"type": "string", "description": "Optional comma-separated 2-letter ISO codes (e.g. AT,DE)"},
                "continent": {"type": "string", "description": "Optional continent name (e.g. Europe)"},
                "limit": {"type": "integer", "description": "Max results (1-100, default 20)"},
                "spread": {"type": "boolean", "description": "Spread results round-robin across countries"},
            },
        },
    },
    {
        "name": "scrape_leads",
        "description": "Scrape Google Maps business listings, extract emails and social links, and save to CSV/JSON inside the kit folder. Never returns raw scraped rows.",
        "inputSchema": {
            "type": "object",
            "required": ["keyword"],
            "properties": {
                "keyword": {"type": "string", "description": "Search query, e.g. 'dentists in Vienna'"},
                "city": {"type": "string", "description": "City/place to geocode, e.g. 'Vienna, Austria'"},
                "lat": {"type": "number", "description": "Optional latitude (if city omitted)"},
                "lon": {"type": "number", "description": "Optional longitude (if city omitted)"},
                "depth": {"type": "integer", "description": "Result batches (~20 places each, default 5)"},
                "grid": {"type": "integer", "description": "Split city into NxN tiles (1-10) to bypass ~120 cap"},
                "deep_scan": {"type": "boolean", "description": "Adaptive sub-tile scan for dense cities"},
                "has_contact": {"type": "boolean", "description": "Keep rows with phone, email, or both regardless of website (default true)"},
                "has_phone": {"type": "boolean", "description": "Require phone number"},
                "has_email": {"type": "boolean", "description": "Require email address"},
                "no_website": {"type": "boolean", "description": "Keep only businesses without a website"},
                "no_email": {"type": "boolean", "description": "Skip website email crawling"},
                "no_socials": {"type": "boolean", "description": "Skip social profile extraction"},
                "tech": {"type": "boolean", "description": "Detect Meta/Google/TikTok ad pixels and rank by intent_score"},
                "verify_emails": {"type": "boolean", "description": "Verify email domains via DNS MX"},
                "browser_sites": {"type": "boolean", "description": "Playwright fallback for JS-heavy websites"},
                "reviews": {"type": "integer", "description": "Reviews per place (0-5)"},
                "min_rating": {"type": "number", "description": "Minimum star rating"},
                "min_reviews": {"type": "integer", "description": "Minimum review count"},
                "lang": {"type": "string", "description": "2-letter language code (default en)"},
                "country": {"type": "string", "description": "2-letter Google ranking country code"},
                "limit": {"type": "integer", "description": "Max kept rows"},
                "max_time": {"type": "integer", "description": "Engine time limit in seconds"},
                "out": {"type": "string", "description": "Output filename inside kit folder (.csv or .json)"},
            },
        },
    },
    {
        "name": "list_jobs",
        "description": "List engine jobs with status and place counts.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "cancel_jobs",
        "description": "Bulk-cancel pending (waiting) or active (pending + working) jobs. Completed jobs are kept.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "status": {"type": "string", "enum": ["pending", "active"], "description": "Default: pending"},
            },
        },
    },
    {
        "name": "download_all_csv",
        "description": "Merge all jobs' stored CSVs into one deduplicated CSV file inside the kit folder.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "format": {"type": "string", "enum": ["leads", "csv"], "description": "Default: leads"},
                "has_contact": {"type": "boolean", "description": "Keep only rows with phone or real email (default true)"},
                "out": {"type": "string", "description": "Output .csv path inside kit folder (default all-leads.csv)"},
            },
        },
    },
    {
        "name": "filter_leads",
        "description": "Filter and sort an existing saved CSV/JSON file inside the kit folder without re-scraping.",
        "inputSchema": {
            "type": "object",
            "required": ["file"],
            "properties": {
                "file": {"type": "string", "description": "Saved .csv or .json file inside kit folder"},
                "has_contact": {"type": "boolean", "description": "Keep rows with phone, email, or both"},
                "has_phone": {"type": "boolean"},
                "has_email": {"type": "boolean"},
                "no_website": {"type": "boolean"},
                "min_rating": {"type": "number"},
                "min_reviews": {"type": "integer"},
                "sort": {"type": "string", "enum": ["rating", "reviews"]},
                "limit": {"type": "integer"},
                "out": {"type": "string", "description": "Output .csv path inside kit folder"},
            },
        },
    },
]

HANDLERS = {
    "engine_status": tool_engine_status,
    "engine_start": tool_engine_start,
    "list_locations": tool_list_locations,
    "search_cities": tool_search_cities,
    "scrape_leads": tool_scrape_leads,
    "list_jobs": tool_list_jobs,
    "cancel_jobs": tool_cancel_jobs,
    "download_all_csv": tool_download_all_csv,
    "filter_leads": tool_filter_leads,
}


def handle_request(msg):
    """Process one parsed JSON-RPC 2.0 request dict; returns response dict or None for notifications."""
    if not isinstance(msg, dict):
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}}
    req_id = msg.get("id")
    method = msg.get("method")
    params = msg.get("params") or {}
    is_notification = "id" not in msg

    if method == "notifications/initialized" or is_notification:
        return None
    if method == "initialize":
        proto = params.get("protocolVersion") if isinstance(params, dict) else None
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": proto or DEFAULT_PROTOCOL,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name") if isinstance(params, dict) else None
        args = params.get("arguments") or {}
        handler = HANDLERS.get(name)
        if not handler:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": f"Unknown tool: {name}"}}
        if not isinstance(args, dict):
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": "arguments must be an object"}}
        try:
            result = handler(args)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}],
                    "isError": False,
                },
            }
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": str(e)}],
                    "isError": True,
                },
            }
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main():
    stdin = sys.stdin.buffer
    stdout = sys.stdout.buffer
    for raw_line in stdin:
        line = raw_line.decode("utf-8", "replace").strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        else:
            resp = handle_request(msg)
        if resp is not None:
            stdout.write((json.dumps(resp, ensure_ascii=False) + "\n").encode("utf-8"))
            stdout.flush()


if __name__ == "__main__":
    main()
