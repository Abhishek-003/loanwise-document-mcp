
from typing import cast

import pymupdf


def extract_pdf_text(pdf_bytes: bytes) -> list[dict]:
    """
    Extract text from a PDF page by page.
    """

    pages = []

    try:
        pdf_document = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf",
        )

        try:
            for page_index in range(pdf_document.page_count):
                page = pdf_document.load_page(page_index)

                extracted_text = cast(
                    str,
                    page.get_text("text"),
                ).strip()

                pages.append({
                    "page_number": page_index + 1,
                    "text": extracted_text,
                    "char_count": len(extracted_text),
                    "extraction_method": (
                        "native" if extracted_text else "blank"
                    ),
                })

        finally:
            pdf_document.close()

        return pages

    except Exception as exc:
        raise ValueError(
            f"PDF text extraction failed: {exc}"
        ) from exc
