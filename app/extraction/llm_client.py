# app/extraction/llm_client.py
import os, json, requests

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
MODEL = os.getenv("OLLAMA_MODEL", "llama3.1")


def chat_structured(system_prompt: str, user_content: str, json_schema: dict):
    # Create a prompt that explicitly requests JSON format
    schema_str = json.dumps(json_schema, indent=2)

    full_prompt = f"""{system_prompt}

User request: {user_content}

You must respond with valid JSON matching this exact schema:
{schema_str}

Return only the JSON, no other text."""

    payload = {
        "model": MODEL,
        "prompt": full_prompt,
        "stream": False,
        "options": {
            "temperature": 0.1,
            "top_p": 0.9
        }
    }

    print(f"DEBUG: Calling Ollama with model {MODEL}")
    print(f"DEBUG: Prompt length: {len(full_prompt)}")

    try:
        r = requests.post(f"{OLLAMA_HOST}/api/generate", json=payload, timeout=120)
        r.raise_for_status()
        data = r.json()

        response_text = data.get("response", "").strip()
        print(f"DEBUG: Raw Ollama response: {response_text}")

        # Try to extract JSON from the response
        try:
            # Look for JSON object in the response
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1

            if start_idx >= 0 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx]
                parsed = json.loads(json_str)
                print(f"DEBUG: Successfully parsed JSON: {parsed}")
                return parsed
            else:
                print("DEBUG: No JSON found in response")
                return create_empty_response(json_schema)

        except json.JSONDecodeError as e:
            print(f"DEBUG: JSON parse error: {e}")
            print(f"DEBUG: Attempted to parse: {response_text}")
            return create_empty_response(json_schema)

    except Exception as e:
        print(f"DEBUG: Ollama request error: {e}")
        return create_empty_response(json_schema)


def create_empty_response(schema):
    """Create an empty response matching the schema structure"""
    props = schema.get("properties", {})
    result = {}

    for key, prop in props.items():
        if prop.get("type") == "string":
            result[key] = ""
        elif prop.get("type") == "number":
            result[key] = 0
        elif prop.get("type") == "array":
            result[key] = []
        elif prop.get("type") == "object":
            result[key] = {}

    return result
