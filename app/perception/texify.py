# app/perception/texify.py
def ocr_to_text(ocr_json):
    print(f"DEBUG: ocr_json type: {type(ocr_json)}")
    print(f"DEBUG: ocr_json content: {ocr_json}")

    if not isinstance(ocr_json, dict):
        print("DEBUG: Not a dict, returning empty")
        return ""

    text_data = ocr_json.get("text", [])
    print(f"DEBUG: text_data type: {type(text_data)}, content: {text_data}")

    if isinstance(text_data, list):
        if len(text_data) > 0:
            # Handle single long text (bypass method)
            if len(text_data) == 1 and isinstance(text_data[0], str):
                result = text_data[0]
                print(f"DEBUG: Returning single text, length: {len(result)}")
                return result
            # Handle list of words
            else:
                result = " ".join([str(item) for item in text_data if item])
                print(f"DEBUG: Joining words, result length: {len(result)}")
                return result
        else:
            print("DEBUG: Empty text list")
            return ""
    elif isinstance(text_data, str):
        print(f"DEBUG: Direct string, length: {len(text_data)}")
        return text_data
    else:
        print(f"DEBUG: Unexpected text_data type: {type(text_data)}")
        return ""
