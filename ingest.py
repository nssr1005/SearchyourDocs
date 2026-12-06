from io import BytesIO
from pypdf import PdfReader
from docx import Document
from pathlib import Path

def _read_pdf(data):
    reader = PdfReader(BytesIO(data))
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            pages.append((f"Page {i}", text))
    return pages

def _read_docx(data):
    doc = Document(BytesIO(data))
    text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    return [("Document", text)]

def _read_text(data):
    return [("Document", data.decode("utf-8", errors="replace"))]

def extract_documents(uploaded_files):
    documents = []
    for f in uploaded_files:
        raw = f.getvalue()
        suffix = Path(f.name).suffix.lower()
        if suffix == ".pdf":
            pages = _read_pdf(raw)
        elif suffix == ".docx":
            pages = _read_docx(raw)
        else:
            pages = _read_text(raw)
        documents.append({"name": f.name, "pages": pages,
                          "text": "\n".join(t for _, t in pages)})
    return documents
