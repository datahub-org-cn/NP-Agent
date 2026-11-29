# SPDX-License-Identifier: MIT
"""Run a single-formulation, single-disease analysis in a fresh directory."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
from uuid import uuid4

from openpyxl import Workbook, load_workbook
from string_confidence import update_snapshot_labels

ROOT = Path(__file__).resolve().parent
FORMULA = "S1复方表.xlsx"
DISEASE = "S13疾病.xlsx"
GC = "S14.GeneCards.csv"
# Primary stage products; secondary plots and tables are also hashed when written.
PRODUCT = {
    "2H": "S2.HERB成分表.xlsx", "2T": "S2.TCMSP成分表.xlsx",
    "3": "S3.HERB成分表-OB-DL--Lipinski.xlsx S3.TCMSP成分表-DL-OB-Lipinski.xlsx",
    "4": "S4.HERB成分表-纳入.xlsx S4.TCMSP成分表-纳入.xlsx", "5": "S5.最终纳入.xlsx",
    "6H": "S6.药物级靶点_HERB.xlsx", "6T": "S6.药物级靶点_TCMSP.xlsx",
    "7H": "S7.成分级靶点_HERB.xlsx", "7T": "S7.成分级靶点_TCMSP.xlsx",
    "8": "S8.药物级靶点_TCMSP-补全GeneSymbol.xlsx", "9": "S9.成分级靶点_TCMSP-补全GeneSymbol.xlsx",
    "10": "S10.药物靶点统计.xlsx", "11": "S11.预测靶点_SwissTargetPrediction.xlsx",
    "12": "S12.全部GeneSymbol汇总.xlsx", "13": "S13.疾病靶点.xlsx", "14": "S14.全部疾病GeneSymbol-纳入.xlsx",
    "15": "S15.人源基因校验.xlsx", "16": "S16.Venn图-药物vs疾病.xlsx", "17": "S17.中药复方调控网络数据.xlsx",
    "18": "S18.STRING-PPI-score700.xlsx", "19": "S19.核心基因.xlsx S19.核心基因列表.txt",
    "18b": "S18b.核心基因STRING-PPI-score700.xlsx", "20": "S20.GO-KEGG富集.xlsx",
    "20b": "", "21": "S21.核心基因-成分对应.xlsx",
}
DEPS = {
    "2H": [FORMULA], "2T": [FORMULA], "3": ["2H","2T"], "4": ["3"], "5": ["4"],
    "6H": [FORMULA], "6T": ["4"], "7H": ["4"], "7T": ["4"], "8": ["6T"], "9": ["7T","8"],
    "10": [FORMULA,"6H","7H","8","9"], "11": ["5","10"], "12": ["6H","7H","8","9","11"],
    "13": [DISEASE], "14": ["13",GC,DISEASE], "15": ["12","14"], "16": ["12","14","15"],
    "17": [FORMULA,DISEASE,"4","5","7H","9","11","16"], "18": ["16","14"], "19": ["18"],
    "18b": ["19"], "20": ["19","12"], "20b": ["19","20"], "21": ["19","5","4","7H","9","11"],
}
SNAPSHOTS = {"2H","2T","6H","6T","7H","7T","13","18"}
CACHES = {"4":"pubchem_cache.json", "8":"s8_gene_cache.json", "9":"s8_gene_cache.json",
          "11":"stp_predictions.json", "15":"Homo_sapiens.gene_info.gz"}


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def utc():
    return datetime.now(timezone.utc).isoformat()


def stage_script(key):
    if key.endswith(("H","T")):
        source = "herb" if key.endswith("H") else "tcmsp"
        return next(ROOT.glob(f"S{key[:-1]}.fetch_{source}_*.py"))
    return next(ROOT.glob(f"S{key}.*." + ("R" if key.startswith("20") else "py")))


def disease_label(path):
    wb = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = [r for r in wb.active.iter_rows(min_row=2, values_only=True) if any(r)]
        if len(rows) != 1 or not rows[0][0] or len(rows[0]) < 2 or not rows[0][1]:
            raise ValueError("Supply one disease name and its Open Targets identifier.")
        return str(rows[0][0]).strip(), str(rows[0][1]).strip()
    finally:
        wb.close()


def empty_predictions(path):
    # Downstream readers skip these summary sheets and read material sheets for associations.
    wb = Workbook()
    wb.active.title = "药物汇总"
    wb.active.append(["药物","成分数","有SMILES成分数","预测成功成分数","去重预测靶点数"])
    wb.create_sheet("全部靶点汇总").append(["Gene symbol","UniProt ID"])
    wb.save(path)


def run(args):
    inputs, out = args.input_dir.resolve(), args.output_dir.resolve()
    required = [FORMULA, DISEASE, GC]
    if args.source_mode == "snapshots":
        required.extend(PRODUCT[k] for k in sorted(SNAPSHOTS))
    for name in required:
        if not (inputs / name).is_file():
            raise FileNotFoundError(inputs / name)
    name, disease_id = disease_label(inputs / DISEASE)
    versions = json.loads(args.source_metadata.read_text()) if args.source_metadata else {}
    if not isinstance(versions, dict):
        raise ValueError("Source metadata must be a JSON object indexed by stage key.")
    parameters = {
        "disease_id": disease_id, "disease_name": name, "gc_cutoff": args.gc_cutoff,
        "source_mode": args.source_mode, "predict": args.predict, "string_required_score": 700,
        "python": sys.executable, "rscript": args.rscript,
        "exclude_missing": args.exclude_missing,
        "enrichment_background": "annotation" if args.annotation_background else "drug",
    }
    manifest = {
        "schema_version": 1, "run_id": str(uuid4()), "started_utc": utc(),
        "parameters": parameters, "parent": None, "agent_client": args.agent_client,
        "decision_note": args.decision_note, "source_metadata": versions,
    }
    if args.parent_run:
        parent_path = args.parent_run / "run.json"
        raw = parent_path.read_bytes()
        parent = json.loads(raw)
        if parent.get("schema_version") != 1 or not parent.get("run_id") or not isinstance(parent.get("parameters"), dict):
            raise ValueError(f"Invalid parent run manifest: {parent_path}")
        previous = parent["parameters"]
        changes = {key: {"before": previous.get(key), "after": parameters.get(key)}
                   for key in sorted(previous.keys() | parameters.keys())
                   if previous.get(key) != parameters.get(key)}
        manifest["parent"] = {"run_id": parent["run_id"], "manifest_sha256": sha256(raw).hexdigest(),
                              "parameter_changes": changes}
    request = args.request_file.read_bytes() if args.request_file else None
    if request is not None:
        request.decode("utf-8")
        manifest["request"] = {"file": "request.txt", "sha256": sha256(request).hexdigest()}

    out.mkdir(parents=True, mode=0o700, exist_ok=False)
    if request is not None:
        (out / "request.txt").write_bytes(request)
    write_json(out / "run.json", manifest)
    status = {"run_id": manifest["run_id"], "status": "running"}
    write_json(out / "status.json", status)
    try:
        run_stages(args, inputs, out, name, disease_id, versions)
    except (Exception, KeyboardInterrupt) as error:
        status.update(status="failed", error=str(error) or type(error).__name__)
        raise
    else:
        status["status"] = "complete"
    finally:
        write_json(out / "status.json", {**status, "finished_utc": utc()})


def write_json(path, value):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def run_stages(args, inputs, out, name, disease_id, versions):
    logs = out / "logs"
    logs.mkdir()
    for f in (FORMULA, DISEASE, GC):
        shutil.copy2(inputs / f, out / f)
    for f in set(CACHES.values()):
        if (inputs / "cashe" / f).is_file():
            (out / "cashe").mkdir(exist_ok=True)
            shutil.copy2(inputs / "cashe" / f, out / "cashe" / f)
    options = {"14":["--gc-cutoff",str(args.gc_cutoff),"--disease-label",name],
               "17":["--disease-label",name],"18":["--score","700"],"18b":["--score","700"]}
    if args.exclude_missing:
        options["3"] = ["--exclude-missing"]
    if args.annotation_background:
        options["20"] = ["--annotation-background"]
    for key, dep in DEPS.items():
        script = stage_script(key)
        paths = [f for parent in dep for f in PRODUCT.get(parent,parent).split()]
        cache = Path("cashe") / CACHES[key] if key in CACHES else None
        if cache and (out / cache).exists():
            paths.append(str(cache))
        products = PRODUCT[key].split()
        cmd = [args.rscript if script.suffix == ".R" else sys.executable, str(script), *options.get(key,[])]
        record = dict(stage=key,started_utc=utc(),status="running",command=cmd,
                      runner_sha256=digest(Path(__file__)),script_sha256=digest(script),
                      source_metadata=versions.get(key), disease_id=disease_id)
        receipt = logs / f"S{key}.json"
        try:
            record["inputs_sha256"] = {f:digest(out / f) for f in paths}
            if key in ("18", "18b"):
                record["confidence_code_sha256"] = digest(ROOT / "string_confidence.py")
            prior = set(out.iterdir())
            if key in SNAPSHOTS and args.source_mode == "snapshots":
                record.update(mode="snapshot",command=None)
                for f in products:
                    shutil.copy2(inputs / f,out / f)
                    record["inputs_sha256"][f] = digest(inputs / f)
                if key == "18":
                    record["updated_confidence_labels"] = update_snapshot_labels(out / products[0])
            elif key == "11" and not args.predict:
                record.update(mode="prediction disabled",command=None)
                empty_predictions(out / products[0])
            else:
                record["mode"] = "executed"
                with (logs / f"S{key}.log").open("w") as stream:
                    subprocess.run(cmd,cwd=out,stdout=stream,stderr=subprocess.STDOUT,check=True)
                if key=="11" and not (out / products[0]).exists():
                    if "没有需要补预测靶点的药物" not in (logs/"S11.log").read_text():
                        raise ValueError("S11 did not produce its workbook.")
                    empty_predictions(out / products[0])
            produced = {p for p in out.iterdir() if p.is_file() and p not in prior}
            produced.update(out / f for f in products)
            if cache and (out / cache).is_file():
                produced.add(out / cache)
            record["outputs_sha256"] = {str(p.relative_to(out)):digest(p) for p in sorted(produced)}
            record["status"] = "complete"
        except Exception as e:
            record.update(status="failed",error=str(e))
            raise
        finally:
            record["finished_utc"] = utc()
            write_json(receipt, record)
        print(f"S{key}: {record['mode']}",flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir",required=True,type=Path)
    parser.add_argument("--output-dir",required=True,type=Path,help="New private directory")
    parser.add_argument("--source-mode",choices=["snapshots","live"],default="snapshots")
    parser.add_argument("--predict",action="store_true",help="Enable authorized SwissTargetPrediction queries")
    parser.add_argument("--gc-cutoff",type=float,default=31, help="Inclusive GeneCards relevance cutoff (archived case: 31)")
    parser.add_argument("--exclude-missing", action="store_true", help="Require complete screening measurements at S3")
    parser.add_argument("--annotation-background", action="store_true", help="Use the archived annotation-background policy at S20")
    parser.add_argument("--source-metadata",type=Path,help="JSON mapping stage keys to source release and acquisition metadata")
    parser.add_argument("--rscript",default="Rscript")
    parser.add_argument("--parent-run", type=Path, help="Earlier run directory to link and compare driver parameters")
    parser.add_argument("--request-file", type=Path, help="Optional UTF-8 file containing the instruction to preserve")
    parser.add_argument("--agent-client", help="Name of the coding-agent client used, supplied by the operator")
    parser.add_argument("--decision-note", help="Optional explanation of the researcher's choice")
    opts=parser.parse_args()
    if not math.isfinite(opts.gc_cutoff):
        parser.error("--gc-cutoff must be finite")
    run(opts)
