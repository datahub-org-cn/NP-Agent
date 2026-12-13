# NP-Agent

Version **0.2026.1214**. [GitHub release and source ZIP](https://github.com/datahub-org-cn/NP-Agent/releases/tag/0.2026.1214)

NP-Agent organizes network-pharmacology analyses into numbered Python and R
stages. This revised package separates the software license from the licenses
and access conditions of external data.

The [reproducibility guide](reproducibility/README.md) gives installation commands for the portable Python and R dependencies. A fresh checkout can verify the 652 distinct gene symbols in the bundled Open Targets workbook. With the matching historical inputs, the offline verifier also checks the 480 shared genes and 44 core targets. [Historical data sources](reproducibility/DATA_SOURCES.md)

Use the [workflow driver and second-case walkthrough](WORKFLOW.md) to run a single formulation and disease into a new output directory. The guide includes stage dependencies, per-stage JSON records, and instructions for linking follow-up runs, comparing driver parameters and saving a researcher's instruction.

The [minimal end-to-end example](WORKFLOW.md#minimal-end-to-end-example-with-verification) provides the command, expected outputs and checks. The [Xiaoyao–insomnia application](examples/insomnia/README.md) changes the disease and runs through target ranking. The [target-prioritization guide](TARGET_PRIORITIZATION.md) explains the S19 coefficients and thresholds. [Screening sensitivity results](STUDY_NOTES.md#reanalysis-of-screening-choices) compare the cutoff and missing-data choices.

For the Xiaoyao–depressive disorder case, the timing workbook lists completion times in minutes for ten graduate researchers using the conventional workflow (column B) and ten independent NP-Agent runs (column C). [Individual completion times](examples/compare-10.xlsx)

## Running a stage

Read the [English study notes](STUDY_NOTES.md) for the example inputs, thresholds and archived results. The [filename guide](FILENAMES.md) maps the names read and written by the scripts to their English meanings. Keep those names and the worksheet labels when preparing a working copy.

From the package directory, inspect a stage before running it:

```sh
python S14.merge_disease_gene_symbols.py --help
python S19.select_core_genes.py --help
Rscript S20.go_kegg_enrichment.R --help
```

For analysis, run the selected script with its input files in the working directory. Python workbook stages use openpyxl. S16 also uses matplotlib and matplotlib-venn, and S19 uses NetworkX. S17 rendering requires a running Cytoscape instance. The R enrichment stage uses clusterProfiler, org.Hs.eg.db, enrichplot, ggplot2 and openxlsx. The pathway renderer also uses pathview and readxl.

## Using a coding agent

Open this package in a coding-agent workspace and follow [AGENTS.md](AGENTS.md) for stage dependencies, working copies and provenance. The [recorded Section 3 example](examples/threshold/SESSION.md) shows the researcher's request, the executed threshold comparison, its outputs and the command for repeating it on authorized local inputs.

## Software license

The original NP-Agent source code and software documentation are distributed
under the [MIT License](LICENSE) (SPDX: `MIT`), an
[OSI-approved software license](https://opensource.org/license/mit).
The Python and R source files carry an SPDX license identifier. The MIT grant
does not relicense third-party databases, downloaded records, database-derived
tables, images, caches, or third-party software dependencies.

## Data included in this revision

- `S1复方表.xlsx`: author-prepared eight-material formulation input.
- `S13疾病.xlsx`: author-prepared disease input, `MONDO_0002050`.
- `S13.疾病靶点.xlsx`: Open Targets disease associations, retained under the
  provider's CC0 1.0 dedication, independently of the software's MIT license.

The first two input files are provided under CC BY 4.0; credit the NP-Agent
contributors and cite the accompanying manuscript. No blanket CC BY 4.0 or
MIT license is applied to third-party data. See [DATA_LICENSES.md](DATA_LICENSES.md)
for the source-specific terms, attribution, and distribution decisions.

GeneCards exports, HERB extracts, mixed-source intermediate tables, downstream
case outputs, downloaded pathway material, and query caches are not bundled in
this revision. TCMSP extracts are also omitted from this distribution; TCMSP's
ODbL/DbCL terms, including applicable attribution and share-alike requirements,
remain distinct from the MIT license on the scripts. Omitting an output here
does not imply that every contributing source prohibits its redistribution.

## Obtain data before running the analysis

The data source register lists the websites and access endpoints used by each workflow stage. [URLs.csv](URLs.csv)

Follow [DATA_ACQUISITION.md](DATA_ACQUISITION.md), including the GeneCards manual
export instructions and the expected local filename and columns. Run the
analysis only with access and usage rights appropriate to each source. A public
endpoint or a working script does not by itself authorize automated access.
The optional SwissTargetPrediction automation requires provider authorization
consistent with its terms; no predictions from that step are required for the
reported case.

The analytical scripts retain their existing filenames and processing rules.
Removing the archived data means that the full workflow cannot run immediately
from this package alone. Exact reconstruction of the historical 480-gene and
44-target results requires the same lawfully obtained source snapshots;
queries to current databases may produce different results. The manuscript's
reported numerical checks concern the authors' retained local archive.

## Local files and public distribution

Keep downloaded exports, caches and regenerated case results in the private run directory. The release contains the three input workbooks listed above and the timing workbook for Section 4.

## 中文说明

代码及原创软件文档采用 MIT 许可；第三方数据不因存放在本目录中而转为 MIT
或 CC BY 4.0。作者编制的两个输入表采用 CC BY 4.0，保留的 Open Targets
表遵循其原有 CC0 1.0 条款。GeneCards 导出、未确认再分发授权的 HERB
数据以及混合来源的分析结果已从修订分发目录移出。请先阅读数据许可说明和
获取指南，再在具有相应权限的本地工作区中运行脚本。研究说明中的数量属于
历史归档分析，不能据此保证重新查询实时数据库时得到相同结果。
