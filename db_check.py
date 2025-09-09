# debug_db.py
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.db.session import SessionLocal
from app.models.models import Document, Page, Extraction


def check_database():
    db = SessionLocal()
    try:
        print("=== DATABASE CONTENT CHECK ===")

        # Check documents
        docs = db.query(Document).all()
        print(f"Documents found: {len(docs)}")

        for doc in docs:
            print(f"\nDocument ID: {doc.id}")
            print(f"Filename: {doc.filename}")
            print(f"Checksum: {doc.checksum[:20]}...")

            # Check pages for this document
            pages = db.query(Page).filter_by(document_id=doc.id).all()
            print(f"Pages: {len(pages)}")

            for page in pages:
                print(f"  Page {page.page_number}:")
                print(f"  Image path: {page.image_path}")
                print(f"  OCR confidence: {page.ocr_confidence}")

                # Check actual text content
                if page.ocr_json:
                    text_data = page.ocr_json.get("text", [])
                    if text_data:
                        if isinstance(text_data, list) and len(text_data) > 0:
                            text_preview = str(text_data[0])[:200]
                            print(f"  Text preview: {text_preview}...")
                        else:
                            print(f"  Text data type: {type(text_data)}")
                    else:
                        print("  No text data found")
                else:
                    print("  No OCR JSON found")

            # Check extractions
            extractions = db.query(Extraction).filter_by(document_id=doc.id).all()
            print(f"Extractions: {len(extractions)}")

            for ext in extractions:
                print(f"  Extraction ID: {ext.id}")
                print(f"  Type: {ext.type}")
                print(f"  Payload: {ext.payload}")

        if len(docs) == 0:
            print("No documents found in database!")

    except Exception as e:
        print(f"Database error: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    check_database()
