"""Local SafetyBolt export helper. Only public challenge, ticket and summary cross the agent boundary."""
from contextlib import chdir
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import sys
import tempfile
import time
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import UUID

import duckdb

API = "https://api.safety-bolt.com/api/v1/measurement-exports"
UNITS = {"temperature-internal": "Cel", "temperature-external": "Cel",
         "temperature-ambient": "Cel", "asr": "Ohm", "inductance": "H",
         "force": "N", "gamma": "1", "gamma-raw": "1"}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def digest(verifier):
    return hashlib.sha256(verifier.encode("ascii")).hexdigest()


def key_path(challenge):
    if not re.fullmatch("[a-f0-9]{64}", challenge):
        raise ValueError("Invalid challenge")
    return Path(tempfile.gettempdir()) / ("safetybolt-" + challenge + ".key")


def prepare():
    verifier = secrets.token_hex(32)
    challenge = digest(verifier)
    with open(key_path(challenge), "x", encoding="ascii", opener=private_file) as key:
        key.write(verifier)
    return {"challenge": challenge}


def private_file(path, flags):
    return os.open(path, flags, 0o600)


def redeem(challenge, export_id):
    key = key_path(challenge)
    if key.is_symlink() or time.time() - key.stat().st_mtime > 600:
        key.unlink()
        raise ValueError("Expired local proof")
    verifier = key.read_text(encoding="ascii")
    key.unlink()
    if digest(verifier) != challenge:
        raise ValueError("Wrong proof")
    request = Request(f"{API}/{export_id}/download", method="POST",
                      headers={"X-SafetyBolt-Verifier": verifier, "Accept-Encoding": "gzip"})
    return build_opener(NoRedirect).open(request, timeout=90)


def receive(response, export_id, raw):
    if response.status != 200 or response.headers.get_content_type() != "application/x-ndjson":
        raise ValueError("Unexpected response")
    # Reading to EOF verifies the gzip trailer and HTTP framing.
    stream = gzip.GzipFile(fileobj=response) if response.headers.get("Content-Encoding") == "gzip" else response
    header = json.loads(stream.readline())
    if (header["version"] != 1 or header["exportId"] != export_id
            or header["coverage"] != "retained-database-only"):
        raise ValueError("Unexpected export")
    count = 0
    previous = stream.readline()
    with raw.open("xb") as output:
        for line in stream:
            output.write(previous)
            count += 1
            previous = line
    if json.loads(previous) != {"complete": True, "observations": count}:
        raise ValueError("Incomplete download")
    return header, count


def convert(raw, parquet, selection, count):
    # Explicit types even for empty pages, all-null series and numeric-looking IDs.
    series = selection["series"]
    units = {name: UNITS[name] for name in series}
    fields = [f'''json_extract(json, '$.values."{name}"')::{"JSON" if name.startswith("gamma") else "DOUBLE"} AS "{name}"'''
              for name in units]
    # Missing series must fail the export. Explicit nulls carry meaning.
    present = " AND ".join(f"""json_exists(json, '$.values."{name}"')""" for name in units)
    # Paths are relative to a private staging directory.
    source = "read_ndjson_objects('rows.ndjson')" if count else "(SELECT NULL::JSON AS json WHERE false)"
    with duckdb.connect(config={"threads": 2, "memory_limit": "512MB"}) as db:
        db.execute("SET TimeZone='UTC'")
        db.execute(f"""
            COPY (SELECT json->>'deviceId' AS device_id, json->>'sampleId' AS sample_id,
                json->>'eventId' AS event_id, (json->>'sampleAt')::TIMESTAMPTZ AS sample_at,
                (json->>'observedAt')::TIMESTAMPTZ AS observed_at,
                (json->>'receivedAt')::TIMESTAMPTZ AS received_at,
                json->>'assetId' AS asset_id, json->>'installationId' AS installation_id,
                json->>'calibrationId' AS calibration_id, json->>'timeQuality' AS time_quality,
                json->>'status' AS status, {', '.join(fields)},
                json_merge_patch(json, '{{"values":null}}') AS context
                FROM {source} WHERE {present}) TO 'measurements.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)
        """)
        totals = db.execute("""
            SELECT device_id, count(*), count(sample_id), count(sample_at),
                min(sample_at) >= ?::TIMESTAMPTZ AND max(sample_at) < ?::TIMESTAMPTZ
            FROM 'measurements.parquet' GROUP BY device_id
        """, [selection["from"], selection["to"]]).fetchall()
    devices = dict.fromkeys(selection["deviceIds"], 0)
    for device, size, ids, times, within in totals:
        if device not in devices or ids != size or times != size or not within:
            raise ValueError("Unexpected observation")
        devices[device] = size
    if sum(devices.values()) != count:
        raise ValueError("Incorrect total")
    raw.unlink()
    with parquet.open("rb") as data:
        checksum = hashlib.file_digest(data, "sha256").hexdigest()
    return dict(units=units, observations=count, byDevice=devices, sha256=checksum)


def fetch(challenge, export_id):
    export_id = str(UUID(export_id))
    root = Path.cwd() / "safetybolt-data"
    root.mkdir(mode=0o700, exist_ok=True)
    if root.is_symlink() or root.resolve() != root:
        raise ValueError("Use a local directory")
    ignore = root / ".gitignore"
    if not ignore.exists():
        ignore.write_text("*\n", encoding="ascii")
    if ignore.is_symlink() or ignore.read_text(encoding="ascii") != "*\n":
        raise ValueError("Use a private output directory")
    target = root / export_id
    if target.exists():
        raise FileExistsError
    with tempfile.TemporaryDirectory(dir=root, prefix=".partial-") as folder:
        stage = Path(folder)
        raw = stage / "rows.ndjson"
        with redeem(challenge, export_id) as response:
            header, count = receive(response, export_id, raw)
        with chdir(stage):
            summary = convert(raw, stage / "measurements.parquet", header["selection"], count)
        (stage / "manifest.json").write_text(json.dumps(header | summary, indent=2), encoding="utf-8")
        stage.rename(target)
    return {"path": f"safetybolt-data/{export_id}", "observations": count,
            "emptyDevices": list(summary["byDevice"].values()).count(0), "coverage": header["coverage"]}


if __name__ == "__main__":
    try:
        match sys.argv[1:]:
            case ["prepare"]:
                print(json.dumps(prepare()))
            case ["fetch", challenge, export_id]:
                print(json.dumps(fetch(challenge, export_id)))
            case _:
                sys.exit("Use prepare or fetch CHALLENGE EXPORT_ID")
    except HTTPError as error:
        sys.exit(f"Export HTTP {error.code}. Check permissions and start a fresh export.")
    except Exception as error:
        # Library messages can include customer data or credential material.
        sys.exit(f"Export failed ({type(error).__name__}). Check storage and connectivity, then start over.")
