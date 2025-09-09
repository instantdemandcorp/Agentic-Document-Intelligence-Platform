# app/extraction/extract.py
from app.extraction.llm_client import chat_structured
from app.extraction.schemas import invoice_schema, contract_schema


def extract_invoice(text: str):
    print(f"DEBUG: Text being processed: {text[:500]}...")
    system_prompt = """You are an AI that extracts invoice data and returns only valid JSON. 
    Extract vendor name, total amount, currency, and line items from invoice text."""

    user_prompt = f"""Extract data from this invoice:

{text[:2000]}  # Limit text length for better processing

Focus on:
- vendor: Company name that issued the invoice
- total_amount: Final total amount (number only, no currency symbol)
- currency: Currency code (EUR, USD, etc.)
- line_items: Array of items with description and amount"""

    return chat_structured(system_prompt, user_prompt, invoice_schema)


def extract_contract(text: str):
    system_prompt = """You are an AI that extracts contract data and returns only valid JSON.
    Extract parties, dates, terms, and key information from contract text."""

    user_prompt = f"""Extract data from this contract:

{text[:2000]}

Focus on key contract elements like parties, dates, terms, obligations."""

    return chat_structured(system_prompt, user_prompt, contract_schema)
