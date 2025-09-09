# app/models/models.py
from sqlalchemy import Column, Integer, String, Float, JSON, ForeignKey, LargeBinary, DateTime, Text
from sqlalchemy.orm import relationship
from app.db.session import Base
from datetime import datetime

class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True)
    filename = Column(String, index=True)
    mimetype = Column(String)
    checksum = Column(String, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Page(Base):
    __tablename__ = "pages"
    id = Column(Integer, primary_key=True)
    document_id = Column(Integer, ForeignKey("documents.id"))
    page_number = Column(Integer)
    image_path = Column(String)
    ocr_json = Column(JSON, nullable=True)
    ocr_confidence = Column(Float, nullable=True)
    document = relationship("Document", backref="pages")

class Extraction(Base):
    __tablename__ = "extractions"
    id = Column(Integer, primary_key=True)
    document_id = Column(Integer, ForeignKey("documents.id"))
    type = Column(String)  # "invoice" | "contract" | "compliance"
    payload = Column(JSON)
    confidence = Column(Float)
    model = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    document = relationship("Document")

class ValidationEvent(Base):
    __tablename__ = "validation_events"
    id = Column(Integer, primary_key=True)
    extraction_id = Column(Integer, ForeignKey("extractions.id"))
    status = Column(String)  # "pass" | "fail" | "corrected"
    details = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

class LineageEdge(Base):
    __tablename__ = "lineage_edges"
    id = Column(Integer, primary_key=True)
    src = Column(String)     # e.g., "page:12:bbox:10,20,30,40"
    dst = Column(String)     # e.g., "extraction:45:field:total_amount"
    relation = Column(String) # "derived_from" | "validated_by"
    edge_metadata = Column(JSON)  # Changed from 'metadata' to 'edge_metadata'
