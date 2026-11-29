# Data provenance for the Xiaoyao case

The case notes date the historical analysis to 19 August 2026 (Shanghai time) and state that the formulation-side data were reused. The table identifies historical acquisition evidence separately from file creation and revision-time queries. An unknown date or release means that the available records do not establish it. See the [artifact checksums](snapshot-files.sha256) for the exact archived files and [access notes](../DATA_LICENSES.md) for distribution conditions.

| Source and stage | Historical release or query evidence | November 2026 revision |
| --- | --- | --- |
| HERB, S2/S6/S7 | HERB 2.0 interface. Underlying data release and original query dates unknown. S2/S6/S7 case workbooks created 19 August (Shanghai time). | Reused the archived ingredient and target tables. |
| TCMSP, S2/S6/S7 | Legacy TCMSP interface, identified as v2.3 in the project licensing review. Snapshot release and original query dates unknown. The corresponding workbooks were created 19 August. | Reused the archived ingredient and target tables. |
| PubChem PUG REST, S4 | Historical release/query dates unknown. Saved CID lookup cache and S4 outputs available in the private archive by the case analysis. | Used the case lookup cache. |
| UniProt, S8/S9 | Human protein-name lookup. Release and original query dates unknown. | Used saved target-name mappings. |
| MyGene.info, S8/S9 | v3 query interface, used as a fallback. Backend release and original query dates unknown. UniProt and MyGene share the S8 mapping cache. | Used the same mapping cache for S8/S9. |
| Open Targets Platform, S13 | The workbook's acquisition field records **2026-08-19** for MONDO_0002050. Database release unknown. Human disease associations with score ≥0.1 yielded 652 genes. | Used the included historical workbook. |
| GeneCards, S14 | The original export identifies a depression search. Database release and exact export date unknown. The S14 union workbook was created 19 August. | Read the authorized local export, cutoff 31. |
| NCBI Gene, S15 | Cached human gene_info reference. Release and original download date unknown. The S15 validation worksheet was created 19 August. | Used the archived Homo_sapiens.gene_info.gz file. |
| STRING, S18/S18b | Species 9606, score 700. Historical release and exact query date unknown. The archived S18 workbook was created 19 August. | Historical edges used for the paper's ranking. A separate query on **2026-11-30** yielded 439 connected nodes and 3,312 edges. |
| Gene Ontology and human annotation, S20 | Historical GO release and annotation package builds unknown. The enrichment workbook was created 19 August. | On **2026-11-30** local GO.db 3.20.0 and org.Hs.eg.db 3.20.0 were used. The recorded GO-to-Entrez source date in these packages is 2024-09-20. |
| KEGG, S20/S20b | Historical release/query dates unknown. The S20 workbook was created 19 August. Dates in individual KGML headers describe pathway creation. | Human pathway annotation and pathway graphics were queried on **2026-11-30**. The online release identifier was not recorded. |
| SwissTargetPrediction, optional S11 | No additional predictions contributed to the published case. A case-specific prediction query date is inapplicable. | S11 found no materials requiring prediction. Downstream stages used the saved case workbook. |

For a new acquisition, record the provider and endpoint, release reported by the provider, actual query time in UTC, query identifier, organism and filters, raw artifact SHA-256, and access conditions alongside the private files. Record cache reuse with the originating digest and any known acquisition date.
