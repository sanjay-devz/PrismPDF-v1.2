"""End-to-end API and PDF engine tests for PrismPDF."""

from __future__ import annotations

import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from http.server import ThreadingHTTPServer
import server as prism_server
from pdf_engine import WorkspaceStore


class PrismPDFServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp_dir = tempfile.TemporaryDirectory()
        prism_server.STORE = WorkspaceStore(cls.tmp_dir.name)
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), prism_server.PrismHandler)
        cls.port = cls.httpd.server_address[1]
        cls.base = f"http://127.0.0.1:{cls.port}"
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.tmp_dir.cleanup()

    def _req(self, path: str, method: str = "GET", json_body: dict | None = None):
        data = None
        headers = {}
        if json_body is not None:
            data = json.dumps(json_body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(f"{self.base}{path}", data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return resp.status, resp.read(), resp.headers
        except urllib.error.HTTPError as err:
            body = err.read()
            headers = err.headers
            code = err.code
            err.close()
            return code, body, headers

    def test_homepage_and_static_assets(self) -> None:
        status, body, _ = self._req("/")
        self.assertEqual(status, 200)
        html = body.decode("utf-8")
        self.assertIn("Your study files,", html)
        self.assertIn("PrismPDF", html)

        for asset in ["/static/styles.css", "/static/app.js"]:
            s, _, _ = self._req(asset)
            self.assertEqual(s, 200)

    def test_health_and_real_pdf_workflows(self) -> None:
        status, raw, _ = self._req("/api/health")
        self.assertEqual(status, 200)
        health = json.loads(raw)
        self.assertTrue(health["capabilities"]["merge"]["ready"])
        self.assertTrue(health["capabilities"]["compress"]["ready"])
        self.assertTrue(health["capabilities"]["images-to-pdf"]["ready"])
        self.assertTrue(health["capabilities"]["pdf-to-images"]["ready"])
        self.assertTrue(health["capabilities"]["edit"]["ready"])

        # 1. Create sample study files
        _, b1, _ = self._req("/api/sample", "POST", {"kind": "bio-pdf"})
        bio = json.loads(b1)["file"]
        self.assertEqual(bio["pages"], 3)

        _, b2, _ = self._req("/api/sample", "POST", {"kind": "chem-pdf"})
        chem = json.loads(b2)["file"]
        self.assertEqual(chem["pages"], 2)

        _, img_raw, _ = self._req("/api/sample", "POST", {"kind": "notes-img"})
        notes_img = json.loads(img_raw)["file"]

        _, doc_raw, _ = self._req("/api/sample", "POST", {"kind": "essay-docx"})
        essay_doc = json.loads(doc_raw)["file"]

        # 2. Merge PDFs -> 5 pages
        status, m_raw, _ = self._req(
            "/api/tools/merge",
            "POST",
            {"fileIds": [bio["id"], chem["id"]], "outputName": "Exam_Pack.pdf"},
        )
        self.assertEqual(status, 200)
        merged = json.loads(m_raw)["file"]
        self.assertEqual(merged["pages"], 5)
        self.assertEqual(merged["name"], "Exam_Pack.pdf")

        # 3. Compress PDF
        status, c_raw, _ = self._req(
            "/api/tools/compress",
            "POST",
            {"fileId": merged["id"], "preset": "screen"},
        )
        self.assertEqual(status, 200)
        comp = json.loads(c_raw)
        self.assertGreater(comp["compressedSize"], 0)

        # 4. Images to PDF
        status, i2p_raw, _ = self._req(
            "/api/tools/images-to-pdf",
            "POST",
            {"fileIds": [notes_img["id"]], "pageSize": "a4", "orientation": "auto"},
        )
        self.assertEqual(status, 200)
        i2p_file = json.loads(i2p_raw)["file"]
        self.assertEqual(i2p_file["pages"], 1)

        # 5. PDF to images
        status, p2i_raw, _ = self._req(
            "/api/tools/pdf-to-images",
            "POST",
            {"fileId": bio["id"], "format": "png", "dpi": 100, "pages": "all"},
        )
        self.assertEqual(status, 200)
        p2i = json.loads(p2i_raw)
        self.assertEqual(p2i["pageCount"], 3)
        self.assertTrue(p2i["zipFile"]["name"].endswith(".zip"))

        # 6. Edit PDFs (inspect + reorder/rotate/annotate/delete)
        status, ins_raw, _ = self._req(
            "/api/tools/edit/inspect",
            "POST",
            {"fileId": bio["id"]},
        )
        self.assertEqual(status, 200)
        self.assertEqual(len(json.loads(ins_raw)["pages"]), 3)

        status, ed_raw, _ = self._req(
            "/api/tools/edit/apply",
            "POST",
            {
                "fileId": bio["id"],
                "outputName": "Bio_Edited.pdf",
                "operations": [
                    {"sourcePage": 3, "rotateDeg": 90, "highlightText": "Exam topic", "noteText": "Review ATP yield"},
                    {"sourcePage": 1, "rotateDeg": 0, "highlightText": "", "noteText": ""},
                ],
            },
        )
        self.assertEqual(status, 200)
        edited = json.loads(ed_raw)["file"]
        self.assertEqual(edited["pages"], 2)

        # 7. Download check
        d_status, d_bytes, d_headers = self._req(edited["downloadUrl"])
        self.assertEqual(d_status, 200)
        self.assertTrue(d_bytes.startswith(b"%PDF"))
        self.assertIn("attachment", d_headers.get("Content-Disposition", ""))

        # 8. Unconfigured Office / pdf2docx connectors must NOT fake success
        status, w_raw, _ = self._req(
            "/api/tools/word-to-pdf",
            "POST",
            {"fileId": essay_doc["id"]},
        )
        if not health["capabilities"]["word-to-pdf"]["ready"]:
            self.assertEqual(status, 501)
            w_data = json.loads(w_raw)
            self.assertEqual(w_data["status"], "integration_required")
            self.assertIn("integrationPoint", w_data)

        status, pw_raw, _ = self._req(
            "/api/tools/pdf-to-word",
            "POST",
            {"fileId": bio["id"], "mode": "docx"},
        )
        if not health["capabilities"]["pdf-to-word"]["ready"]:
            self.assertEqual(status, 501)
            self.assertEqual(json.loads(pw_raw)["status"], "integration_required")

        # 8b. PDF to Word plain text extraction mode + Slides to PDF integration check
        status, txt_raw, _ = self._req(
            "/api/tools/pdf-to-word",
            "POST",
            {"fileId": bio["id"], "mode": "txt"},
        )
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(txt_raw)["file"]["name"].endswith("_extracted.txt"))

        slide_rec = prism_server.STORE.register_bytes("Lecture.pptx", b"PK\x03\x04", source_tool="test")
        status, sl_raw, _ = self._req(
            "/api/tools/slides-to-pdf",
            "POST",
            {"fileId": slide_rec.id},
        )
        if not health["capabilities"]["slides-to-pdf"]["ready"]:
            self.assertEqual(status, 501)
            self.assertEqual(json.loads(sl_raw)["status"], "integration_required")

        # 9. Delete file
        status, _, _ = self._req(f"/api/files/{essay_doc['id']}", "DELETE")
        self.assertEqual(status, 200)

    def test_multipart_upload(self) -> None:
        boundary = "----PrismBoundary123"
        pdf_bytes = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF\n"
        body = (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="files"; filename="quiz.pdf"\r\n'
            f"Content-Type: application/pdf\r\n\r\n"
        ).encode("utf-8") + pdf_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")

        req = urllib.request.Request(
            f"{self.base}/api/files/upload",
            data=body,
            method="POST",
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read())
            self.assertTrue(data["ok"])
            self.assertEqual(data["files"][0]["name"], "quiz.pdf")


if __name__ == "__main__":
    unittest.main()
