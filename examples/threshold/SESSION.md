# Recorded session: the Section 3 threshold comparison

This is an excerpt from the author's revision session with Codex on 30 November 2026 (Shanghai time). The replay uses the authors' local archive of the 19 August case. The quoted request and console output come from this revision session. Paths in the portable command below stand in for machine-specific locations.

## Starting a new analysis

Open a terminal in the NP-Agent checkout and launch your configured coding-agent client (for example, `codex`, `opencode` or `claude`). An example opening instruction is “请根据已下载的 GeneCards 文件和中药复方，帮我启动网络药理学分析。” (“Please start a network pharmacology analysis using my downloaded GeneCards file and herbal formulation.”) Give the agent the private input directory, the disease name and Open Targets ID, and a new output directory. Review the GeneCards query and the proposed cutoff before running the [workflow driver](../../WORKFLOW.md). The recorded client below was Codex.

## Recorded interaction

**Researcher, original request**

> Comment Major M3: 审稿人给了2个修改路径，我想使用(a)路径进行修改，帮我修改NP-Agent（不需要修改手稿），然后回复

The researcher selected reviewer option (a), which calls for a recorded reproduction of the Section 3 threshold comparison. The two cutoff values come from the archived study notes.

**Agent action.** Codex inspected the S14 disease-gene union and the S16 intersection calculation, exposed S14's existing inclusive cutoff as an argument, and invoked the replay script. Each branch received a copy of the same S12 drug-gene workbook, S13 Open Targets workbook and GeneCards export. Only the S14 relevance cutoff differed. Both branches executed the actual S14 and S16 stage scripts.

**Console output, exit status 0**

```text
GeneCards cutoff 30: 510 intersecting genes
GeneCards cutoff 31: 480 intersecting genes
```

**Agent report in the session**

> 已用本地归档输入实际运行 S14 和 S16。GeneCards 阈值为 30 时得到 510 个交集基因，阈值为 31 时得到 480 个。两次运行使用独立目录，脚本也核对了各自工作簿中的基因列表与统计数。

## Replay locally

Install Python with `openpyxl`, `matplotlib` and `matplotlib-venn`. The recorded run used Python 3.9.6, openpyxl 3.1.5, matplotlib 3.9.4 and matplotlib-venn 1.1.2. Prepare a private input directory containing `S12.全部GeneSymbol汇总.xlsx`, `S13.疾病靶点.xlsx` and `S14.GeneCards.csv`. For the revised S15 validation step, also place the archived NCBI reference at `cashe/Homo_sapiens.gene_info.gz` beneath that directory. See [data acquisition](../../DATA_ACQUISITION.md) for source access. Point the following command at that directory and a new private output directory, running from the package root.

```sh
python examples/threshold/compare.py --inputs /path/to/authorized-inputs --out /path/to/new-run
```

In each branch, the helper executes `S14.merge_disease_gene_symbols.py --gc-cutoff 30` or `--gc-cutoff 31` followed by `S15.validate_human_genes.py` and `S16.plot_venn_diagram.py`. The original session above predates the addition of the S15 filter. Replaying with that filter gave the same counts of 510 and 480. Inspect the S16 workbook's intersection and statistics worksheets in each branch. The helper checks that their counts agree. The parent directory contains `provenance.json` with the executed commands, cutoff values, versions, UTC timestamps and SHA-256 digests. A retry requires a fresh output directory. A new database snapshot can change the counts.

The [archived run manifest](recorded-run.json) contains the digests and counts from this session. Input digests identify the historical snapshots. Exact workbook or image bytes can differ on replay because of metadata and rendering. Use the intersection counts and gene sets when comparing results.
