# cleanup.py
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.db.session import SessionLocal
from app.models.models import Document, Extraction

db = SessionLocal()
try:
    # Delete all existing records to start fresh
    db.query(Extraction).delete()
    db.query(Document).delete()
    db.commit()
    print("Cleaned up database")
finally:
    db.close()
