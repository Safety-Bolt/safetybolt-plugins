import gzip
import json
from contextlib import chdir
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import tempfile
from threading import Thread
import unittest
from unittest.mock import patch
from uuid import uuid4
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugins/safetybolt/skills/safetybolt-download/scripts"))
import download


class DownloadTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.enterContext(chdir(self.temp.name))
        self.enterContext(patch.object(tempfile, "tempdir", self.temp.name))
        self.ticket = str(uuid4())
        self.challenge = download.prepare()["challenge"]
        self.selection = {"tenantId": "demo", "deviceIds": ["001", "empty"], "series": ["force", "gamma"],
                          "from": "2026-01-01T00:00:00Z", "to": "2026-01-02T00:00:00Z"}
        self.header = dict(version=1, exportId=self.ticket, selection=self.selection, coverage="retained-database-only")
        self.row = dict(sampleId="abc", deviceId="001", sampleAt=self.selection["from"], eventId="event",
                        assetId="asset", values=dict(force=None, gamma={"frequencyHz": 33, "imaginary": 0, "real": 0.7}))

    def fetch(self, records, truncate=False):
        data = gzip.compress(b"".join(json.dumps(r).encode() + b"\n" for r in records))
        if truncate:
            data = data[:-6]
        challenge = self.challenge

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                if download.digest(self.headers["X-SafetyBolt-Verifier"]) != challenge:
                    self.send_error(403)
                    return
                self.send_response(200)
                self.send_header("Content-Type", "application/x-ndjson")
                self.send_header("Content-Encoding", "gzip")
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *args):
                pass

        with HTTPServer(("127.0.0.1", 0), Handler) as server:
            thread = Thread(target=server.handle_request, daemon=True)
            thread.start()
            with patch.object(download, "API", f"http://127.0.0.1:{server.server_port}"):
                return download.fetch(self.challenge, self.ticket)

    def test_parquet_and_proof_consumption(self):
        summary = self.fetch([self.header, self.row, dict(complete=True, observations=1)])
        self.assertFalse(download.key_path(self.challenge).exists())
        self.assertEqual(summary["emptyDevices"], 1)
        root = Path(summary["path"])
        manifest = json.loads((root / "manifest.json").read_text())
        self.assertEqual(manifest["byDevice"], {"001": 1, "empty": 0})
        self.assertEqual(manifest["units"]["force"], "N")
        self.assertEqual({p.name for p in root.iterdir()}, {"measurements.parquet", "manifest.json"})
        with download.duckdb.connect() as db:
            rows = db.execute("SELECT device_id, force, asset_id, gamma->>'real' FROM read_parquet(?)",
                              [str(root / "measurements.parquet")]).fetchall()
        self.assertEqual(rows, [("001", None, "asset", "0.7")])

    def test_empty(self):
        result = self.fetch([self.header, dict(complete=True, observations=0)])
        self.assertEqual(result["observations"], 0)

    def test_wrong_count(self):
        with self.assertRaises(ValueError):
            self.fetch([self.header, self.row, dict(complete=True, observations=2)])
        self.assertEqual([p.name for p in Path("safetybolt-data").iterdir()], [".gitignore"])

    def test_truncated_stream(self):
        with self.assertRaises(EOFError):
            self.fetch([self.header, self.row, dict(complete=True, observations=1)], truncate=True)
        self.assertFalse((Path("safetybolt-data") / self.ticket).exists())

    def test_missing_series_is_not_a_null_value(self):
        with self.assertRaises(ValueError):
            self.fetch([self.header, dict(self.row, values={"force": 5}), dict(complete=True, observations=1)])
        self.assertFalse((Path("safetybolt-data") / self.ticket).exists())

    def test_out_of_scope(self):
        with self.assertRaises(ValueError):
            self.fetch([self.header, dict(self.row, deviceId="other"), dict(complete=True, observations=1)])
        self.assertFalse((Path("safetybolt-data") / self.ticket).exists())
