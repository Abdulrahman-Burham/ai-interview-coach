"""PDF text extraction utilities for CV parsing."""

import io
import re
from pypdf import PdfReader

from app.core.exceptions import BadRequestException


def validate_pdf_bytes(file_bytes: bytes, max_size_mb: int = 10) -> None:
    """Validate uploaded PDF size and magic bytes."""
    if not file_bytes:
        raise BadRequestException("Uploaded file is empty.")
    max_bytes = max_size_mb * 1024 * 1024
    if len(file_bytes) > max_bytes:
        raise BadRequestException(f"File exceeds maximum allowed size of {max_size_mb} MB.")
    if not file_bytes.lstrip()[:5].startswith(b"%PDF-"):
        raise BadRequestException("Invalid PDF file signature. Only valid PDF documents are accepted.")


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract and normalize text from all pages of a PDF file."""
    try:
        reader = PdfReader(io.BytesIO(file_bytes))
        pages_text = []
        for page in reader.pages:
            text = page.extract_text() or ""
            if text.strip():
                pages_text.append(text)
        raw_text = "\n".join(pages_text)
        # Normalize excessive whitespace while preserving line structure
        raw_text = re.sub(r"[ \t]+", " ", raw_text)
        raw_text = re.sub(r"\n{3,}", "\n\n", raw_text).strip()
        if not raw_text:
            raise BadRequestException(
                "Could not extract readable text from this PDF. Please upload a text-based PDF (not a scanned image)."
            )
        return raw_text
    except BadRequestException:
        raise
    except Exception as exc:
        raise BadRequestException(f"Failed to parse PDF document: {exc}") from exc
