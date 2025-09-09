# app/tasks.py
from app.celery_app import celery_app
from app.ingestion.ingest import ingest_pdf
from app.orchestration.graph import build_graph

graph = build_graph()

@celery_app.task
def process_pdf(path: str, doc_type: str = "invoice"):
    doc_id = ingest_pdf(path)
    state = {"document_id": doc_id, "doc_type": doc_type, "text":"", "extraction":{}, "validation_errors":[]}
    graph.invoke(state)
    return {"document_id": doc_id}
