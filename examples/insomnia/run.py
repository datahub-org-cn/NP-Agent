# SPDX-License-Identifier: MIT
"""Run Xiaoyao–insomnia from the saved drug gene table to a ranked core list."""
import argparse
from contextlib import closing
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import sys

from openpyxl import Workbook, load_workbook

ROOT = Path(__file__).resolve().parents[2]
OT = "S13.疾病靶点.xlsx"
PPI = "S18.STRING-PPI-score700.xlsx"
REFERENCE = {"intersection": (140, "1966f49887c476787618c3e2a62d83d1f75b7281cd9cf8e85b91a9b422d5db6a"),
             "core": (12, "d1932dc7b046394206b5957b4b1fa38fc425d307cedb8d7e9bfcbc6864b4ac17")}


def check(directory):
    with closing(load_workbook(directory / "S16.Venn图-药物vs疾病.xlsx", read_only=True)) as book:
        intersection = [r[0] for r in book["交集基因(核心靶点)"].iter_rows(min_row=2, values_only=True)]
    with closing(load_workbook(directory / "S19.核心基因.xlsx", read_only=True)) as book:
        rows = iter(book["核心基因评分"].values)
        columns = next(rows)
        gene, flag = columns.index("基因"), columns.index("最终核心(D=A∩C)")
        core = [r[gene] for r in rows if r[flag] == "是"]
    for key, genes in (("intersection", intersection), ("core", core)):
        digest = sha256("".join(g + "\n" for g in sorted(genes)).encode()).hexdigest()
        if (len(genes), digest) != REFERENCE[key] or len(genes) != len(set(genes)):
            raise ValueError(f"{key}: {len(genes)} symbols, identities differ from the November 2026 reference")
        print(f"PASS {key}: {len(genes)} matching symbols")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    replay = modes.add_parser("run", help="Run the insomnia example in a fresh private directory")
    replay.add_argument("--inputs", type=Path, required=True)
    replay.add_argument("--out", type=Path, required=True)
    replay.add_argument("--snapshots", action="store_true", help="Supply the insomnia S13 and score-700 S18 workbooks locally")
    modes.add_parser("check", help="Check exact reference gene identities").add_argument("directory", type=Path)
    args = parser.parse_args()
    if args.mode == "check":
        check(args.directory)
        return
    names = ["S12.全部GeneSymbol汇总.xlsx", "S14.GeneCards.csv", "cashe/Homo_sapiens.gene_info.gz"]
    if args.snapshots:
        names.extend([OT, PPI])
    for name in names:
        if not (args.inputs / name).is_file():
            parser.error(f"Missing input: {name}")
    with (args.inputs / "S14.GeneCards.csv").open(encoding="utf-8-sig") as f:
        if "insomnia" not in f.readline().lower():
            parser.error("Use the original GeneCards insomnia export with its query title.")
    if args.snapshots:
        with closing(load_workbook(args.inputs / OT, read_only=True)) as book:
            if list(book["数据说明"].values)[1][1] != "MONDO_0013600":
                parser.error("The Open Targets snapshot must identify MONDO_0013600.")
    args.out.mkdir(parents=True, mode=0o700, exist_ok=False)
    for name in names:
        target = args.out / name
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(args.inputs / name, target)
    book = Workbook()
    book.active.append(["Disease", "Open Targets ID"])
    book.active.append(["insomnia", "MONDO_0013600"])
    book.save(args.out / "S13疾病.xlsx")
    for num, options in [(13, []), (14, ["--gc-cutoff", "31", "--disease-label", "insomnia"]),
                         (15, []), (16, []), (18, ["--score", "700"]), (19, ["--no-cytoscape"])]:
        if args.snapshots and num in (13, 18):
            continue
        subprocess.run([sys.executable, str(next(ROOT.glob(f"S{num}.*.py"))), *options], cwd=args.out, check=True)
    if args.snapshots:
        check(args.out)


if __name__ == "__main__":
    main()
