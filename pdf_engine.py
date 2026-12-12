"""PrismPDF document inspection and processing engine.

Implements real local PDF and image operations via Poppler (pdfinfo, pdfunite,
pdftoppm, pdftotext), Ghostscript (gs), and Pillow (PIL), while reporting clear
integration points for Office/DOCX converters when optional system packages are
not configured.
"""

from __future__ import annotations

import importlib.util
import io
import os
import re
import shutil
import subprocess
import time
import uuid
import zipfile
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont


WORKSPACE_TTL_SECONDS = 3600  # 1 hour automatic cleanup

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".doc",
    ".docx",
    ".ppt",
    ".pptx",
    ".txt",
}

PRESET_TO_GS = {
    "screen": "/screen",
    "ebook": "/ebook",
    "printer": "/printer",
}


class ProcessingError(Exception):
    """Raised when a document operation fails validation or execution."""


class IntegrationRequiredError(Exception):
    """Raised when a required external converter is not configured."""

    def __init__(
        self,
        tool: str,
        message: str,
        missing_dependency: str,
        integration_point: str,
        install_hint: str,
    ) -> None:
        super().__init__(message)
        self.tool = tool
        self.message = message
        self.missing_dependency = missing_dependency
        self.integration_point = integration_point
        self.install_hint = install_hint


@dataclass
class WorkspaceFile:
    id: str
    name: str
    ext: str
    mime: str
    size: int
    pages: int | None
    width: int | None
    height: int | None
    created_at: float
    source_tool: str
    path: str

    def to_public_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data.pop("path", None)
        data["expiresAt"] = self.created_at + WORKSPACE_TTL_SECONDS
        data["downloadUrl"] = f"/api/files/{self.id}/download"
        data["previewUrl"] = f"/api/files/{self.id}/download?inline=1"
        return data


def sanitize_filename(filename: str) -> str:
    """Return a safe basename without path traversal or control characters."""
    base = os.path.basename(filename or "document")
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", base).strip("._")
    return cleaned or "document"


def guess_mime(ext: str) -> str:
    mapping = {
        ".pdf": "application/pdf",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".zip": "application/zip",
        ".txt": "text/plain; charset=utf-8",
        ".doc": "application/msword",
        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ".ppt": "application/vnd.ms-powerpoint",
        ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    }
    return mapping.get(ext.lower(), "application/octet-stream")


def detect_capabilities() -> dict[str, dict[str, Any]]:
    """Inspect runtime binaries and Python packages to report real tool readiness."""
    has_pdfunite = shutil.which("pdfunite") is not None
    has_gs = shutil.which("gs") is not None
    has_pdftoppm = shutil.which("pdftoppm") is not None
    has_pdfinfo = shutil.which("pdfinfo") is not None
    has_pdftotext = shutil.which("pdftotext") is not None
    has_soffice = (shutil.which("soffice") or shutil.which("libreoffice")) is not None
    has_pdf2docx = importlib.util.find_spec("pdf2docx") is not None

    return {
        "merge": {
            "ready": has_pdfunite,
            "engine": "Poppler pdfunite" if has_pdfunite else None,
        },
        "edit": {
            "ready": has_gs and has_pdftoppm and has_pdfunite,
            "engine": "Poppler + Ghostscript + Pillow"
            if (has_gs and has_pdftoppm and has_pdfunite)
            else None,
        },
        "compress": {
            "ready": has_gs,
            "engine": "Ghostscript pdfwrite" if has_gs else None,
        },
        "images-to-pdf": {
            "ready": True,
            "engine": "Pillow (PIL)",
        },
        "pdf-to-images": {
            "ready": has_pdftoppm,
            "engine": "Poppler pdftoppm" if has_pdftoppm else None,
        },
        "word-to-pdf": {
            "ready": has_soffice,
            "engine": "LibreOffice Headless (soffice)" if has_soffice else None,
            "integrationPoint": "POST /api/tools/word-to-pdf -> pdf_engine.convert_office_to_pdf()",
            "missingDependency": None if has_soffice else "LibreOffice headless (soffice)",
            "installHint": "Install LibreOffice (e.g. apt install libreoffice) to enable .doc/.docx to PDF conversion.",
        },
        "slides-to-pdf": {
            "ready": has_soffice,
            "engine": "LibreOffice Headless (soffice)" if has_soffice else None,
            "integrationPoint": "POST /api/tools/slides-to-pdf -> pdf_engine.convert_office_to_pdf()",
            "missingDependency": None if has_soffice else "LibreOffice headless (soffice)",
            "installHint": "Install LibreOffice (e.g. apt install libreoffice) to enable .ppt/.pptx to PDF conversion.",
        },
        "pdf-to-word": {
            "ready": has_pdf2docx or has_soffice,
            "textFallbackReady": has_pdftotext,
            "engine": "pdf2docx / LibreOffice" if (has_pdf2docx or has_soffice) else None,
            "integrationPoint": "POST /api/tools/pdf-to-word -> pdf_engine.convert_pdf_to_word()",
            "missingDependency": None
            if (has_pdf2docx or has_soffice)
            else "pdf2docx or LibreOffice (soffice)",
            "installHint": "Install pdf2docx (pip install pdf2docx) for formatted .docx export, or use the built-in plain-text extractor.",
        },
        "inspect": {
            "ready": has_pdfinfo,
        },
    }


def inspect_pdf_pages(pdf_path: Path) -> int | None:
    """Return page count for a PDF using pdfinfo, or None if unavailable/invalid."""
    if not shutil.which("pdfinfo"):
        return None
    try:
        out = subprocess.check_output(
            ["pdfinfo", str(pdf_path)],
            stderr=subprocess.STDOUT,
            text=True,
            timeout=15,
        )
        for line in out.splitlines():
            if line.startswith("Pages:"):
                return int(line.split(":", 1)[1].strip())
    except (subprocess.SubprocessError, ValueError):
        return None
    return None


def inspect_image_size(image_path: Path) -> tuple[int, int] | None:
    """Return (width, height) for raster images."""
    try:
        with Image.open(image_path) as img:
            return img.size
    except OSError:
        return None


def parse_page_range(spec: str, total_pages: int) -> list[int]:
    """Parse 'all' or expressions like '1-3,5' into sorted 1-based page numbers."""
    raw = (spec or "all").strip().lower()
    if not raw or raw == "all":
        return list(range(1, total_pages + 1))

    pages: set[int] = set()
    for part in raw.split(","):
        chunk = part.strip()
        if not chunk:
            continue
        if "-" in chunk:
            bounds = chunk.split("-", 1)
            try:
                start = int(bounds[0].strip())
                end = int(bounds[1].strip())
            except ValueError as exc:
                raise ProcessingError(f"Invalid page range '{chunk}'.") from exc
            if start < 1 or end > total_pages or start > end:
                raise ProcessingError(
                    f"Page range '{chunk}' is outside 1–{total_pages}."
                )
            pages.update(range(start, end + 1))
        else:
            try:
                num = int(chunk)
            except ValueError as exc:
                raise ProcessingError(f"Invalid page number '{chunk}'.") from exc
            if num < 1 or num > total_pages:
                raise ProcessingError(f"Page {num} is outside 1–{total_pages}.")
            pages.add(num)

    if not pages:
        raise ProcessingError("Select at least one valid page number.")
    return sorted(pages)


class WorkspaceStore:
    """Manages temporary study files and real document conversions on disk."""

    def __init__(self, root_dir: str | Path) -> None:
        self.root = Path(root_dir)
        self.root.mkdir(parents=True, exist_ok=True)
        self.files: dict[str, WorkspaceFile] = {}

    def prune_expired(self) -> None:
        now = time.time()
        expired_ids = [
            fid
            for fid, item in self.files.items()
            if now - item.created_at > WORKSPACE_TTL_SECONDS
        ]
        for fid in expired_ids:
            self.delete_file(fid)

    def list_files(self) -> list[dict[str, Any]]:
        self.prune_expired()
        items = sorted(self.files.values(), key=lambda f: f.created_at, reverse=True)
        return [item.to_public_dict() for item in items]

    def get_file(self, file_id: str) -> WorkspaceFile:
        self.prune_expired()
        item = self.files.get(file_id)
        if not item or not Path(item.path).exists():
            raise ProcessingError("File not found or expired from workspace.")
        return item

    def delete_file(self, file_id: str) -> bool:
        item = self.files.pop(file_id, None)
        if not item:
            return False
        try:
            Path(item.path).unlink(missing_ok=True)
        except OSError:
            pass
        return True

    def register_bytes(
        self,
        filename: str,
        data: bytes,
        source_tool: str = "upload",
        allow_zip: bool = False,
    ) -> WorkspaceFile:
        self.prune_expired()
        clean_name = sanitize_filename(filename)
        ext = Path(clean_name).suffix.lower()
        allowed = set(ALLOWED_EXTENSIONS)
        if allow_zip:
            allowed.add(".zip")
        if ext not in allowed:
            raise ProcessingError(
                f"Unsupported file type '{ext or 'unknown'}' for {clean_name}."
            )

        file_id = uuid.uuid4().hex[:12]
        dest = self.root / f"{file_id}_{clean_name}"
        dest.write_bytes(data)

        pages = inspect_pdf_pages(dest) if ext == ".pdf" else None
        dims = (
            inspect_image_size(dest)
            if ext in {".png", ".jpg", ".jpeg", ".webp"}
            else None
        )

        record = WorkspaceFile(
            id=file_id,
            name=clean_name,
            ext=ext,
            mime=guess_mime(ext),
            size=len(data),
            pages=pages,
            width=dims[0] if dims else None,
            height=dims[1] if dims else None,
            created_at=time.time(),
            source_tool=source_tool,
            path=str(dest),
        )
        self.files[file_id] = record
        return record

    def _run(self, cmd: list[str], error_prefix: str) -> str:
        try:
            proc = subprocess.run(
                cmd,
                check=True,
                capture_output=True,
                text=True,
                timeout=60,
            )
            return proc.stdout
        except subprocess.CalledProcessError as exc:
            detail = (exc.stderr or exc.stdout or "").strip()
            raise ProcessingError(f"{error_prefix}: {detail or 'command failed'}") from exc
        except subprocess.TimeoutExpired as exc:
            raise ProcessingError(f"{error_prefix}: processing timed out.") from exc

    def merge_pdfs(self, file_ids: list[str], output_name: str = "Merged_Study_Pack.pdf") -> WorkspaceFile:
        if len(file_ids) < 2:
            raise ProcessingError("Select at least 2 PDF files to merge.")
        if not shutil.which("pdfunite"):
            raise ProcessingError("pdfunite is not installed on this server.")

        sources = [self.get_file(fid) for fid in file_ids]
        for src in sources:
            if src.ext != ".pdf":
                raise ProcessingError(f"'{src.name}' is not a PDF file.")

        out_name = sanitize_filename(output_name)
        if not out_name.lower().endswith(".pdf"):
            out_name += ".pdf"

        out_id = uuid.uuid4().hex[:12]
        out_path = self.root / f"{out_id}_{out_name}"
        self._run(
            ["pdfunite", *[src.path for src in sources], str(out_path)],
            "Could not merge PDFs",
        )
        data = out_path.read_bytes()
        out_path.unlink(missing_ok=True)
        return self.register_bytes(out_name, data, source_tool="merge")

    def compress_pdf(self, file_id: str, preset: str = "ebook") -> dict[str, Any]:
        if not shutil.which("gs"):
            raise ProcessingError("Ghostscript (gs) is not installed on this server.")
        src = self.get_file(file_id)
        if src.ext != ".pdf":
            raise ProcessingError(f"'{src.name}' is not a PDF file.")

        gs_setting = PRESET_TO_GS.get(preset, "/ebook")
        stem = Path(src.name).stem
        out_name = sanitize_filename(f"{stem}_compressed.pdf")
        temp_out = self.root / f"tmp_{uuid.uuid4().hex[:8]}_{out_name}"

        try:
            self._run(
                [
                    "gs",
                    "-sDEVICE=pdfwrite",
                    "-dCompatibilityLevel=1.4",
                    f"-dPDFSETTINGS={gs_setting}",
                    "-dNOPAUSE",
                    "-dQUIET",
                    "-dBATCH",
                    f"-sOutputFile={temp_out}",
                    src.path,
                ],
                "Could not compress PDF",
            )
            compressed_bytes = temp_out.read_bytes()
        finally:
            temp_out.unlink(missing_ok=True)

        out_record = self.register_bytes(out_name, compressed_bytes, source_tool="compress")
        saved_bytes = src.size - out_record.size
        saved_percent = round((saved_bytes / src.size) * 100, 1) if src.size > 0 else 0.0
        return {
            "file": out_record.to_public_dict(),
            "originalSize": src.size,
            "compressedSize": out_record.size,
            "savedBytes": saved_bytes,
            "savedPercent": saved_percent,
            "preset": preset,
        }

    def images_to_pdf(
        self,
        file_ids: list[str],
        page_size: str = "a4",
        orientation: str = "auto",
        output_name: str = "Study_Images.pdf",
    ) -> WorkspaceFile:
        if not file_ids:
            raise ProcessingError("Select at least 1 image file.")

        sources = [self.get_file(fid) for fid in file_ids]
        allowed_img = {".png", ".jpg", ".jpeg", ".webp"}
        for src in sources:
            if src.ext not in allowed_img:
                raise ProcessingError(
                    f"'{src.name}' is not a supported image (PNG, JPG, WEBP)."
                )

        # Standard page canvases at 150 DPI
        size_boxes = {
            "a4": (1240, 1754),
            "letter": (1275, 1650),
        }

        rendered_pages: list[Image.Image] = []
        for src in sources:
            with Image.open(src.path) as raw:
                rgb = raw.convert("RGB")
                if page_size == "fit":
                    rendered_pages.append(rgb.copy())
                    continue

                base_w, base_h = size_boxes.get(page_size, size_boxes["a4"])
                use_landscape = (
                    orientation == "landscape"
                    or (orientation == "auto" and rgb.width > rgb.height)
                )
                canvas_w, canvas_h = (
                    (max(base_w, base_h), min(base_w, base_h))
                    if use_landscape
                    else (min(base_w, base_h), max(base_w, base_h))
                )

                margin = 48
                max_w = canvas_w - margin * 2
                max_h = canvas_h - margin * 2
                scale = min(max_w / rgb.width, max_h / rgb.height)
                new_w = max(1, int(rgb.width * scale))
                new_h = max(1, int(rgb.height * scale))
                resized = rgb.resize((new_w, new_h), Image.Resampling.LANCZOS)

                canvas = Image.new("RGB", (canvas_w, canvas_h), "white")
                paste_x = (canvas_w - new_w) // 2
                paste_y = (canvas_h - new_h) // 2
                canvas.paste(resized, (paste_x, paste_y))
                rendered_pages.append(canvas)

        buf = io.BytesIO()
        first, rest = rendered_pages[0], rendered_pages[1:]
        first.save(buf, format="PDF", save_all=True, append_images=rest, resolution=150.0)
        out_name = sanitize_filename(output_name)
        if not out_name.lower().endswith(".pdf"):
            out_name += ".pdf"
        return self.register_bytes(out_name, buf.getvalue(), source_tool="images-to-pdf")

    def pdf_to_images(
        self,
        file_id: str,
        fmt: str = "png",
        dpi: int = 150,
        pages_spec: str = "all",
    ) -> dict[str, Any]:
        if not shutil.which("pdftoppm"):
            raise ProcessingError("pdftoppm is not installed on this server.")
        src = self.get_file(file_id)
        if src.ext != ".pdf":
            raise ProcessingError(f"'{src.name}' is not a PDF file.")

        total_pages = src.pages or inspect_pdf_pages(Path(src.path)) or 1
        selected_pages = parse_page_range(pages_spec, total_pages)
        img_fmt = "jpeg" if fmt.lower() in {"jpg", "jpeg"} else "png"
        ext = ".jpg" if img_fmt == "jpeg" else ".png"
        dpi_clamped = max(72, min(300, int(dpi)))

        temp_dir = self.root / f"tmp_imgs_{uuid.uuid4().hex[:8]}"
        temp_dir.mkdir(parents=True, exist_ok=True)
        image_records: list[WorkspaceFile] = []

        try:
            stem = Path(src.name).stem
            for page_num in selected_pages:
                prefix = temp_dir / f"{stem}_page"
                flag = "-jpeg" if img_fmt == "jpeg" else "-png"
                self._run(
                    [
                        "pdftoppm",
                        flag,
                        "-r",
                        str(dpi_clamped),
                        "-f",
                        str(page_num),
                        "-l",
                        str(page_num),
                        src.path,
                        str(prefix),
                    ],
                    f"Could not render page {page_num}",
                )
                generated = sorted(temp_dir.glob(f"{stem}_page*{ext}"))
                if not generated:
                    generated = sorted(temp_dir.glob(f"{stem}_page*.jpg")) + sorted(
                        temp_dir.glob(f"{stem}_page*.png")
                    )
                for gpath in generated:
                    page_name = sanitize_filename(f"{stem}_page_{page_num}{ext}")
                    rec = self.register_bytes(
                        page_name,
                        gpath.read_bytes(),
                        source_tool="pdf-to-images",
                    )
                    image_records.append(rec)
                    gpath.unlink(missing_ok=True)

            zip_buf = io.BytesIO()
            with zipfile.ZipFile(zip_buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                for rec in image_records:
                    zf.write(rec.path, arcname=rec.name)

            zip_name = sanitize_filename(f"{stem}_pages.zip")
            zip_record = self.register_bytes(
                zip_name,
                zip_buf.getvalue(),
                source_tool="pdf-to-images",
                allow_zip=True,
            )
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

        return {
            "images": [rec.to_public_dict() for rec in image_records],
            "zipFile": zip_record.to_public_dict(),
            "pageCount": len(image_records),
            "format": ext.lstrip(".").upper(),
            "dpi": dpi_clamped,
        }

    def inspect_pdf_thumbnails(self, file_id: str) -> dict[str, Any]:
        if not shutil.which("pdftoppm"):
            raise ProcessingError("pdftoppm is not installed on this server.")
        src = self.get_file(file_id)
        if src.ext != ".pdf":
            raise ProcessingError(f"'{src.name}' is not a PDF file.")

        total_pages = src.pages or inspect_pdf_pages(Path(src.path)) or 1
        max_preview_pages = min(total_pages, 30)
        temp_dir = self.root / f"tmp_thumb_{uuid.uuid4().hex[:8]}"
        temp_dir.mkdir(parents=True, exist_ok=True)

        pages_out: list[dict[str, Any]] = []
        try:
            prefix = temp_dir / "thumb"
            self._run(
                [
                    "pdftoppm",
                    "-png",
                    "-r",
                    "85",
                    "-f",
                    "1",
                    "-l",
                    str(max_preview_pages),
                    src.path,
                    str(prefix),
                ],
                "Could not render PDF page previews",
            )
            generated = sorted(temp_dir.glob("thumb-*.png"))
            for idx, img_path in enumerate(generated, start=1):
                rec = self.register_bytes(
                    f"{Path(src.name).stem}_preview_p{idx}.png",
                    img_path.read_bytes(),
                    source_tool="edit-preview",
                )
                pages_out.append(
                    {
                        "pageNumber": idx,
                        "previewFileId": rec.id,
                        "previewUrl": f"/api/files/{rec.id}/download?inline=1",
                        "width": rec.width,
                        "height": rec.height,
                    }
                )
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

        return {
            "file": src.to_public_dict(),
            "totalPages": total_pages,
            "previewedPages": len(pages_out),
            "pages": pages_out,
        }

    def apply_pdf_edits(
        self,
        file_id: str,
        operations: list[dict[str, Any]],
        output_name: str | None = None,
    ) -> WorkspaceFile:
        """Apply real page reorder, deletion, rotation, and note/highlight overlays."""
        if not shutil.which("gs") or not shutil.which("pdfunite") or not shutil.which("pdftoppm"):
            raise ProcessingError("Poppler and Ghostscript are required for Edit PDFs.")
        src = self.get_file(file_id)
        if src.ext != ".pdf":
            raise ProcessingError(f"'{src.name}' is not a PDF file.")
        if not operations:
            raise ProcessingError("Keep at least 1 page before exporting your edited PDF.")

        total_pages = src.pages or inspect_pdf_pages(Path(src.path)) or 1
        temp_dir = self.root / f"tmp_edit_{uuid.uuid4().hex[:8]}"
        temp_dir.mkdir(parents=True, exist_ok=True)
        single_page_pdfs: list[Path] = []

        try:
            for idx, op in enumerate(operations, start=1):
                src_page = int(op.get("sourcePage", 0))
                if src_page < 1 or src_page > total_pages:
                    raise ProcessingError(f"Invalid source page {src_page}.")
                rotate = int(op.get("rotateDeg", 0)) % 360
                highlight = (op.get("highlightText") or "").strip()
                note = (op.get("noteText") or "").strip()
                page_pdf = temp_dir / f"part_{idx:03d}.pdf"

                if rotate == 0 and not highlight and not note:
                    self._run(
                        [
                            "gs",
                            "-sDEVICE=pdfwrite",
                            "-dNOPAUSE",
                            "-dQUIET",
                            "-dBATCH",
                            f"-dFirstPage={src_page}",
                            f"-dLastPage={src_page}",
                            f"-sOutputFile={page_pdf}",
                            src.path,
                        ],
                        f"Could not extract page {src_page}",
                    )
                else:
                    # Render page at high clarity, apply rotation & study highlight/note, save as PDF
                    prefix = temp_dir / f"render_{idx:03d}"
                    self._run(
                        [
                            "pdftoppm",
                            "-png",
                            "-r",
                            "150",
                            "-f",
                            str(src_page),
                            "-l",
                            str(src_page),
                            src.path,
                            str(prefix),
                        ],
                        f"Could not render page {src_page}",
                    )
                    rendered = sorted(temp_dir.glob(f"render_{idx:03d}*.png"))
                    if not rendered:
                        raise ProcessingError(f"Failed to render page {src_page}.")
                    with Image.open(rendered[0]) as img:
                        work = img.convert("RGB")
                        if rotate:
                            work = work.rotate(-rotate, expand=True)
                        if highlight or note:
                            draw = ImageDraw.Draw(work, "RGBA")
                            font = ImageFont.load_default()
                            if highlight:
                                bar_h = 54
                                draw.rectangle(
                                    [36, 32, work.width - 36, 32 + bar_h],
                                    fill=(163, 230, 53, 225),
                                    outline=(11, 13, 31, 255),
                                    width=3,
                                )
                                draw.text(
                                    (52, 50),
                                    f"HIGHLIGHT: {highlight[:95]}",
                                    fill=(11, 13, 31, 255),
                                    font=font,
                                )
                            if note:
                                box_y = work.height - 96
                                draw.rectangle(
                                    [36, box_y, work.width - 36, work.height - 32],
                                    fill=(251, 191, 36, 235),
                                    outline=(11, 13, 31, 255),
                                    width=3,
                                )
                                draw.text(
                                    (52, box_y + 22),
                                    f"STUDY NOTE: {note[:105]}",
                                    fill=(11, 13, 31, 255),
                                    font=font,
                                )
                        work.save(page_pdf, "PDF", resolution=150.0)

                single_page_pdfs.append(page_pdf)

            out_name = sanitize_filename(
                output_name or f"{Path(src.name).stem}_edited.pdf"
            )
            if not out_name.lower().endswith(".pdf"):
                out_name += ".pdf"

            if len(single_page_pdfs) == 1:
                result_bytes = single_page_pdfs[0].read_bytes()
            else:
                merged_out = temp_dir / "edited_merged.pdf"
                self._run(
                    ["pdfunite", *[str(p) for p in single_page_pdfs], str(merged_out)],
                    "Could not assemble edited PDF",
                )
                result_bytes = merged_out.read_bytes()

            return self.register_bytes(out_name, result_bytes, source_tool="edit")
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

    def convert_office_to_pdf(self, file_id: str, tool_key: str) -> WorkspaceFile:
        """Convert .doc/.docx or .ppt/.pptx to PDF via LibreOffice headless when configured."""
        src = self.get_file(file_id)
        expected = {".doc", ".docx"} if tool_key == "word-to-pdf" else {".ppt", ".pptx"}
        if src.ext not in expected:
            joined = ", ".join(sorted(expected))
            raise ProcessingError(f"Expected {joined} file, got '{src.name}'.")

        soffice = shutil.which("soffice") or shutil.which("libreoffice")
        if not soffice:
            label = "Word to PDF" if tool_key == "word-to-pdf" else "Slides to PDF"
            raise IntegrationRequiredError(
                tool=tool_key,
                message=(
                    f"{label} UI is ready and validated '{src.name}', but full document "
                    "rendering requires LibreOffice headless (soffice), which is not configured in this environment."
                ),
                missing_dependency="LibreOffice headless (soffice)",
                integration_point=f"POST /api/tools/{tool_key} -> pdf_engine.convert_office_to_pdf()",
                install_hint="Install LibreOffice on the server (`sudo apt install libreoffice`) and restart server.py to enable automatic conversion.",
            )

        temp_dir = self.root / f"tmp_office_{uuid.uuid4().hex[:8]}"
        temp_dir.mkdir(parents=True, exist_ok=True)
        try:
            self._run(
                [
                    soffice,
                    "--headless",
                    "--convert-to",
                    "pdf",
                    "--outdir",
                    str(temp_dir),
                    src.path,
                ],
                "Office conversion failed",
            )
            out_pdfs = list(temp_dir.glob("*.pdf"))
            if not out_pdfs:
                raise ProcessingError("LibreOffice did not produce a PDF file.")
            out_name = sanitize_filename(f"{Path(src.name).stem}.pdf")
            return self.register_bytes(out_name, out_pdfs[0].read_bytes(), source_tool=tool_key)
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

    def convert_pdf_to_word(self, file_id: str, mode: str = "docx") -> dict[str, Any]:
        """Convert PDF to .docx when pdf2docx/LibreOffice is configured, or extract plain text."""
        src = self.get_file(file_id)
        if src.ext != ".pdf":
            raise ProcessingError(f"'{src.name}' is not a PDF file.")

        if mode == "txt":
            if not shutil.which("pdftotext"):
                raise ProcessingError("pdftotext is not installed on this server.")
            text = self._run(
                ["pdftotext", "-layout", src.path, "-"],
                "Could not extract text from PDF",
            )
            out_name = sanitize_filename(f"{Path(src.name).stem}_extracted.txt")
            rec = self.register_bytes(
                out_name,
                (text or "(No selectable text found in this PDF.)").encode("utf-8"),
                source_tool="pdf-to-word",
            )
            return {"file": rec.to_public_dict(), "previewText": text[:1500]}

        if importlib.util.find_spec("pdf2docx"):
            from pdf2docx import Converter  # type: ignore

            out_name = sanitize_filename(f"{Path(src.name).stem}.docx")
            temp_out = self.root / f"tmp_docx_{uuid.uuid4().hex[:8]}.docx"
            try:
                cv = Converter(src.path)
                cv.convert(str(temp_out))
                cv.close()
                rec = self.register_bytes(
                    out_name, temp_out.read_bytes(), source_tool="pdf-to-word"
                )
                return {"file": rec.to_public_dict()}
            finally:
                temp_out.unlink(missing_ok=True)

        raise IntegrationRequiredError(
            tool="pdf-to-word",
            message=(
                f"PDF to Word validated '{src.name}', but formatted .docx reconstruction "
                "requires the `pdf2docx` library, which is not installed in this environment."
            ),
            missing_dependency="pdf2docx (Python package)",
            integration_point="POST /api/tools/pdf-to-word -> pdf_engine.convert_pdf_to_word()",
            install_hint="Install pdf2docx (`pip install pdf2docx`) to enable .docx export, or use the Plain Text (.txt) extraction option below.",
        )

    def create_sample_file(self, kind: str) -> WorkspaceFile:
        """Generate real, usable study sample files for instant testing."""
        if kind == "bio-pdf":
            pages: list[Image.Image] = []
            topics = [
                ("BIOLOGY 104 — CELLULAR RESPIRATION", "1. Glycolysis occurs in the cytoplasm (2 ATP net).", "#A3E635"),
                ("LECTURE NOTES — CITRIC ACID CYCLE", "2. Pyruvate converts to Acetyl-CoA in mitochondria.", "#22D3EE"),
                ("EXAM REVIEW — ELECTRON TRANSPORT", "3. Oxidative phosphorylation yields ~30-32 ATP.", "#FBBF24"),
            ]
            font = ImageFont.load_default()
            for idx, (title, body, accent) in enumerate(topics, start=1):
                img = Image.new("RGB", (1000, 1300), "white")
                draw = ImageDraw.Draw(img)
                draw.rectangle([48, 48, 952, 160], fill=accent, outline="#0B0D1F", width=4)
                draw.text((76, 94), title, fill="#0B0D1F", font=font)
                draw.rectangle([48, 190, 952, 1220], fill="#F8FAFC", outline="#0B0D1F", width=3)
                draw.text((84, 240), body, fill="#0B0D1F", font=font)
                draw.text((84, 290), f"Study Guide Page {idx} of 3 — PrismPDF Sample Pack", fill="#475569", font=font)
                pages.append(img)
            buf = io.BytesIO()
            pages[0].save(buf, format="PDF", save_all=True, append_images=pages[1:], resolution=150.0)
            return self.register_bytes("Bio_Lecture_04.pdf", buf.getvalue(), source_tool="sample")

        if kind == "chem-pdf":
            pages = []
            font = ImageFont.load_default()
            for idx, heading in enumerate(["CHEM LAB — TITRATION CURVES", "CHEM LAB — MOLARITY SHEET"], start=1):
                img = Image.new("RGB", (1000, 1300), "white")
                draw = ImageDraw.Draw(img)
                draw.rectangle([48, 48, 952, 160], fill="#FF4D6D", outline="#0B0D1F", width=4)
                draw.text((76, 94), heading, fill="#FFFFFF", font=font)
                draw.rectangle([48, 190, 952, 1220], fill="#FFFFFF", outline="#0B0D1F", width=3)
                draw.text((84, 240), f"Experiment Data Table — Sheet {idx}", fill="#0B0D1F", font=font)
                pages.append(img)
            buf = io.BytesIO()
            pages[0].save(buf, format="PDF", save_all=True, append_images=pages[1:], resolution=150.0)
            return self.register_bytes("Chem_Lab_Packet.pdf", buf.getvalue(), source_tool="sample")

        if kind == "notes-img":
            img = Image.new("RGB", (1200, 900), "#FFFDF7")
            draw = ImageDraw.Draw(img)
            font = ImageFont.load_default()
            draw.rectangle([40, 40, 1160, 140], fill="#22D3EE", outline="#0B0D1F", width=4)
            draw.text((70, 82), "WHITEBOARD SCAN — CALCULUS II INTEGRATION RULES", fill="#0B0D1F", font=font)
            draw.rectangle([40, 170, 1160, 840], fill="#FFFFFF", outline="#0B0D1F", width=3)
            draw.text((75, 220), "Integration by Parts:  int(u dv) = uv - int(v du)", fill="#0B0D1F", font=font)
            draw.text((75, 270), "LIATE rule: Log, Inverse trig, Algebraic, Trig, Exponential", fill="#475569", font=font)
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            return self.register_bytes("Scanned_Notes.png", buf.getvalue(), source_tool="sample")

        if kind == "essay-docx":
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                zf.writestr(
                    "[Content_Types].xml",
                    '<?xml version="1.0" encoding="UTF-8"?>'
                    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                    '<Default Extension="xml" ContentType="application/xml"/>'
                    '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
                    "</Types>",
                )
                zf.writestr(
                    "_rels/.rels",
                    '<?xml version="1.0" encoding="UTF-8"?>'
                    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
                    "</Relationships>",
                )
                zf.writestr(
                    "word/document.xml",
                    '<?xml version="1.0" encoding="UTF-8"?>'
                    '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                    "<w:body><w:p><w:r><w:t>Lab Report Final — Sample Study Essay</w:t></w:r></w:p></w:body>"
                    "</w:document>",
                )
            return self.register_bytes("Lab_Report_Final.docx", buf.getvalue(), source_tool="sample")

        raise ProcessingError(f"Unknown sample kind '{kind}'.")
