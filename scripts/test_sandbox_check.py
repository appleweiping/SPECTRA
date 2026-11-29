"""The syntax-tree sandbox check rejects the same unsafe constructs as the regex but not words in strings/comments.

  PYTHONPATH=. python3 -m pytest -q scripts/test_sandbox_check.py
"""
from spectra.agent.sandbox_worker import forbidden_construct

OK_ONLY_FOR_AST = [
    'n = Netlist("input output vdd vss")\n',
    '# open-loop gain of the input stage\nx = 1\n',
    'def design(p, lut, spec):\n    """compile the netlist; vars are microns"""\n    return None, {}\n',
    'node = "vars"\n',
]
REJECT_BOTH = [
    'import os\n',
    'from math import pi\n',
    'x = input()\n',
    'f = open("x")\n',
    'eval("1")\n',
    'y = ().__class__.__bases__\n',
    '__import__("os")\n',
    'g = getattr(np, "load")\n',
    'z = f"{open(1)}"\n',
    'def input(x):\n    return x\n',
    'def f(open=1):\n    return open\n',
]
ACCEPT_BOTH = [
    'def design(p, lut, spec):\n    n = Netlist("vin vout vdd vss")\n    return n, {"gain_db": 40.0}\n',
    'x = np.sqrt(2) * math.pi\n',
    'PARAMS = {"w_input": (1e-6, 1e-7, 1e-5)}\n',
]


def test_ast_accepts_words_in_strings_and_comments():
    for src in OK_ONLY_FOR_AST:
        assert forbidden_construct(src, "regex") is not None, src
        assert forbidden_construct(src, "ast") is None, src


def test_both_reject_unsafe_constructs():
    for src in REJECT_BOTH:
        assert forbidden_construct(src, "regex") is not None, src
        assert forbidden_construct(src, "ast") is not None, src


def test_both_accept_plain_programs():
    for src in ACCEPT_BOTH:
        assert forbidden_construct(src, "regex") is None, src
        assert forbidden_construct(src, "ast") is None, src


def test_default_is_regex(monkeypatch):
    monkeypatch.delenv("SPECTRA_SANDBOX_CHECK", raising=False)
    assert forbidden_construct('n = "input"\n') is not None
