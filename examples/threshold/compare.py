# SPDX-License-Identifier: MIT
"""Replay the Section 3 GeneCards comparison on authorized local inputs."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
STAGES = ("S14.merge_disease_gene_symbols.py", "S15.validate_human_genes.py", "S16.plot_venn_diagram.py")
INPUTS = ("S12.全部GeneSymbol汇总.xlsx", "S13.疾病靶点.xlsx", "S14.GeneCards.csv",
          "cashe/Homo_sapiens.gene_info.gz")
INTERSECTION = "S16.Venn图-药物vs疾病.xlsx"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", required=True, type=Path, help="Directory with the archived inputs and NCBI reference cache")
    parser.add_argument("--out", required=True, type=Path, help="New private directory for both runs and the log")
    args = parser.parse_args()
    from openpyxl import load_workbook

    for name in INPUTS:
        if not (args.inputs / name).is_file():
            parser.error(f"Missing input: {name}. See DATA_ACQUISITION.md.")
    args.out.mkdir(mode=0o700, parents=True, exist_ok=False)
    inputs = {name: digest(args.inputs / name) for name in INPUTS}
    log = {"started_utc": datetime.now(timezone.utc).isoformat(), "inputs_sha256": inputs,
           "code_sha256": {p.name: digest(p) for p in [Path(__file__), *(ROOT / s for s in STAGES)]},
           "python": platform.python_version(),
           "packages": {p: version(p) for p in ("openpyxl", "matplotlib", "matplotlib-venn")},
           "runs": []}
    try:
        for cutoff in (30, 31):
            branch = args.out / f"cutoff-{cutoff}"
            branch.mkdir()
            for name in INPUTS:
                (branch / name).parent.mkdir(exist_ok=True)
                copy = shutil.copyfile(args.inputs / name, branch / name)
                if digest(copy) != inputs[name]:
                    raise ValueError(f"Input changed while copying: {name}")
            run = {"cutoff": cutoff, "commands": []}
            log["runs"].append(run)
            for stage in STAGES:
                command = [sys.executable, str(ROOT / stage)]
                if stage == STAGES[0]:
                    command.extend(["--gc-cutoff", str(cutoff)])
                run["commands"].append([stage, *command[2:]])
                with (branch / (stage + ".log")).open("w", encoding="utf-8") as stream:
                    subprocess.run(command, cwd=branch, stdout=stream, stderr=subprocess.STDOUT, check=True)
            book = load_workbook(branch / INTERSECTION, read_only=True, data_only=True)
            try:
                sheet = book["交集基因(核心靶点)"]
                genes = {row[0] for row in sheet.iter_rows(min_row=2, values_only=True) if row[0]}
                stats = dict(book["统计"].values)
                if len(genes) != stats["交集(核心靶点)"]:
                    raise ValueError("The intersection list and summary count disagree.")
            finally:
                book.close()
            run["intersection"] = len(genes)
            run["outputs_sha256"] = {p.name: digest(p) for p in sorted(branch.glob("S*"))
                                     if p.name not in INPUTS and p.suffix in (".xlsx", ".png")}
            print(f"GeneCards cutoff {cutoff}: {len(genes)} intersecting genes", flush=True)
        log["status"] = "complete"
    except Exception as exc:
        log.update(status="failed", error=str(exc))
        raise
    finally:
        log["finished_utc"] = datetime.now(timezone.utc).isoformat()
        (args.out / "provenance.json").write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n",
                                                  encoding="utf-8")


if __name__ == "__main__":
    main()
