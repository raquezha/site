"""Controlled HTTP fixtures for integrity, negative routes and retries."""
import contextlib
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import io
from pathlib import Path
from threading import Thread
import unittest

spec = importlib.util.spec_from_file_location("verify_live", Path(__file__).with_name("verify-live-release.py"))
live = importlib.util.module_from_spec(spec)
spec.loader.exec_module(live)


class VerificationTests(unittest.TestCase):
    def setUp(self):
        self.responses = {}
        self.entries = []
        for name in sorted(live.REQUIRED | {"writing/article/index.html", "images/a b.svg"}):
            data = name.encode()
            self.entries.append({"file": name, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()})
            self.responses[live.public_path(name)] = (200, data)
        self.m = {"version": 1, "entries": self.entries, "draft_paths": ["/writing/private-draft/"]}
        responses = self.responses

        class Fixture(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                status, data = responses.get(self.path, (404, b"missing"))
                self.send_response(status)
                if status == 302:
                    self.send_header("Location", "/")
                self.end_headers()
                self.wfile.write(data)

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Fixture)
        self.thread = Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def run_verify(self, delays=(), sleeper=lambda _: None):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            result = live.verify(self.base, self.m, delays=delays, timeout=2, sleeper=sleeper)
        return result, stdout.getvalue()

    def test_exact_success(self):
        result, output = self.run_verify()
        self.assertTrue(result)
        self.assertIn("2 negative route probes", output)

    def test_missing_mismatch_redirect_and_draft_leak(self):
        self.responses["/site.css"] = (404, b"missing")
        self.responses["/rss.xml"] = (200, b"bad")
        self.responses["/writing/article/"] = (302, b"redirect")
        self.responses["/writing/private-draft/"] = (200, b"leaked")
        result, output = self.run_verify(delays=(0,))
        self.assertFalse(result)
        self.assertIn("/site.css: expected HTTP 200, got 404", output)
        self.assertIn("/rss.xml: response bytes differ", output)
        self.assertIn("/writing/article/: expected HTTP 200, got 302", output)
        self.assertIn("draft probe 1: expected HTTP 404, got 200", output)
        self.assertNotIn("private-draft", output)
        self.assertIn("attempt 2", output)

    def test_retry_and_unknown_route_failure(self):
        previous = self.responses["/"]
        self.responses["/"] = (200, b"stale")
        calls = []
        def recover(delay):
            calls.append(delay)
            self.responses["/"] = previous
        self.assertTrue(self.run_verify(delays=(1,), sleeper=recover)[0])
        self.assertEqual(calls, [1])
        unknown = live.probes(self.m)[-1][0]
        self.responses[unknown] = (302, b"redirect")
        result, output = self.run_verify()
        self.assertFalse(result)
        self.assertIn("unknown route probe: expected HTTP 404, got 302", output)

    def test_invalid_path_and_missing_required_file(self):
        for path in ["/root", "../x", "a//b", "a/./b", "a/../b", "", "a\\b"]:
            with self.subTest(path=path), self.assertRaises(ValueError):
                live.public_path(path)
        self.m["entries"] = [e for e in self.entries if e["file"] != "rss.xml"]
        with self.assertRaises(ValueError):
            live.probes(self.m)


if __name__ == "__main__":
    unittest.main()
