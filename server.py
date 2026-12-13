"""PrismPDF local web server and document processing API.

Serves the frontend static assets and exposes real document endpoints backed
by pdf_engine.WorkspaceStore. Zero external Python server packages required.
"""

from __future__ import annotations

import email.parser
import email.policy
import base64
import json
import mimetypes
import os
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from pdf_engine import (
    IntegrationRequiredError,
    ProcessingError,
    WorkspaceStore,
    detect_capabilities,
)


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
WORKSPACE_DIR = Path(os.environ.get("PRISMPDF_WORKSPACE", "/tmp/prismpdf_workspace"))
MAX_UPLOAD_BYTES = 100 * 1024 * 1024  # 100 MB

STORE = WorkspaceStore(WORKSPACE_DIR)


def parse_multipart_form(content_type: str, body: bytes) -> tuple[dict[str, str], list[tuple[str, bytes]]]:
    """Parse multipart/form-data fields and files using the Python stdlib."""
    if not content_type or "multipart/form-data" not in content_type.lower():
        raise ProcessingError("Expected multipart/form-data upload.")

    raw_msg = (
        f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode("utf-8")
        + body
    )
    msg = email.parser.BytesParser(policy=email.policy.default).parsebytes(raw_msg)
    if not msg.is_multipart():
        raise ProcessingError("Invalid multipart upload payload.")

    uploaded: list[tuple[str, bytes]] = []
    fields: dict[str, str] = {}
    for part in msg.iter_parts():
        filename = part.get_filename()
        if not filename:
            name = part.get_param("name", header="content-disposition")
            value = part.get_payload(decode=True)
            if name and value is not None:
                fields[name] = value.decode("utf-8", errors="replace")
            continue
        payload = part.get_payload(decode=True)
        if payload is None:
            continue
        uploaded.append((filename, payload))

    return fields, uploaded


def parse_multipart_files(content_type: str, body: bytes) -> list[tuple[str, bytes]]:
    """Compatibility helper for regular file uploads."""
    _, uploaded = parse_multipart_form(content_type, body)
    if not uploaded:
        raise ProcessingError("No files were included in the upload request.")
    return uploaded


class PrismHandler(BaseHTTPRequestHandler):
    """HTTP handler for static files and PrismPDF REST API."""

    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: Any) -> None:
        # Concise request logging
        sys.stderr.write(f"[PrismPDF] {self.address_string()} - {format % args}\n")

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_bytes(
        self,
        status: int,
        data: bytes,
        content_type: str,
        filename: str | None = None,
        inline: bool = False,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        if filename:
            disp = "inline" if inline else "attachment"
            self.send_header("Content-Disposition", f'{disp}; filename="{filename}"')
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def _read_body(self) -> bytes:
        length_header = self.headers.get("Content-Length")
        if not length_header:
            return b""
        try:
            length = int(length_header)
        except ValueError as exc:
            raise ProcessingError("Invalid Content-Length header.") from exc
        if length < 0 or length > MAX_UPLOAD_BYTES:
            raise ProcessingError("Upload exceeds the 100 MB limit.")
        return self.rfile.read(length)

    def _read_json(self) -> dict[str, Any]:
        raw = self._read_body()
        if not raw:
            return {}
        try:
            parsed = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ProcessingError("Invalid JSON request body.") from exc
        if not isinstance(parsed, dict):
            raise ProcessingError("JSON body must be an object.")
        return parsed

    def _handle_api_error(self, exc: Exception) -> None:
        if isinstance(exc, IntegrationRequiredError):
            self._send_json(
                HTTPStatus.NOT_IMPLEMENTED,
                {
                    "ok": False,
                    "status": "integration_required",
                    "tool": exc.tool,
                    "error": exc.message,
                    "missingDependency": exc.missing_dependency,
                    "integrationPoint": exc.integration_point,
                    "installHint": exc.install_hint,
                },
            )
            return
        if isinstance(exc, ProcessingError):
            self._send_json(
                HTTPStatus.BAD_REQUEST,
                {"ok": False, "status": "error", "error": str(exc)},
            )
            return
        self._send_json(
            HTTPStatus.INTERNAL_SERVER_ERROR,
            {"ok": False, "status": "error", "error": f"Server error: {exc}"},
        )

    def _serve_static(self, req_path: str) -> None:
        rel = "index.html" if req_path in {"", "/"} else req_path.lstrip("/")
        if rel.startswith("static/"):
            rel = rel[len("static/") :]
        target = (STATIC_DIR / rel).resolve()
        try:
            target.relative_to(STATIC_DIR.resolve())
        except ValueError:
            self._send_json(HTTPStatus.FORBIDDEN, {"ok": False, "error": "Forbidden"})
            return

        if not target.is_file():
            self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "Not found"})
            return

        ctype, _ = mimetypes.guess_type(str(target))
        if target.suffix == ".js":
            ctype = "application/javascript; charset=utf-8"
        elif target.suffix == ".css":
            ctype = "text/css; charset=utf-8"
        elif target.suffix == ".html":
            ctype = "text/html; charset=utf-8"
        self._send_bytes(
            HTTPStatus.OK,
            target.read_bytes(),
            ctype or "application/octet-stream",
        )

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/health":
            self._send_json(
                HTTPStatus.OK,
                {
                    "ok": True,
                    "service": "PrismPDF",
                    "capabilities": detect_capabilities(),
                    "fileCount": len(STORE.list_files()),
                },
            )
            return

        if path == "/api/files":
            self._send_json(HTTPStatus.OK, {"ok": True, "files": STORE.list_files()})
            return

        if path.startswith("/api/files/") and path.endswith("/download"):
            parts = path.strip("/").split("/")
            if len(parts) == 4:
                file_id = parts[2]
                qs = parse_qs(parsed.query)
                inline = qs.get("inline", ["0"])[0] == "1"
                try:
                    rec = STORE.get_file(file_id)
                    data = Path(rec.path).read_bytes()
                    self._send_bytes(
                        HTTPStatus.OK,
                        data,
                        rec.mime,
                        filename=rec.name,
                        inline=inline,
                    )
                except Exception as exc:
                    self._handle_api_error(exc)
                return

        if path.startswith("/api/"):
            self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "API route not found."})
            return

        self._serve_static(path)

    def do_DELETE(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        if path.startswith("/api/files/"):
            file_id = path.split("/")[-1]
            removed = STORE.delete_file(file_id)
            if not removed:
                self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "File not found."})
                return
            self._send_json(HTTPStatus.OK, {"ok": True, "deletedId": file_id})
            return
        self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "Not found."})

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        try:
            is_edit_endpoint = path in {"/api/tools/edit/inspect", "/api/tools/edit/apply"}
            is_multipart = "multipart/form-data" in self.headers.get("Content-Type", "").lower()
            if is_edit_endpoint and is_multipart:
                fields, files = parse_multipart_form(self.headers.get("Content-Type", ""), self._read_body())
                if not files:
                    raise ProcessingError("The PDF file was not included in this edit request.")
                payload = json.loads(fields.get("payload", "{}"))
                if not isinstance(payload, dict):
                    raise ProcessingError("Invalid edit request payload.")
                name, file_bytes = files[0]
                transient = STORE.register_bytes(name, file_bytes, source_tool="edit-upload")
                payload["fileId"] = transient.id
            elif path == "/api/files/upload":
                body = self._read_body()
                ctype = self.headers.get("Content-Type", "")
                items = parse_multipart_files(ctype, body)
                records = [
                    STORE.register_bytes(name, data, source_tool="upload").to_public_dict()
                    for name, data in items
                ]
                self._send_json(HTTPStatus.OK, {"ok": True, "files": records})
                return

            if not (is_edit_endpoint and is_multipart):
                payload = self._read_json()

            if path == "/api/sample":
                kind = str(payload.get("kind", "bio-pdf"))
                rec = STORE.create_sample_file(kind)
                self._send_json(HTTPStatus.OK, {"ok": True, "file": rec.to_public_dict()})
                return

            if path == "/api/tools/merge":
                file_ids = payload.get("fileIds") or []
                out_name = str(payload.get("outputName") or "Merged_Study_Pack.pdf")
                rec = STORE.merge_pdfs(list(file_ids), output_name=out_name)
                self._send_json(HTTPStatus.OK, {"ok": True, "file": rec.to_public_dict()})
                return

            if path == "/api/tools/compress":
                file_id = str(payload.get("fileId") or "")
                preset = str(payload.get("preset") or "ebook")
                result = STORE.compress_pdf(file_id, preset=preset)
                self._send_json(HTTPStatus.OK, {"ok": True, **result})
                return

            if path == "/api/tools/images-to-pdf":
                file_ids = payload.get("fileIds") or []
                page_size = str(payload.get("pageSize") or "a4")
                orientation = str(payload.get("orientation") or "auto")
                out_name = str(payload.get("outputName") or "Study_Images.pdf")
                rec = STORE.images_to_pdf(
                    list(file_ids),
                    page_size=page_size,
                    orientation=orientation,
                    output_name=out_name,
                )
                self._send_json(HTTPStatus.OK, {"ok": True, "file": rec.to_public_dict()})
                return

            if path == "/api/tools/pdf-to-images":
                file_id = str(payload.get("fileId") or "")
                fmt = str(payload.get("format") or "png")
                dpi = int(payload.get("dpi") or 150)
                pages = str(payload.get("pages") or "all")
                result = STORE.pdf_to_images(file_id, fmt=fmt, dpi=dpi, pages_spec=pages)
                self._send_json(HTTPStatus.OK, {"ok": True, **result})
                return

            if path == "/api/tools/edit/inspect":
                file_id = str(payload.get("fileId") or "")
                result = STORE.inspect_pdf_thumbnails(file_id)
                for page in result.get("pages", []):
                    preview = STORE.get_file(page.pop("previewFileId")).path
                    page["previewData"] = base64.b64encode(Path(preview).read_bytes()).decode("ascii")
                    page["previewMime"] = "image/jpeg"
                self._send_json(HTTPStatus.OK, {"ok": True, **result})
                return

            if path == "/api/tools/edit/apply":
                file_id = str(payload.get("fileId") or "")
                ops = payload.get("operations") or []
                out_name = payload.get("outputName")
                rec = STORE.apply_pdf_edits(file_id, list(ops), output_name=out_name)
                response = {"ok": True, "file": rec.to_public_dict()}
                if is_multipart:
                    response["fileData"] = base64.b64encode(Path(rec.path).read_bytes()).decode("ascii")
                self._send_json(HTTPStatus.OK, response)
                return

            if path == "/api/tools/word-to-pdf":
                file_id = str(payload.get("fileId") or "")
                rec = STORE.convert_office_to_pdf(file_id, "word-to-pdf")
                self._send_json(HTTPStatus.OK, {"ok": True, "file": rec.to_public_dict()})
                return

            if path == "/api/tools/slides-to-pdf":
                file_id = str(payload.get("fileId") or "")
                rec = STORE.convert_office_to_pdf(file_id, "slides-to-pdf")
                self._send_json(HTTPStatus.OK, {"ok": True, "file": rec.to_public_dict()})
                return

            if path == "/api/tools/pdf-to-word":
                file_id = str(payload.get("fileId") or "")
                mode = str(payload.get("mode") or "docx")
                result = STORE.convert_pdf_to_word(file_id, mode=mode)
                self._send_json(HTTPStatus.OK, {"ok": True, **result})
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "API route not found."})
        except Exception as exc:
            self._handle_api_error(exc)


# Vercel also recognizes this root module as a Python function entry point.
# Keep the standard local server API while exposing its handler explicitly.
handler = PrismHandler


def run_server(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = ThreadingHTTPServer((host, port), PrismHandler)
    print(f"PrismPDF server running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down PrismPDF server.")
    finally:
        server.server_close()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    host = os.environ.get("HOST", "127.0.0.1")
    run_server(host=host, port=port)
