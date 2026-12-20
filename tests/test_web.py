from __future__ import annotations

import base64
import json
import os
import threading
import time
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

from dental_standards.web import build_args, list_cases, make_handler


def request_json(url: str, data: bytes | None = None, headers: dict[str, str] | None = None):
    request = urllib.request.Request(url, data=data, headers=headers or {})
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read().decode("utf-8"))


def test_list_cases_pairs_matching_files(tmp_path: Path):
    (tmp_path / "R1-1,A_UpperJaw.stl").write_bytes(b"a")
    (tmp_path / "R1-1,B_UpperJaw.stl").write_bytes(b"b")
    (tmp_path / "R1-2, A_UpperJaw.stl").write_bytes(b"a")
    (tmp_path / "R1-2, B_UpperJaw.stl").write_bytes(b"b")
    (tmp_path / "R1-3,A_UpperJaw.stl").write_bytes(b"a")
    (tmp_path / "random.stl").write_bytes(b"x")
    cases = list_cases([tmp_path])
    assert [case["id"] for case in cases] == ["R1-1", "R1-2"]
    assert cases[0]["after"].endswith("R1-1,A_UpperJaw.stl")
    assert cases[0]["before"].endswith("R1-1,B_UpperJaw.stl")


def test_build_args_keeps_defaults_and_overrides_options(tmp_path: Path):
    before = tmp_path / "before.stl"
    after = tmp_path / "after.stl"
    args = build_args({}, before, after)
    assert args.roi_radius_mm == 3.5
    assert args.detail_radius_mm == 6.0
    assert args.prepared_threshold_mm == 0.3
    assert list(args.incisal_axis) == [0.0, 0.0, 1.0]

    args = build_args(
        {
            "incisal_axis": "0,0,-1",
            "labial_axis": "0,1,0",
            "roi_radius_mm": 4.5,
            "detail_radius_mm": 7.0,
            "prepared_threshold_mm": 0.4,
        },
        before,
        after,
    )
    assert list(args.incisal_axis) == [0.0, 0.0, -1.0]
    assert list(args.labial_axis) == [0.0, 1.0, 0.0]
    assert args.roi_radius_mm == 4.5
    assert args.detail_radius_mm == 7.0
    assert args.prepared_threshold_mm == 0.4

    with pytest.raises(SystemExit):
        build_args({"incisal_axis": "bad"}, before, after)


def test_web_server_serves_page_cases_and_errors(tmp_path: Path):
    cases_dir = tmp_path / "cases"
    cases_dir.mkdir()
    (cases_dir / "R1-1,A_UpperJaw.stl").write_bytes(b"a")
    (cases_dir / "R1-1,B_UpperJaw.stl").write_bytes(b"b")
    upload_root = tmp_path / "uploads"
    upload_root.mkdir()
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler([cases_dir], upload_root))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        with urllib.request.urlopen(base + "/", timeout=10) as response:
            page = response.read().decode("utf-8")
        assert "Chấm điểm cùi răng" in page

        status, payload = request_json(base + "/api/cases")
        assert status == 200
        assert [case["id"] for case in payload["cases"]] == ["R1-1"]

        status, payload = request_json(base + "/health")
        assert status == 200
        assert payload == {"status": "ok"}

        status, payload = request_json(
            base + "/api/upload?role=invalid", data=b"x", headers={"Content-Type": "text/plain"}
        )
        assert status == 400
        assert "role" in payload["error"]

        status, payload = request_json(
            base + "/api/upload?role=before",
            data=b"dummy-stl",
            headers={"Content-Type": "application/octet-stream"},
        )
        assert status == 200
        session = payload["session"]
        assert len(session) == 32
        assert (upload_root / session / "before.stl").read_bytes() == b"dummy-stl"

        status, payload = request_json(
            base + "/api/analyze",
            data=json.dumps({"session": session}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        assert status == 400
        assert "Chưa tải đủ" in payload["error"]

        status, payload = request_json(
            base + "/api/analyze",
            data=json.dumps({"session": session}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        assert status == 400

        status, payload = request_json(
            base + "/api/upload?role=after&session=" + session,
            data=b"dummy-after",
            headers={"Content-Type": "application/octet-stream"},
        )
        assert status == 200

        status, payload = request_json(
            base + "/api/analyze",
            data=json.dumps({"session": session, "options": {"incisal_axis": "bad"}}).encode(
                "utf-8"
            ),
            headers={"Content-Type": "application/json"},
        )
        assert status == 400
        assert "Tùy chọn" in payload["error"]

        status, payload = request_json(
            base + "/api/analyze",
            data=json.dumps({"case": "R1-9"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        assert status == 400
        assert "R1-9" in payload["error"]

        status, payload = request_json(
            base + "/api/analyze",
            data=json.dumps({}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        assert status == 400

        status, payload = request_json(
            base + "/api/analyze",
            data=b"not-json",
            headers={"Content-Type": "application/json"},
        )
        assert status == 400
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_web_basic_auth_protects_endpoints(tmp_path: Path):
    upload_root = tmp_path / "uploads"
    upload_root.mkdir()
    server = ThreadingHTTPServer(
        ("127.0.0.1", 0),
        make_handler([], upload_root, auth=("demo", "secret")),
    )
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    valid_header = "Basic " + base64.b64encode(b"demo:secret").decode("ascii")
    wrong_header = "Basic " + base64.b64encode(b"demo:wrong").decode("ascii")
    try:
        with urllib.request.urlopen(base + "/health", timeout=10) as response:
            assert response.status == 200

        status, payload = request_json(base + "/api/cases", headers={"Authorization": valid_header})
        assert status == 200
        assert payload == {"cases": []}

        status, payload = request_json(base + "/")
        assert status == 401
        assert payload == {"error": "Cần đăng nhập."}

        status, payload = request_json(base + "/api/cases", headers={"Authorization": wrong_header})
        assert status == 401

        status, payload = request_json(base + "/api/cases", headers={"Authorization": "Bearer x"})
        assert status == 401
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_web_rate_limit_rejects_excess_requests(tmp_path: Path):
    upload_root = tmp_path / "uploads"
    upload_root.mkdir()
    server = ThreadingHTTPServer(
        ("127.0.0.1", 0),
        make_handler([], upload_root, rate_limit_requests=2),
    )
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        status, _ = request_json(base + "/api/cases")
        assert status == 200
        status, _ = request_json(base + "/api/cases")
        assert status == 200
        status, payload = request_json(base + "/api/cases")
        assert status == 429
        assert "Quá nhiều" in payload["error"]
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_web_upload_removes_stale_sessions(tmp_path: Path):
    upload_root = tmp_path / "uploads"
    upload_root.mkdir()
    stale = upload_root / ("a" * 32)
    stale.mkdir()
    (stale / "before.stl").write_bytes(b"old")
    old_time = time.time() - 31 * 60
    stale.touch()
    os.utime(stale, (old_time, old_time))
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler([], upload_root))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        status, payload = request_json(
            base + "/api/upload?role=before",
            data=b"dummy",
            headers={"Content-Type": "application/octet-stream"},
        )
        assert status == 200
        assert not stale.exists()
        assert (upload_root / payload["session"] / "before.stl").read_bytes() == b"dummy"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
