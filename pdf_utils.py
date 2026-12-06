import fitz

def extract_pdf_pages(pdf_bytes: bytes):
    """Extract non-empty text from each PDF page, preserving page numbers."""
    pages = []
    with fitz.open(stream=pdf_bytes, filetype="pdf") as pdf:
        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text").strip()
            if text:
                pages.append({"page": page_number, "text": text})
    if not pages:
        raise ValueError("No selectable text found. This prototype does not yet OCR scanned PDFs.")
    return pages
