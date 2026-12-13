# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MIT
"""Intersect the drug and disease symbols that passed S15 human-gene validation. Write the intersecting symbols and
set sizes to a workbook and draw the Venn diagram.

Inputs:
    S12.全部GeneSymbol汇总.xlsx
    S14.全部疾病GeneSymbol-纳入.xlsx
    S15.人源基因校验.xlsx
Outputs:
    S16.Venn图-药物vs疾病.xlsx
    S16.Venn图-药物vs疾病.png
"""
import os
import sys

S12 = "S12.全部GeneSymbol汇总.xlsx"
S14 = "S14.全部疾病GeneSymbol-纳入.xlsx"
S15 = "S15.人源基因校验.xlsx"
PNG_OUT = "S16.Venn图-药物vs疾病.png"
XLSX_OUT = "S16.Venn图-药物vs疾病.xlsx"


def norm_gene(v):
    s = str(v or "").strip()
    return s.upper() if s and s.upper() != "NA" else ""


def validated_genes(source_path, report_sheet):
    """Retain the original symbols and source fields for affirmative S15 decisions."""
    from openpyxl import load_workbook
    from contextlib import closing

    with closing(load_workbook(source_path, read_only=True, data_only=True)) as book:
        rows = iter(book["GeneSymbol汇总"].values)
        header = next(rows)
        gene_col, source_col = header.index("Gene symbol"), header.index("来源")
        sources = {norm_gene(row[gene_col]): row[source_col] for row in rows if norm_gene(row[gene_col])}
    with closing(load_workbook(S15, read_only=True, data_only=True)) as book:
        rows = iter(book[report_sheet].values)
        header = next(rows)
        gene_col, flag_col = header.index("Gene symbol"), header.index("是否人源")
        decisions = {}
        for row in rows:
            gene, flag = norm_gene(row[gene_col]), row[flag_col]
            if not gene or gene in decisions or flag not in ("是", "否"):
                raise ValueError(f"Invalid S15 decision in {report_sheet}. Rerun S15.")
            decisions[gene] = flag
    if sources.keys() != decisions.keys():
        raise ValueError(f"S15 does not cover the current {source_path} gene set. Rerun S15.")
    return {gene: source for gene, source in sources.items() if decisions[gene] == "是"}


def setup_chinese_font():
    from matplotlib import font_manager
    import matplotlib.pyplot as plt
    available = {f.name for f in font_manager.fontManager.ttflist}
    for name in ("Microsoft YaHei", "SimHei", "SimSun", "Arial Unicode MS",
                 "PingFang SC", "Noto Sans CJK SC"):
        if name in available:
            plt.rcParams["font.sans-serif"] = [name] + plt.rcParams["font.sans-serif"]
            break
    plt.rcParams["axes.unicode_minus"] = False
    return plt.rcParams["font.sans-serif"][0]


def main():
    if not all(os.path.exists(p) for p in (S12, S14, S15)):
        print("错误: 缺少输入文件")
        for p in (S12, S14, S15):
            if not os.path.exists(p):
                print("  找不到:", p)
        sys.exit(1)

    drug_map = validated_genes(S12, "药物靶点校验")
    dis_map = validated_genes(S14, "疾病靶点校验")
    drug = set(drug_map)
    dis = set(dis_map)
    inter = drug & dis
    only_drug = drug - dis
    only_dis = dis - drug
    print(f"药物靶点基因: {len(drug)}")
    print(f"疾病靶点基因: {len(dis)}")
    print(f"交集(核心靶点): {len(inter)}")
    print(f"仅药物: {len(only_drug)} / 仅疾病: {len(only_dis)}")

    font_used = setup_chinese_font()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib_venn import venn2

    fig, ax = plt.subplots(figsize=(8, 6), dpi=100)
    v = venn2(subsets=(len(only_drug), len(only_dis), len(inter)),
              set_labels=("药物靶点\n(S8/S9/S11)", "疾病靶点\n(OpenTargets+GeneCards)"),
              set_colors=("#4C72B0", "#DD8452"), alpha=0.75, ax=ax)
    ax.set_title(f"药物靶点 vs 疾病靶点 Venn图\n交集核心靶点 = {len(inter)} 个", fontsize=13)
    plt.tight_layout()
    fig.savefig(PNG_OUT, dpi=300, bbox_inches="tight")
    print(f"已写出 {PNG_OUT} (字体: {font_used})")
    plt.close(fig)

    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    head_fill = PatternFill("solid", fgColor="4472C4")
    head_font = Font(bold=True, color="FFFFFF")

    def style_header(ws, ncols):
        for c in range(1, ncols + 1):
            cell = ws.cell(row=1, column=c)
            cell.fill = head_fill
            cell.font = head_font
            cell.alignment = Alignment(horizontal="center", vertical="center")

    # 交集基因(核心靶点)
    ws0 = wb.active
    ws0.title = "交集基因(核心靶点)"
    ws0.append(["Gene symbol", "药物侧来源", "疾病侧来源"])
    for g in sorted(inter):
        ws0.append([g, drug_map[g], dis_map[g]])
    style_header(ws0, 3)
    for i, c in enumerate(["Gene symbol", "药物侧来源", "疾病侧来源"], 1):
        ws0.column_dimensions[get_column_letter(i)].width = 16
    ws0.column_dimensions["A"].width = 18

    # 统计
    ws1 = wb.create_sheet("统计")
    ws1.append(["统计项", "数量"])
    for k, v in [("药物靶点基因数", len(drug)), ("疾病靶点基因数", len(dis)),
                 ("交集(核心靶点)", len(inter)), ("仅药物", len(only_drug)),
                 ("仅疾病", len(only_dis))]:
        ws1.append([k, v])
    style_header(ws1, 2)
    ws1.column_dimensions["A"].width = 20
    ws1.column_dimensions["B"].width = 10

    wb.save(XLSX_OUT)
    print(f"已写出 {XLSX_OUT}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.parse_args()
    main()
