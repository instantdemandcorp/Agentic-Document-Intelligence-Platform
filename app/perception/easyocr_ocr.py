# app/perception/easyocr_ocr.py
import easyocr
from functools import lru_cache

@lru_cache(maxsize=1)
def get_reader():
    # Disable GPU by default for simpler setup; set gpu=True if CUDA is available
    return easyocr.Reader(['en'], gpu=False)

def ocr_image(img_path: str):
    """
    Returns:
      ocr_json: {"text": [...], "results": [ [bbox, text, conf], ... ] }
      avg_conf: float
    """
    reader = get_reader()
    results = reader.readtext(img_path, detail=1, paragraph=False)
    texts, confs = [], []
    for item in results:
        if len(item) == 3:
            bbox, text, conf = item
        else:
            # some versions return 4-tuple (bbox, text, conf, etc.)
            bbox, text, conf = item, item[11], item[12]
        texts.append(text)
        try:
            confs.append(float(conf))
        except Exception:
            pass
    avg_conf = sum(confs)/len(confs) if confs else 0.0
    return {"text": texts, "results": results}, avg_conf
