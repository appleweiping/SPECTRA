"""Executes a design program for one or more parameter sets. Invoked as a subprocess:
    python -m spectra.agent.sandbox_worker <program.py> <jobs.json> <out.json>
jobs.json: {"spec": {...}, "params": [ {name: value}, ... ] }  (empty dict -> PARAMS initial values)
"""
import ast, json, math, os, re, sys, traceback

import numpy as np

from spectra.agent import dsl


SAFE_BUILTINS = {k: __builtins__[k] if isinstance(__builtins__, dict) else getattr(__builtins__, k)
                 for k in ["abs", "min", "max", "sum", "round", "range", "len", "enumerate", "zip", "float", "int",
                           "bool", "str", "dict", "list", "tuple", "set", "sorted", "reversed", "any", "all", "map",
                           "filter", "isinstance", "hasattr", "pow", "divmod", "print", "repr", "format", "object",
                           "staticmethod", "property", "super", "callable", "iter", "next", "slice", "complex",
                           "__build_class__", "ValueError", "Exception", "ZeroDivisionError", "KeyError", "IndexError",
                           "TypeError", "NameError", "AttributeError", "RuntimeError", "ArithmeticError", "OverflowError",
                           "AssertionError", "StopIteration", "LookupError", "NotImplementedError", "True", "False", "None"]
                 if (k in __builtins__ if isinstance(__builtins__, dict) else hasattr(__builtins__, k))}
FORBIDDEN = re.compile(r"\b(import|open|exec|eval|compile|globals|locals|getattr|setattr|delattr|vars|breakpoint|input)\b"
                       r"|__(import|builtins|class|subclasses|globals|code|dict|bases|mro|loader|spec|getattribute)__")
# The regex above also matches these words inside strings and comments (a node named "input", a comment about the
# "open-loop" gain), so it rejects valid programs.  SPECTRA_SANDBOX_CHECK=ast checks the syntax tree instead: it rejects
# import statements, the banned names used as identifiers and the banned dunder attributes, and nothing else.  Every
# program the regex accepts is accepted by the tree check (each construct it rejects contains a regex match), so the
# two modes differ only on programs the regex rejected.  The pre-registered matrices run the default (regex) mode.
BANNED_NAMES = {"open", "exec", "eval", "compile", "globals", "locals", "getattr", "setattr", "delattr", "vars",
                "breakpoint", "input", "__import__", "__builtins__"}
BANNED_DUNDERS = {f"__{w}__" for w in ("import", "builtins", "class", "subclasses", "globals", "code", "dict", "bases",
                                       "mro", "loader", "spec", "getattribute")}


def forbidden_construct(src: str, mode: str | None = None):
    """Return the first forbidden construct in ``src`` (a short description) or None."""
    mode = mode or os.environ.get("SPECTRA_SANDBOX_CHECK", "regex")
    if mode != "ast":
        bad = FORBIDDEN.search(src)
        return bad.group(0) if bad else None
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return None                      # compile() below reports the syntax error with its usual traceback
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            return f"import (line {node.lineno})"
        if isinstance(node, ast.Name) and node.id in BANNED_NAMES:
            return f"{node.id} (line {node.lineno})"
        if isinstance(node, ast.Attribute) and node.attr in BANNED_DUNDERS:
            return f"{node.attr} (line {node.lineno})"
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name in BANNED_NAMES:
            return f"{node.name} (line {node.lineno})"
        if isinstance(node, ast.arg) and node.arg in BANNED_NAMES:
            return f"{node.arg} (line {node.lineno})"
    return None


API_HINT = ("\n[API reminder] design(p, lut, spec) must return (Netlist, predictions). Size devices with "
            "lut.size(dev, gm_id, L, Id, vds=..., vsb=...) -> DevOP (fields W, L, Id, gm_id, vgs, vth, vdsat, gm, gds, "
            "cgg, cgd, cdd, ft, intrinsic_gain); n = Netlist('port1 port2 ...'); n.dev(name, d, g, s, b, op, m=1); "
            "n.M(name, d, g, s, b, 'nfet'|'pfet', W, L, m=1); n.Q/n.R/n.C. PARAMS = {name: (init, lo, hi)}.")


def main(prog_path, jobs_path, out_path):
    src = open(prog_path).read()
    jobs = json.load(open(jobs_path))
    bad = forbidden_construct(src)
    if bad:
        json.dump({"ok": False, "error": f"forbidden construct '{bad}': programs may not import modules or use "
                   f"I/O/introspection. Pre-imported names: math, np, Netlist, par, db, PI, UT; the gm/Id sizer is the "
                   f"`lut` argument of design(p, lut, spec): lut.size(dev, gm_id, L, Id, vds, vsb)."}, open(out_path, "w"))
        return
    ns = {"__builtins__": SAFE_BUILTINS, "__name__": "design_program", "math": math, "np": np, "Netlist": dsl.Netlist,
          "par": dsl.par, "db": dsl.db, "PI": dsl.PI, "UT": dsl.UT}
    out = {"ok": True, "results": []}
    try:
        exec(compile(src, "design_program.py", "exec"), ns)
        norm = {}
        for k, v in ns["PARAMS"].items():
            if isinstance(v, (int, float)):
                norm[k] = [float(v), float(v), float(v)]        # scalar -> fixed (not refinable)
            else:
                v = list(v)
                norm[k] = [float(v[0]), float(v[1] if len(v) > 1 else v[0]), float(v[2] if len(v) > 2 else v[0])]
        params0 = {k: v[0] for k, v in norm.items()}
        out["PARAMS"] = norm
    except Exception:
        out["ok"] = False
        out["error"] = traceback.format_exc(limit=3)[-2500:] + API_HINT
        json.dump(out, open(out_path, "w")); return
    if jobs.get("mode") == "lift":
        _run_lift(ns, params0, norm, jobs, out)
        json.dump(out, open(out_path, "w"), default=float)
        return
    for ps in jobs["params"]:
        # Keep provenance per parameter set.  A program may call ``lut.at``
        # while checking corners, so the facade shares one record list with
        # its derived LUTs for this job only.
        lut = dsl.LUT()
        p = dict(params0); p.update(ps)
        try:
            res = ns["design"](p, lut, jobs.get("spec", {}))
            net, pred = (res if isinstance(res, tuple) else (res, {}))
            text = net.text() if hasattr(net, "text") else str(net)
            pred = {k: (float(v) if isinstance(v, (int, float, np.floating)) and math.isfinite(float(v)) else None)
                    for k, v in (pred or {}).items()}
            usage = net.usage() if hasattr(net, "usage") else {"intent_devices": 0, "explicit_devices": 0}
            stats = {"param_count": len(norm), "intent_calls": len(lut.intent_records),
                     "intent_records": lut.intent_records, **usage}
            total_devices = stats["intent_devices"] + stats["explicit_devices"]
            stats["intent_fraction"] = (stats["intent_devices"] / total_devices) if total_devices else 0.0
            stats["intent_compliant"] = bool(stats["intent_calls"] and stats["intent_devices"])
            out["results"].append({"ok": True, "netlist": text, "pred": pred, "params": p,
                                    "program_stats": stats})
        except Exception:
            out["results"].append({"ok": False, "error": traceback.format_exc(limit=4)[-2500:] + API_HINT, "params": p})
    json.dump(out, open(out_path, "w"), default=float)


LIFT_HINT = ("\n[API reminder] lift(p, lut, spec) must return (x, predictions) where x maps EVERY template "
             "variable name to a number. Size devices with lut.size(dev, gm_id, L, Id, vds=..., vsb=...) -> DevOP "
             "(fields W, L, Id, gm_id, vgs, vth, vdsat, gm, gds, cgg, cgd, cdd, ft, intrinsic_gain). "
             "PARAMS = {name: (init, lo, hi)}.")


def _run_lift(ns, params0, norm, jobs, out):
    """Evaluate a fixed-topology intent-lifting program for each parameter set."""
    if "lift" not in ns:
        out["ok"] = False
        out["error"] = "program defines no lift(p, lut, spec) function" + LIFT_HINT
        return
    names = list(jobs.get("variables", []))
    for ps in jobs["params"]:
        lut = dsl.LUT()
        p = dict(params0); p.update(ps)
        try:
            res = ns["lift"](p, lut, jobs.get("spec", {}))
            x, pred = (res if isinstance(res, tuple) else (res, {}))
            if not isinstance(x, dict):
                raise TypeError("lift() must return a dict of template variables as its first value")
            xx = {}
            for k, v in x.items():
                fv = float(v)
                if not math.isfinite(fv):
                    raise ValueError(f"template variable {k} is not finite")
                xx[str(k)] = fv
            missing = [n for n in names if n not in xx]
            pred = {k: (float(v) if isinstance(v, (int, float, np.floating)) and math.isfinite(float(v)) else None)
                    for k, v in (pred or {}).items()}
            stats = {"param_count": len(norm), "intent_calls": len(lut.intent_records),
                     "intent_records": lut.intent_records, "missing": missing}
            out["results"].append({"ok": True, "x": xx, "pred": pred, "params": p, "program_stats": stats})
        except Exception:
            out["results"].append({"ok": False, "error": traceback.format_exc(limit=4)[-2500:] + LIFT_HINT,
                                   "params": p})


if __name__ == "__main__":
    main(*sys.argv[1:4])
