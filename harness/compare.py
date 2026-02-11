
from math import isclose

def compare_json(a, b):
    diffs = []
    def walk(x, y, path=''):
        if type(x) != type(y):
            diffs.append({'path': path, 'a_type': str(type(x)), 'b_type': str(type(y)), 'kind': 'type_mismatch'})
            return
        if isinstance(x, dict):
            ax, ay = set(x.keys()), set(y.keys())
            for k in sorted(ax - ay): diffs.append({'path': f"{path}.{k}" if path else k, 'kind': 'missing_in_b'})
            for k in sorted(ay - ax): diffs.append({'path': f"{path}.{k}" if path else k, 'kind': 'missing_in_a'})
            for k in sorted(ax & ay): walk(x[k], y[k], f"{path}.{k}" if path else k)
        elif isinstance(x, list):
            if len(x) != len(y):
                diffs.append({'path': path, 'kind': 'len_mismatch', 'a_len': len(x), 'b_len': len(y)})
            for i,(xi,yi) in enumerate(zip(x,y)):
                walk(xi, yi, f"{path}[{i}]")
        elif isinstance(x, float):
            if not isclose(x, y, rel_tol=1e-9, abs_tol=1e-6):
                diffs.append({'path': path, 'kind': 'float_mismatch', 'a': x, 'b': y})
        else:
            if x != y:
                diffs.append({'path': path, 'kind': 'value_mismatch', 'a': x, 'b': y})
    walk(a,b)
    return {'mismatch_count': len(diffs), 'diffs': diffs}
