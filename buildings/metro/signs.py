"""What a picture is made of: a short sign of the function that draws it, with everything of its own file it uses. For the kept pictures of stations.build and live.py: a picture is drawn anew when its code changed, not when another line of the file did."""
import types, hashlib


def sign(v, seen=None, deep=0):
    seen = {} if seen is None else seen
    if deep > 9: return '...'
    if isinstance(v, types.FunctionType):
        if id(v) in seen: return seen[id(v)]
        seen[id(v)] = v.__qualname__; names = set(); code = [v.__code__]
        while code: c = code.pop(); names |= set(c.co_names); code += [q for q in c.co_consts if isinstance(q, types.CodeType)]
        own = [(k, sign(v.__globals__[k], seen, deep + 1)) for k in sorted(names) if k in v.__globals__ and not isinstance(v.__globals__[k], types.ModuleType) and (getattr(v.__globals__[k], '__module__', v.__module__) in (v.__module__, None) or isinstance(v.__globals__[k], (dict, list, tuple, str, int, float)))]
        return repr((sign(v.__code__, seen, deep + 1), sign(v.__defaults__, seen, deep + 1), sign(v.__kwdefaults__, seen, deep + 1), [sign(c.cell_contents, seen, deep + 1) for c in v.__closure__ or ()], own))
    if isinstance(v, types.CodeType): return repr((v.co_code, [sign(c, seen, deep + 1) for c in v.co_consts], v.co_names))
    if isinstance(v, dict): return repr(sorted((str(k), sign(q, seen, deep + 1)) for k, q in v.items()))
    if isinstance(v, (list, tuple)): return repr([sign(q, seen, deep + 1) for q in v])
    if isinstance(v, (set, frozenset)): return repr(sorted(map(repr, v)))
    return repr(v) if isinstance(v, (int, float, str, bytes, bool, type(None))) else str(type(v))


def short(f, *more): return hashlib.sha256((sign(f) + repr(more)).encode()).hexdigest()[:12]
