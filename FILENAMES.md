# Input and output filenames

Use the literal filenames below in the analysis working directory. Scripts and worksheets refer to them by name. The release includes the three workflow inputs marked “included” in the table. The separate timing workbook accompanies the comparison reported in Section 4. [Data acquisition](DATA_ACQUISITION.md) · [Timing workbook](examples/compare-10.xlsx)

| Filename | Contents |
| --- | --- |
| `S1复方表.xlsx` | Eight-material formulation input (included) |
| `S2.HERB成分表.xlsx` | HERB ingredients |
| `S2.TCMSP成分表.xlsx` | TCMSP ingredients |
| `S3.HERB成分表-OB-DL--Lipinski.xlsx` | HERB screening results |
| `S3.TCMSP成分表-DL-OB-Lipinski.xlsx` | TCMSP screening results |
| `S4.HERB成分表-纳入.xlsx` | HERB identifier checks and retained ingredients |
| `S4.TCMSP成分表-纳入.xlsx` | TCMSP identifier checks and retained ingredients |
| `S5.最终纳入.xlsx` | Merged and deduplicated compounds |
| `S6.药物级靶点_HERB.xlsx` | HERB targets by medicinal material |
| `S6.药物级靶点_TCMSP.xlsx` | TCMSP targets by medicinal material |
| `S7.成分级靶点_HERB.xlsx` | HERB targets by ingredient |
| `S7.成分级靶点_TCMSP.xlsx` | TCMSP targets by ingredient |
| `S8.药物级靶点_TCMSP-补全GeneSymbol.xlsx` | TCMSP material-level targets with mapped gene symbols |
| `S9.成分级靶点_TCMSP-补全GeneSymbol.xlsx` | TCMSP ingredient-level targets with mapped gene symbols |
| `S10.药物靶点统计.xlsx` | Per-material counts of distinct targets |
| `S11.预测靶点_SwissTargetPrediction.xlsx` | Predicted targets by material and compound |
| `S12.全部GeneSymbol汇总.xlsx` | Deduplicated drug-associated genes and source counts |
| `S13疾病.xlsx` | Disease name and Open Targets ID (included) |
| `S13.疾病靶点.xlsx` | Open Targets disease associations (included) |
| `S14.GeneCards.csv` | User-supplied GeneCards export |
| `S14.全部疾病GeneSymbol-纳入.xlsx` | Merged disease-associated genes |
| `S15.人源基因校验.xlsx` | Human-gene decisions for both inputs, required by S16 |
| `S16.Venn图-药物vs疾病.xlsx` | Drug-disease intersection and set sizes |
| `S16.Venn图-药物vs疾病.png` | Venn diagram |
| `S17.中药复方调控网络数据.xlsx` | Regulatory network nodes and edges |
| `S17.中药复方调控网络-模板布局.png` | Raster network figure |
| `S17.中药复方调控网络-模板布局.svg` | Vector network figure |
| `S17.中药复方调控网络-模板布局.cys` | Cytoscape session with layout |
| `S18.STRING-PPI-{tag}.xlsx` | STRING network and mapping statistics |
| `S18.STRING-PPI-{tag}.png` | STRING network figure |
| `S19.核心基因.xlsx` | Centrality scores, selection methods and parameters |
| `S19.核心基因列表.txt` | Selected core genes, one symbol per line |
| `S19.核心基因子网络.png` | Optional Cytoscape core-gene subnetwork |
| `S18b.核心基因STRING-PPI-{tag}.xlsx` | STRING network for the selected core genes |
| `S18b.核心基因STRING-PPI-{tag}.png` | Core-gene STRING network figure |
| `{prefix}.GO-KEGG富集.xlsx` | GO and KEGG enrichment tables |
| `{prefix}.GO气泡图.png` | Combined GO dot plot |
| `{prefix}.GO柱状图.png` | Combined GO bar plot |
| `{prefix}.GO-BP气泡图.png` | Biological process dot plot |
| `{prefix}.GO-CC气泡图.png` | Cellular component dot plot |
| `{prefix}.GO-MF气泡图.png` | Molecular function dot plot |
| `{prefix}.KEGG气泡图.png` | KEGG dot plot |
| `{prefix}.KEGG柱状图.png` | KEGG bar plot |
| `{pathway}.{suffix}.png` | Pathview image with core genes highlighted |
| `{pathway}.xml` | Downloaded KEGG pathway description (KGML) |
| `{pathway}.png` | Downloaded KEGG pathway image |
| `S21.核心基因-成分对应.xlsx` | Core-gene to ingredient mapping and summaries |

The STRING tag defaults to `score{score}`, with `_exp` appended for the experimental-evidence filter. The archived run used `score700`. STRING request thresholds use 0–1000. The combined scores and confidence labels in revised S18 and S18b exports use 0–1, with medium confidence at 0.400 and high confidence at 0.700. S20 defaults to the prefix `S20`. S20b uses human KEGG pathway IDs such as `hsa05235` and the default suffix `core`. Plot files depend on the available results and rendering software.

Local caches under `cashe/` store PubChem lookups (`pubchem_cache.json`), gene mappings (`s8_gene_cache.json`), SwissTargetPrediction results (`stp_predictions.json`) and the NCBI human gene reference (`Homo_sapiens.gene_info.gz`).

Common worksheet labels include `药物汇总` (material summary), `纳入成分` (retained ingredients), `靶点明细` and `靶点详情` (target details), `GeneSymbol汇总` (gene symbol summary), `交集基因(核心靶点)` (intersecting genes), and `核心基因评分` (core-gene scores).
