# SPDX-License-Identifier: MIT
"""Verify the archived Xiaoyao intersection and core targets, or replay the workflow offline."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from string_confidence import update_snapshot_labels

REFERENCE = json.loads((HERE / "case-reference.json").read_text(encoding="utf-8"))
OT = "S13.疾病靶点.xlsx"
INTERSECTION = "S16.Venn图-药物vs疾病.xlsx"
RANKING = "S19.核心基因.xlsx"


def gene_column(path, sheet, column, selected_by=None):
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = iter(book[sheet].values)
        header = next(rows)
        gene = header.index(column)
        flag = header.index(selected_by) if selected_by else None
        return [str(row[gene]).strip() for row in rows
                if row[gene] and (flag is None or row[flag] == "是")]
    finally:
        book.close()


def check_genes(label, genes):
    ref = REFERENCE["results"][label]
    encoded = "".join(gene + "\n" for gene in sorted(genes)).encode("utf-8")
    if len(genes) != len(set(genes)) or len(genes) != ref["count"]:
        raise ValueError(f"{label}: expected {ref['count']} unique genes, found {len(set(genes))} in {len(genes)} rows")
    if hashlib.sha256(encoded).hexdigest() != ref["sha256"]:
        raise ValueError(f"{label}: gene identities differ from the archived worksheet")
    print(f"PASS  {label}: {len(genes)} distinct symbols match the archived worksheet", flush=True)


def check_outputs(directory):
    check_genes("intersection", gene_column(directory / INTERSECTION, "交集基因(核心靶点)", "Gene symbol"))
    check_genes("core targets", gene_column(directory / RANKING, "核心基因评分", "基因", "最终核心(D=A∩C)"))


def check_file(path, name=None):
    if hashlib.sha256(path.read_bytes()).hexdigest() != REFERENCE["inputs"][name or path.name]:
        raise ValueError(f"{path.name}: file checksum differs from the historical input")


def replay(inputs, out):
    sources = {name: (ROOT if name == OT else inputs) / name for name in REFERENCE["inputs"]}
    for name, source in sources.items():
        check_file(source, name)
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    for name, source in sources.items():
        copy = out / name
        copy.parent.mkdir(exist_ok=True)
        shutil.copyfile(source, copy)
        check_file(copy, name)
    update_snapshot_labels(out / "S18.STRING-PPI-score700.xlsx")
    commands = [
        ("S14.merge_disease_gene_symbols.py", "--gc-cutoff", "31"),
        ("S15.validate_human_genes.py",),
        ("S16.plot_venn_diagram.py",),
        ("S19.select_core_genes.py", "--input", "S18.STRING-PPI-score700.xlsx", "--no-cytoscape"),
    ]
    for stage, *options in commands:
        subprocess.run([sys.executable, str(ROOT / stage), *options], cwd=out, check=True,
                       env={**os.environ, "MPLBACKEND": "Agg", "PYTHONHASHSEED": "0"})
    check_outputs(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("bundled", help="Check the distributed Open Targets snapshot and its 652 genes")
    check = modes.add_parser("check", help="Check existing S16 and S19 workbooks against the archive")
    check.add_argument("directory", type=Path)
    run = modes.add_parser("replay", help="Run S14, S15, S16 and S19 from checksum-matched historical inputs")
    run.add_argument("--inputs", required=True, type=Path)
    run.add_argument("--out", required=True, type=Path, help="New private output directory")
    args = parser.parse_args()
    try:
        if args.mode == "bundled":
            check_file(ROOT / OT)
            check_genes("Open Targets", gene_column(ROOT / OT, "靶点详情", "Gene symbol"))
        elif args.mode == "check":
            check_outputs(args.directory)
        else:
            replay(args.inputs, args.out)
    except (OSError, KeyError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"FAIL  {error}\n")


if __name__ == "__main__":
    main()
