#!/usr/bin/env python3
"""Offline tests for scripts/mcp_server.py (standard library only, no network).
Run: py scripts/test_mcp.py"""
import importlib.util
import io
import json
import os
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("mcp_server", os.path.join(HERE, "mcp_server.py"))
mcp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mcp)


class McpProtocol(unittest.TestCase):
    def test_initialize_and_tools_list(self):
        init = mcp.handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}})
        self.assertEqual(init["result"]["serverInfo"]["name"], "google-maps-scraper-kit")
        self.assertIsNone(mcp.handle_request({"jsonrpc": "2.0", "method": "notifications/initialized"}))
        tools = mcp.handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})["result"]["tools"]
        names = {t["name"] for t in tools}
        self.assertEqual(names, {
            "engine_status", "engine_start", "list_locations", "search_cities",
            "scrape_leads", "list_jobs", "cancel_jobs", "download_all_csv", "filter_leads",
        })

    def test_unknown_method_and_tool(self):
        err = mcp.handle_request({"jsonrpc": "2.0", "id": 3, "method": "bogus"})
        self.assertEqual(err["error"]["code"], -32601)
        bad_tool = mcp.handle_request({"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "nope"}})
        self.assertEqual(bad_tool["error"]["code"], -32602)


class McpSafetyAndTools(unittest.TestCase):
    def test_path_traversal_blocked(self):
        with self.assertRaises(ValueError):
            mcp._safe_kit_path("../outside.csv")
        with self.assertRaises(ValueError):
            mcp._safe_kit_path("secrets.txt")
        inside = mcp._safe_kit_path("out.csv")
        self.assertTrue(inside.endswith(os.path.join("google-maps-scraper-kit", "out.csv")))

    def test_list_locations_and_search_cities(self):
        sample_loc = json.dumps({
            "continents": [{"name": "Europe", "countries": 1, "cities": 2259}, {"name": "Asia", "countries": 1, "cities": 100}],
            "countries": [
                {"code": "AT", "name": "Austria", "continent": "Europe", "cities": 2259},
                {"code": "PK", "name": "Pakistan", "continent": "Asia", "cities": 100},
            ],
        }).encode()
        with mock.patch.object(mcp.scrape, "req", return_value=(200, sample_loc)):
            res = mcp.handle_request({
                "jsonrpc": "2.0", "id": 10, "method": "tools/call",
                "params": {"name": "list_locations", "arguments": {"continent": "Europe"}},
            })
        payload = json.loads(res["result"]["content"][0]["text"])
        self.assertEqual([c["code"] for c in payload["countries"]], ["AT"])

    def test_scrape_leads_defaults_has_contact(self):
        with mock.patch.object(mcp, "_run_py", return_value=(0, "saved -> leads.csv")) as run_mock:
            res = mcp.handle_request({
                "jsonrpc": "2.0", "id": 11, "method": "tools/call",
                "params": {"name": "scrape_leads", "arguments": {"keyword": "cafes in Vienna", "city": "Vienna, Austria", "out": "vienna.csv"}},
            })
        self.assertFalse(res["result"]["isError"])
        script, args = run_mock.call_args[0]
        self.assertEqual(script, "scrape")
        self.assertIn("--has-contact", args)
        self.assertIn("--city", args)

    def test_download_all_csv_writes_inside_kit(self):
        csv_bytes = b"title,phone,emails\nBiz 1,+1,\n"
        tmp_name = f"_mcp_test_{os.getpid()}.csv"
        expected_path = mcp._safe_kit_path(tmp_name)
        self.addCleanup(lambda: os.path.exists(expected_path) and os.remove(expected_path))
        with mock.patch.object(mcp.scrape, "req", return_value=(200, csv_bytes)):
            res = mcp.handle_request({
                "jsonrpc": "2.0", "id": 12, "method": "tools/call",
                "params": {"name": "download_all_csv", "arguments": {"out": tmp_name}},
            })
        self.assertFalse(res["result"]["isError"])
        payload = json.loads(res["result"]["content"][0]["text"])
        self.assertEqual(payload["rows"], 1)
        self.assertTrue(os.path.isfile(expected_path))


if __name__ == "__main__":
    unittest.main(verbosity=2)
