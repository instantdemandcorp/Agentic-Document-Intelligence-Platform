# app/ingestion/ingest.py - FIXED VERSION
import hashlib, os
from pathlib import Path
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.models import Document, Page
from PyPDF2 import PdfReader

STORAGE_DIR = Path("./storage");
STORAGE_DIR.mkdir(exist_ok=True)


def checksum_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            h.update(chunk)
    return h.hexdigest()


def ingest_pdf(path: str) -> int:
    db: Session = SessionLocal()
    try:
        cs = checksum_file(path)
        existing = db.query(Document).filter_by(checksum=cs).first()
        if existing:
            print(f"DEBUG: Document already exists, ID: {existing.id}")
            return existing.id

        # Create document record
        doc = Document(filename=os.path.basename(path), mimetype="application/pdf", checksum=cs)
        db.add(doc)
        db.commit()
        db.refresh(doc)
        print(f"DEBUG: Created document ID: {doc.id}")

        # Extract text and create page records
        try:
            reader = PdfReader(path)
            print(f"DEBUG: PDF has {len(reader.pages)} pages")

            for i, pdf_page in enumerate(reader.pages, 1):
                page_text = pdf_page.extract_text() or ""
                print(f"DEBUG: Page {i} extracted {len(page_text)} characters")

                # Create page record with extracted text
                page_record = Page(
                    document_id=doc.id,
                    page_number=i,
                    image_path="",
                    ocr_json={"text": [page_text]},  # Store as list with single text
                    ocr_confidence=1.0
                )
                db.add(page_record)
                print(f"DEBUG: Added page {i} to database")

            db.commit()
            print(f"DEBUG: Committed {len(reader.pages)} pages to database")
            return doc.id

        except Exception as e:
            print(f"DEBUG: PDF extraction error: {e}")
            # Create a dummy page for testing
            page_record = Page(
                document_id=doc.id,
                page_number=1,
                image_path="",
                ocr_json={"text": ["Error extracting PDF text"]},
                ocr_confidence=0.0
            )
            db.add(page_record)
            db.commit()
            return doc.id

    except Exception as e:
        print(f"DEBUG: Ingestion error: {e}")
        db.rollback()
        raise e
    finally:
        db.close()
