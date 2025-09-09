# app/validation/rules.py
def validate_invoice(inv: dict):
    errs = []
    if "total_amount" in inv:
        try:
            float(inv["total_amount"])
        except Exception:
            errs.append({"field":"total_amount", "code":"not_number"})
    if "line_items" in inv and isinstance(inv["line_items"], list):
        s = 0.0
        for li in inv["line_items"]:
            amt = li.get("amount")
            try:
                s += float(amt)
            except Exception:
                errs.append({"field":"line_items.amount","code":"not_number"})
        try:
            tot = float(inv.get("total_amount", 0))
            if abs(tot - s) > 0.01:
                errs.append({"field":"total_amount","code":"mismatch_sum","expected":s,"observed":tot})
        except Exception:
            pass
    return errs
