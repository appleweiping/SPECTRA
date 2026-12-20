"""Build a clean, whitelisted, double-blind anonymized supplementary archive from the working tree.

  PYTHONPATH=. python3 scripts/make_supplementary.py [out.tar.gz] [--review|--lite]

--review (default) omits binary lookup tables data/lut/*.npz (regenerated via scripts/gen_lut.py).
--lite additionally omits raw cell logs and LLM response caches for rapid inspection.
Sanitizes git commit hashes inside archived raw cell evidence blocks on the fly without modifying tracked raw JSONs on disk.
"""
from __future__ import annotations

import argparse
import gzip
import io
import os
import re
import tarfile
from pathlib import Path

from spectra.paths import ROOT

WHITELIST_SCRIPTS = {
    "aggregate_c27.py", "aggregate_h27.py", "appendix_profiles.py", "assemble_bench.py",
    "bench_stats.py", "build_analoggym_tasks.py", "build_bench.py", "build_controls.py",
    "build_heldout.py", "build_sizing_track.py", "c27_figures.py", "c27_numbers.py",
    "check_code_equivalence.py", "corner_forecast_eval.py", "designer_tasks.py", "e4_tests.py",
    "explore_templates.py", "factorial_f.py", "fault_injection.py", "gen_lut.py",
    "h27_analyses.py", "h27_progress.py", "h27_tables.py", "make_croissant.py",
    "make_figure_assets.py", "make_framework_figure.py", "make_mc_models.py", "make_subset.py",
    "make_teaser_figure_2027.py", "mc_yield_h27.py", "protocol_study.py", "qualitative_examples.py",
    "run_analog_gym_pvt.py", "run_bench.py", "sandbox_secondary.py", "smoke_contracts.py",
    "test_sandbox_check.py",
}

WHITELIST_RAW_DIRS = {
    "H27_FIX", "H27_E2E", "H27_FIXABL_A", "H27_FIXABL_P", "H27_E2EABL",
    "H27_BB_FT", "H27_BB_E2E", "H27_NATPVT", "H27_NATFULL", "H27_NATCLASSIC",
    "H27_NATTTGATE", "H27_SBX_FT", "H27_SBX_E2E", "AG_FIX", "AG_FIX_AST", "dev", "E1",
}

WHITELIST_RESULT_FILES = {
    "ag_compute_totals.json", "code_equivalence.md", "corner_forecast_eval_h27.json",
    "E4_summary.json", "factorial_f.json", "protocol_study.json",
}

COMMIT_RE = re.compile(rb'("code_commit"\s*:\s*")([0-9a-f]{7,40})(")')
IDENT_RE = re.compile(rb"github\.com/(?!google/skywater-pdk|CODA-Team/AnalogGym|Computing-Intelligent-Decision-Team/AnalogGym-Opt)[A-Za-z0-9_.-]+/SPECTRA|appleweiping|Weiping\s+Yan", re.I)


def collect_files(mode: str) -> list[tuple[Path, str]]:
    items: list[tuple[Path, str]] = []

    def add(p: Path, arc: str | None = None):
        if p.is_file():
            rel = arc or p.relative_to(ROOT).as_posix()
            items.append((p, rel))

    add(ROOT / "LICENSE")
    add(ROOT / "README.md")
    add(ROOT / "docs" / "EVALUATION_PROTOCOL.md")
    add(ROOT / "docs" / "SPECTRA_BENCH_DATASHEET.md")

    for p in sorted((ROOT / "spectra").rglob("*.py")):
        if "__pycache__" not in p.parts:
            add(p)

    for name in sorted(WHITELIST_SCRIPTS):
        add(ROOT / "scripts" / name)

    for p in sorted((ROOT / "pdk" / "sky130").rglob("*")):
        if p.is_file():
            add(p)

    for p in sorted((ROOT / "data" / "bench").iterdir()):
        if p.is_file() and p.suffix in {".json", ".jsonl"}:
            add(p)

    for p in sorted((ROOT / "data" / "external" / "analoggym").rglob("*")):
        if p.is_file():
            add(p)

    if mode == "full":
        for p in sorted((ROOT / "data" / "lut").glob("*.npz")):
            add(p)

    for p in sorted((ROOT / "paper" / "shared").rglob("*")):
        if p.is_file() and not p.name.startswith("test_"):
            add(p)

    comp_pdf = ROOT / "paper" / "submission" / "spectra_icml2027.pdf"
    if comp_pdf.is_file():
        add(comp_pdf, "companion_manuscript/spectra_companion_2027.pdf")

    for p in sorted((ROOT / "results").iterdir()):
        if p.is_file() and (p.name.startswith("h27_") or p.name in WHITELIST_RESULT_FILES):
            add(p)

    if mode != "lite":
        raw_root = ROOT / "results" / "raw"
        for dname in sorted(WHITELIST_RAW_DIRS):
            dpath = raw_root / dname
            if dpath.is_dir():
                for p in sorted(dpath.rglob("*.json")):
                    add(p)
        cache_root = ROOT / "data" / "llm_cache"
        if cache_root.is_dir():
            for p in sorted(cache_root.rglob("*.json")):
                add(p)

    return items


def sanitize_bytes(rel: str, data: bytes) -> bytes:
    if rel.startswith("results/raw/") and rel.endswith(".json"):
        data = COMMIT_RE.sub(rb'\1anonymized-freeze-tree\3', data)
    if not rel.endswith((".pdf", ".png", ".npz")):
        m = IDENT_RE.search(data)
        if m:
            raise RuntimeError(f"Identifying string {m.group(0)!r} detected in {rel}")
    return data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?", default=str(ROOT / "paper" / "submission" / "spectra_supplementary.tar.gz"))
    ap.add_argument("--review", action="store_true", help="omit binary lookup tables (default)")
    ap.add_argument("--lite", action="store_true", help="also omit raw cell JSONs and LLM caches")
    ap.add_argument("--full", action="store_true", help="include binary lookup tables")
    a = ap.parse_args()
    mode = "lite" if a.lite else ("full" if a.full else "review")
    out_path = Path(a.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    files = collect_files(mode)

    with open(out_path, "wb") as raw_fh:
        with gzip.GzipFile(filename="spectra_supplementary.tar", mode="wb", compresslevel=6, mtime=0, fileobj=raw_fh) as gz:
            with tarfile.open(mode="w", fileobj=gz) as tf:
                for src, rel in files:
                    data = sanitize_bytes(rel, src.read_bytes())
                    ti = tarfile.TarInfo(name=f"spectra-supplementary/{rel}")
                    ti.size = len(data)
                    ti.mtime = 0
                    ti.mode = 0o644
                    ti.uid = ti.gid = 0
                    ti.uname = ti.gname = "anonymous"
                    tf.addfile(ti, io.BytesIO(data))

    size_mb = os.path.getsize(out_path) / (1024 * 1024)
    print(f"wrote {out_path} ({size_mb:.2f} MB, {len(files)} members, mode={mode})")


if __name__ == "__main__":
    main()
