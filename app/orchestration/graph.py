# app/orchestration/graph.py
from typing_extensions import TypedDict
from langgraph.graph import StateGraph
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.models import Document, Page, Extraction, ValidationEvent
from app.perception.texify import ocr_to_text
from app.extraction.extract import extract_invoice, extract_contract
from app.validation.rules import validate_invoice

class DocState(TypedDict):
    document_id: int
    doc_type: str  # "invoice" or "contract"
    text: str
    extraction: dict
    validation_errors: list

def load_text(state: DocState) -> DocState:
    db: Session = SessionLocal()
    try:
        pages = db.query(Page).filter_by(document_id=state["document_id"]).order_by(Page.page_number).all()
        text = " ".join([ocr_to_text(p.ocr_json) or "" for p in pages])
        state["text"] = text
        return state
    finally:
        db.close()

def run_extract(state: DocState) -> DocState:
    if state["doc_type"] == "invoice":
        ext = extract_invoice(state["text"])
    else:
        ext = extract_contract(state["text"])
    state["extraction"] = ext
    return state

def run_validate(state: DocState) -> DocState:
    errs = []
    if state["doc_type"] == "invoice":
        errs = validate_invoice(state["extraction"])
    state["validation_errors"] = errs
    return state

def persist_results(state: DocState) -> DocState:
    db: Session = SessionLocal()
    try:
        e = Extraction(document_id=state["document_id"], type=state["doc_type"], payload=state["extraction"], confidence=1.0, model="ollama-llama3.1")
        db.add(e); db.commit(); db.refresh(e)
        ve = ValidationEvent(extraction_id=e.id, status="pass" if not state["validation_errors"] else "fail", details={"errors": state["validation_errors"]})
        db.add(ve); db.commit()
        return state
    finally:
        db.close()

def build_graph():
    builder = StateGraph(DocState)
    builder.add_node("load_text", load_text)
    builder.add_node("extract", run_extract)
    builder.add_node("validate", run_validate)
    builder.add_node("persist", persist_results)
    builder.set_entry_point("load_text")
    builder.add_edge("load_text", "extract")
    builder.add_edge("extract", "validate")
    builder.add_edge("validate", "persist")
    builder.set_finish_point("persist")
    return builder.compile()
