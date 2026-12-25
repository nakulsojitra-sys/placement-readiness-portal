from pathlib import Path

from fastapi import HTTPException, UploadFile, status

from app.config import get_settings
from app.services.chunking import PageText, normalize_text


async def extract_pages_from_upload(file: UploadFile, destination: Path) -> list[PageText]:
    limit = get_settings().max_upload_bytes
    data = await file.read(limit + 1)
    if len(data) > limit:
        raise HTTPException(status_code=413, detail="Resource exceeds the upload size limit")
    if not data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty")

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(data)

    filename = file.filename or destination.name
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        return extract_pdf_pages(data)
    if suffix in {".txt", ".md"}:
        text = data.decode("utf-8", errors="ignore")
        return [PageText(page_number=1, text=normalize_text(text))]

    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Only PDF, TXT, and Markdown resources are supported",
    )


def extract_pdf_pages(data: bytes) -> list[PageText]:
    try:
        import fitz
    except ImportError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="PyMuPDF is not installed. Run pip install -r backend/requirements.txt",
        ) from exc

    pages: list[PageText] = []
    with fitz.open(stream=data, filetype="pdf") as document:
        for index, page in enumerate(document, start=1):
            text = normalize_text(page.get_text("text"))
            if text:
                pages.append(PageText(page_number=index, text=text))

    if not pages:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No readable text found. Scanned PDFs need OCR before ingestion.",
        )
    return pages
