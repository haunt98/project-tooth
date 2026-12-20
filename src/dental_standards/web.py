from __future__ import annotations

import argparse
import base64
import binascii
import hmac
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import time
import uuid
from collections import deque
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from .cli import analyze, build_parser, to_jsonable

STATIC_INDEX = Path(__file__).resolve().parent / "static" / "index.html"
CASE_PATTERN = re.compile(r"^(?P<case>R\d+-\d+)\s*,\s*(?P<side>[AB])_UpperJaw\.stl$", re.IGNORECASE)
SESSION_PATTERN = re.compile(r"^[0-9a-f]{32}$")
MAX_UPLOAD_BYTES = 300 * 1024 * 1024
MAX_JSON_BYTES = 1024 * 1024
DEFAULT_CASE_DIRS = ("stl", "data")
SESSION_TTL_SECONDS = 30 * 60
DEFAULT_RATE_LIMIT_REQUESTS = 60
DEFAULT_RATE_LIMIT_WINDOW_SECONDS = 60.0
DEFAULT_MAX_CONCURRENT_ANALYSES = 2
BROWSER_REALM = 'Basic realm="dental-standards", charset="UTF-8"'


class _RateLimiter:
    def __init__(self, limit: int, window_seconds: float) -> None:
        self.limit = limit
        self.window_seconds = window_seconds
        self._events: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            events = self._events.setdefault(key, deque())
            while events and events[0] <= cutoff:
                events.popleft()
            if len(events) >= self.limit:
                return False
            events.append(now)
            if len(self._events) > 10_000:
                self._events = {
                    item_key: item_events
                    for item_key, item_events in self._events.items()
                    if item_events and item_events[-1] > cutoff
                }
            return True


def _parse_basic_auth(header: str | None) -> tuple[str, str] | None:
    if not header or not header.startswith("Basic "):
        return None
    try:
        decoded = base64.b64decode(header[6:].strip(), validate=True).decode("utf-8")
    except (binascii.Error, UnicodeDecodeError):
        return None
    username, separator, password = decoded.partition(":")
    if not separator:
        return None
    return username, password


def list_cases(directories: list[Path]) -> list[dict[str, str]]:
    cases: dict[str, dict[str, str]] = {}
    for directory in directories:
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("*.stl")):
            match = CASE_PATTERN.match(path.name)
            if match is None:
                continue
            case_id = match.group("case").upper()
            side = match.group("side").upper()
            cases.setdefault(case_id, {}).setdefault(side, str(path))
    result = []
    for case_id in sorted(cases):
        entry = cases[case_id]
        if "A" in entry and "B" in entry:
            result.append({"id": case_id, "before": entry["B"], "after": entry["A"]})
    return result


def build_args(options: dict[str, Any], before: Path, after: Path) -> argparse.Namespace:
    parser = build_parser()
    argv = ["--before", str(before), "--after", str(after)]
    text_options = {
        "incisal_axis": "--incisal-axis",
        "labial_axis": "--labial-axis",
    }
    number_options = {
        "roi_radius_mm": "--roi-radius-mm",
        "detail_radius_mm": "--detail-radius-mm",
        "prepared_threshold_mm": "--prepared-threshold-mm",
    }
    for key, flag in text_options.items():
        value = options.get(key)
        if value:
            argv.extend([flag, str(value)])
    for key, flag in number_options.items():
        value = options.get(key)
        if value is not None and value != "":
            argv.extend([flag, str(float(value))])
    return parser.parse_args(argv)


def make_handler(
    case_directories: list[Path],
    upload_root: Path,
    max_upload_bytes: int = MAX_UPLOAD_BYTES,
    auth: tuple[str, str] | None = None,
    rate_limit_requests: int = DEFAULT_RATE_LIMIT_REQUESTS,
    rate_limit_window_seconds: float = DEFAULT_RATE_LIMIT_WINDOW_SECONDS,
    max_concurrent_analyses: int = DEFAULT_MAX_CONCURRENT_ANALYSES,
) -> type[BaseHTTPRequestHandler]:
    limiter = _RateLimiter(rate_limit_requests, rate_limit_window_seconds)
    analysis_slots = threading.BoundedSemaphore(max_concurrent_analyses)

    class Handler(BaseHTTPRequestHandler):
        server_version = "dental-standards-web"

        def log_message(self, format: str, *args: Any) -> None:
            message = format % args
            sys.stderr.write(f"{self.address_string()} {message}\n")

        def _send_json(
            self,
            payload: Any,
            status: int = HTTPStatus.OK,
            headers: dict[str, str] | None = None,
        ) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            for name, value in (headers or {}).items():
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(body)

        def _send_error_json(
            self,
            message: str,
            status: int,
            headers: dict[str, str] | None = None,
        ) -> None:
            self._send_json({"error": message}, status, headers)

        def _client_ip(self) -> str:
            forwarded_for = self.headers.get("X-Forwarded-For", "")
            if forwarded_for:
                return forwarded_for.split(",")[-1].strip()
            return self.client_address[0]

        def _is_authorized(self) -> bool:
            if auth is None:
                return True
            credentials = _parse_basic_auth(self.headers.get("Authorization"))
            if credentials is None:
                return False
            username, password = credentials
            expected_username, expected_password = auth
            username_ok = hmac.compare_digest(username.encode("utf-8"), expected_username.encode("utf-8"))
            password_ok = hmac.compare_digest(password.encode("utf-8"), expected_password.encode("utf-8"))
            return username_ok and password_ok

        def _guard(self, *, is_health: bool = False) -> bool:
            if not limiter.allow(self._client_ip()):
                self.close_connection = True
                self._send_error_json(
                    "Quá nhiều yêu cầu, vui lòng thử lại sau.",
                    HTTPStatus.TOO_MANY_REQUESTS,
                    {"Retry-After": str(max(1, int(rate_limit_window_seconds)))},
                )
                return False
            if is_health or self._is_authorized():
                return True
            self.close_connection = True
            self._send_error_json(
                "Cần đăng nhập.",
                HTTPStatus.UNAUTHORIZED,
                {"WWW-Authenticate": BROWSER_REALM},
            )
            return False

        def _cleanup_stale_sessions(self) -> None:
            cutoff = time.time() - SESSION_TTL_SECONDS
            for entry in upload_root.iterdir():
                try:
                    if entry.is_dir() and entry.stat().st_mtime < cutoff:
                        shutil.rmtree(entry, ignore_errors=True)
                except OSError:
                    continue

        def _send_static(self, path: Path, content_type: str) -> None:
            if not path.is_file():
                self._send_error_json("Không tìm thấy trang.", HTTPStatus.NOT_FOUND)
                return
            body = path.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if not self._guard(is_health=parsed.path == "/health"):
                return
            if parsed.path in ("/", "/index.html"):
                self._send_static(STATIC_INDEX, "text/html; charset=utf-8")
                return
            if parsed.path == "/health":
                self._send_json({"status": "ok"})
                return
            if parsed.path == "/favicon.ico":
                self.send_response(HTTPStatus.NO_CONTENT)
                self.end_headers()
                return
            if parsed.path == "/api/cases":
                self._send_json({"cases": list_cases(case_directories)})
                return
            self._send_error_json("Không tìm thấy đường dẫn.", HTTPStatus.NOT_FOUND)

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            query = parse_qs(parsed.query)
            if not self._guard():
                return
            try:
                if parsed.path == "/api/upload":
                    self._handle_upload(query)
                elif parsed.path == "/api/analyze":
                    self._handle_analyze()
                else:
                    self._send_error_json("Không tìm thấy đường dẫn.", HTTPStatus.NOT_FOUND)
            except (ValueError, TypeError) as error:
                self._send_error_json(str(error), HTTPStatus.BAD_REQUEST)
            except SystemExit:
                self._send_error_json(
                    "Tùy chọn không hợp lệ (kiểm tra trục hoặc bán kính).", HTTPStatus.BAD_REQUEST
                )
            except Exception as error:  # pragma: no cover - unexpected failure path
                self._send_error_json(f"Lỗi máy chủ: {error}", HTTPStatus.INTERNAL_SERVER_ERROR)

        def _handle_upload(self, query: dict[str, list[str]]) -> None:
            role = query.get("role", [""])[0]
            if role not in ("before", "after"):
                raise ValueError("role phải là before hoặc after")
            session = query.get("session", [""])[0] or uuid.uuid4().hex
            if SESSION_PATTERN.match(session) is None:
                raise ValueError("session không hợp lệ")
            content_length = int(self.headers.get("Content-Length", "0"))
            if content_length <= 0:
                raise ValueError("file rỗng")
            if content_length > max_upload_bytes:
                raise ValueError("file quá lớn")
            self._cleanup_stale_sessions()
            directory = upload_root / session
            directory.mkdir(parents=True, exist_ok=True)
            target = directory / f"{role}.stl"
            remaining = content_length
            with target.open("wb") as handle:
                while remaining > 0:
                    chunk = self.rfile.read(min(1 << 20, remaining))
                    if not chunk:
                        break
                    handle.write(chunk)
                    remaining -= len(chunk)
            self._send_json({"session": session, "role": role, "bytes": int(target.stat().st_size)})

        def _read_json(self) -> dict[str, Any]:
            content_length = int(self.headers.get("Content-Length", "0"))
            if content_length <= 0:
                raise ValueError("request rỗng")
            if content_length > MAX_JSON_BYTES:
                raise ValueError("request quá lớn")
            raw = self.rfile.read(content_length)
            try:
                payload = json.loads(raw.decode("utf-8"))
            except json.JSONDecodeError as error:
                raise ValueError("JSON không hợp lệ") from error
            if not isinstance(payload, dict):
                raise TypeError("JSON phải là object")
            return payload

        def _handle_analyze(self) -> None:
            if not analysis_slots.acquire(blocking=False):
                self._send_error_json(
                    "Máy chủ đang bận phân tích, vui lòng thử lại sau.",
                    HTTPStatus.TOO_MANY_REQUESTS,
                    {"Retry-After": "5"},
                )
                return
            try:
                payload = self._read_json()
                options = payload.get("options") or {}
                if not isinstance(options, dict):
                    raise TypeError("options phải là object")
                case_id = payload.get("case")
                session = payload.get("session")
                cleanup: Path | None = None
                if case_id:
                    cases = list_cases(case_directories)
                    match = next((case for case in cases if case["id"] == str(case_id)), None)
                    if match is None:
                        raise ValueError(f"Không tìm thấy ca {case_id}")
                    before, after = Path(match["before"]), Path(match["after"])
                elif session:
                    if SESSION_PATTERN.match(str(session)) is None:
                        raise ValueError("session không hợp lệ")
                    directory = upload_root / str(session)
                    before, after = directory / "before.stl", directory / "after.stl"
                    if not before.is_file() or not after.is_file():
                        raise ValueError("Chưa tải đủ 2 file STL")
                    cleanup = directory
                else:
                    raise ValueError("Thiếu thông tin ca hoặc file tải lên")
                args = build_args(options, before, after)
                report = analyze(args)
                if cleanup is not None:
                    shutil.rmtree(cleanup, ignore_errors=True)
                    report["inputs"] = {
                        "before": "before.stl (tải lên)",
                        "after": "after.stl (tải lên)",
                    }
                self._send_json(to_jsonable(report))
            finally:
                analysis_slots.release()

    return Handler


def build_web_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dental-web",
        description="Mở website chấm điểm cùi răng và lời khuyên.",
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument(
        "--cases-dir",
        action="append",
        dest="cases_dirs",
        default=None,
        help="Thư mục chứa cặp STL; có thể lặp lại (mặc định: stl, data).",
    )
    parser.add_argument(
        "--auth-user",
        default=os.environ.get("DENTAL_WEB_USER", ""),
        help="Tên đăng nhập Basic Auth (mặc định lấy từ DENTAL_WEB_USER).",
    )
    parser.add_argument(
        "--auth-password",
        default=os.environ.get("DENTAL_WEB_PASSWORD", ""),
        help="Mật khẩu Basic Auth (mặc định lấy từ DENTAL_WEB_PASSWORD).",
    )
    parser.add_argument(
        "--rate-limit",
        type=int,
        default=DEFAULT_RATE_LIMIT_REQUESTS,
        help="Số yêu cầu tối đa mỗi IP mỗi phút.",
    )
    parser.add_argument(
        "--max-concurrent-analyses",
        type=int,
        default=DEFAULT_MAX_CONCURRENT_ANALYSES,
        help="Số lượt phân tích chạy đồng thời tối đa.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_web_parser()
    args = parser.parse_args(argv)
    if bool(args.auth_user) != bool(args.auth_password):
        parser.error("cần đặt cả --auth-user và --auth-password")
    if args.rate_limit <= 0:
        parser.error("--rate-limit phải lớn hơn 0")
    if args.max_concurrent_analyses <= 0:
        parser.error("--max-concurrent-analyses phải lớn hơn 0")
    auth = (args.auth_user, args.auth_password) if args.auth_user else None
    case_dirs = [Path(item) for item in (args.cases_dirs or DEFAULT_CASE_DIRS)]
    upload_root = Path(tempfile.mkdtemp(prefix="dental-standards-web-"))
    handler = make_handler(
        case_dirs,
        upload_root,
        auth=auth,
        rate_limit_requests=args.rate_limit,
        max_concurrent_analyses=args.max_concurrent_analyses,
    )
    server = ThreadingHTTPServer((args.host, args.port), handler)
    cases = list_cases(case_dirs)
    print(f"Mở trình duyệt: http://{args.host}:{args.port}")
    if auth is None:
        print("Cảnh báo: Basic Auth đang tắt (đặt DENTAL_WEB_USER và DENTAL_WEB_PASSWORD để bật).")
    else:
        print(f"Basic Auth đã bật cho tài khoản: {auth[0]}")
    print("Ca có sẵn:", ", ".join(case["id"] for case in cases) or "không có")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        shutil.rmtree(upload_root, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
