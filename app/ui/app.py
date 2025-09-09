# app/ui/app.py
import sys
import os
# Add path BEFORE any app imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

import streamlit as st
from app.db.session import SessionLocal
from app.models.models import Document, Extraction, Page
from app.tasks import process_pdf
from app.db.init_db import init_db
from pathlib import Path
import tempfile

init_db()
st.set_page_config(page_title="Agentic Document Intelligence", layout="wide")
st.title("Agentic Document Intelligence - Demo")

uploaded = st.file_uploader("Upload a PDF", type=["pdf"])
doc_type = st.selectbox("Document type", ["invoice","contract"])

if uploaded and st.button("Process"):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(uploaded.getbuffer())
        path = tmp.name
    st.info("Queued for processing...")
    res = process_pdf.delay(path, doc_type=doc_type)
    st.session_state["task_id"] = res.id

if "task_id" in st.session_state:
    st.write(f"Task ID: {st.session_state['task_id']}")

if st.button("Refresh results"):
    db = SessionLocal()
    try:
        docs = db.query(Document).order_by(Document.id.desc()).limit(10).all()
        for d in docs:
            st.subheader(f"Document #{d.id} - {d.filename}")
            exts = db.query(Extraction).filter_by(document_id=d.id).all()
            pages = db.query(Page).filter_by(document_id=d.id).all()
            cols = st.columns(2)
            with cols[0]:
                for p in pages[:2]:
                    if p.image_path and os.path.exists(p.image_path):
                        st.image(p.image_path, caption=f"Page {p.page_number}")
            with cols[1]:
                for e in exts:
                    st.json(e.payload)
    finally:
        db.close()
