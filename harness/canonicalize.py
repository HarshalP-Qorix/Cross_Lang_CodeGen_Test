
import json

def canonicalize_json(s: str):
    # expects a JSON-like string; attempt to parse with json
    # Here our runners already produce JSON; if needed, relax/strip
    obj = json.loads(s)
    def sort(obj):
        if isinstance(obj, dict):
            return {k: sort(obj[k]) for k in sorted(obj.keys())}
        if isinstance(obj, list):
            return [sort(x) for x in obj]
        if isinstance(obj, float):
            # control precision if desired; keep as-is here
            return obj
        return obj
    return sort(obj)
