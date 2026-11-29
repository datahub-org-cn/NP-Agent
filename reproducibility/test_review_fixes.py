# SPDX-License-Identifier: MIT
"""Offline regression checks for human validation, STRING exports and linked runs."""
import gzip
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from hashlib import sha256
from unittest.mock import patch

from openpyxl import Workbook, load_workbook

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from string_confidence import update_snapshot_labels


def stage(filename):
    spec = importlib.util.spec_from_file_location("tested_stage", ROOT / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def workbook(path, title, rows):
    book = Workbook()
    book.active.title = title
    for row in rows:
        book.active.append(row)
    book.save(path)
    book.close()


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)

    def invoke(self, script, *args, success=True):
        result = subprocess.run([sys.executable, str(ROOT / script), *map(str, args)], cwd=self.work,
                                env={**os.environ, "MPLBACKEND": "Agg"}, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stderr + result.stdout)
        return result

    def test_s15_gates_s16(self):
        s15, s16 = "S15.validate_human_genes.py", "S16.plot_venn_diagram.py"
        names = ["S12.全部GeneSymbol汇总.xlsx", "S14.全部疾病GeneSymbol-纳入.xlsx"]
        rows = [["Gene symbol", "来源"], ["GENEA", "source"], ["MT-INVENTED", "source"]]
        for name in names:
            workbook(self.work / name, "GeneSymbol汇总", rows)
        cache = self.work / "cashe"
        cache.mkdir()
        with gzip.open(cache / "Homo_sapiens.gene_info.gz", "wt") as ref:
            ref.write("9606\t1\tGENEA\t-\t-\t-\n")
        self.invoke(s16, success=False)
        self.invoke(s15)
        self.invoke(s16)
        with closing(load_workbook(next(self.work.glob("S16*.xlsx")), read_only=True)) as result:
            self.assertEqual(list(result.worksheets[0].values)[1:], [("GENEA", "source", "source")])
        workbook(self.work / names[0], "GeneSymbol汇总", rows + [["NEW", "source"]])
        self.assertIn("Rerun S15", self.invoke(s16, success=False).stderr)

    def test_string_exports(self):
        scores = ["0", "0.399", "0.400", "0.699", "0.700", "1"]
        expected = ["低", "低", "中", "中", "高", "高"]
        for filename in ("S18.fetch_string_ppi_network.py", "S18b.core_gene_string_ppi.py"):
            with self.subTest(filename=filename):
                script = stage(filename)
                edges = [dict(preferredName_A="A", preferredName_B="B", score=s) for s in scores]
                nodes = {"A": 6, "B": 6}
                path = self.work / "network.xlsx"
                script.write_xlsx(path, edges, nodes, {}, 2, 2, [])
                with closing(load_workbook(path)) as result:
                    values = list(result["PPI边"].values)[1:]
                    self.assertEqual([r[2] for r in values], list(map(float, scores)))
                    self.assertEqual([r[3][0] for r in values], expected)
                    result["PPI边"]["D6"] = "低(<400)"
                    result.save(path)
                self.assertEqual(update_snapshot_labels(path), 1)
                self.assertEqual(update_snapshot_labels(path), 0)
                with patch.object(script, "rest", side_effect=[b'{"networkSUID":1}', b'{}', b'', b'', b'[]']) as rest:
                    script.build_cytoscape(nodes, edges, "name", "style")
                    exported = rest.call_args_list[0].args[2]["elements"]["edges"]
                    self.assertEqual([edge["data"]["score_bucket"] for edge in exported], expected)

    def test_linked_runs_and_overwrite_protection(self):
        # Stop at S3 with deliberately invalid S2 snapshots after two real snapshot receipts.
        driver = stage("run_workflow.py")
        inputs = self.work / "inputs"
        inputs.mkdir()
        for name in [driver.FORMULA, driver.GC, *(driver.PRODUCT[key] for key in driver.SNAPSHOTS)]:
            (inputs / name).write_text("fixture")
        workbook(inputs / driver.DISEASE, "Disease", [["name", "identifier"], ["Example", "example-id"]])
        parent, child = self.work / "baseline", self.work / "child"
        request = self.work / "instruction.txt"
        request.write_text("Compare the cutoff.\n", encoding="utf-8")
        common = ["--input-dir", inputs, "--output-dir"]
        self.invoke("run_workflow.py", *common, parent, "--gc-cutoff", "30", success=False)
        before = (parent / "run.json").read_bytes()
        self.invoke("run_workflow.py", *common, child, "--parent-run", parent, "--request-file", request,
                    "--agent-client", "Example client", "--decision-note", "Use cutoff 31.", success=False)
        manifest = json.loads((child / "run.json").read_text())
        self.assertEqual(manifest["parent"]["run_id"], json.loads(before)["run_id"])
        self.assertEqual(manifest["parent"]["manifest_sha256"], sha256(before).hexdigest())
        self.assertEqual(manifest["parent"]["parameter_changes"], {"gc_cutoff": {"before": 30, "after": 31}})
        self.assertEqual(manifest["request"]["sha256"], sha256(request.read_bytes()).hexdigest())
        self.assertEqual((child / "request.txt").read_bytes(), request.read_bytes())
        self.assertEqual(json.loads((child / "status.json").read_text())["status"], "failed")
        self.assertEqual(json.loads((child / "logs/S2H.json").read_text())["status"], "complete")
        self.assertEqual(json.loads((child / "logs/S3.json").read_text())["status"], "failed")
        original = {p.relative_to(parent): p.read_bytes() for p in parent.rglob("*") if p.is_file()}
        self.invoke("run_workflow.py", *common, parent, success=False)
        self.assertEqual({p.relative_to(parent): p.read_bytes() for p in parent.rglob("*") if p.is_file()}, original)


if __name__ == "__main__":
    unittest.main()
