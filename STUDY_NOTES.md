# Xiaoyao Pill and depressive disorder

These notes describe the archived analysis performed on 19 August 2026. The Chinese account is available in [研究说明.md](研究说明.md). The formulation contains eight medicinal materials: Chaihu (柴胡), Danggui (当归), Baishao (白芍), Baizhu (白术), Fuling (茯苓), honey-prepared Gancao (炙甘草), Bohe (薄荷) and fresh ginger (生姜). The analysis reused the S1–S12 drug-side results for the same formulation. Disease-side and downstream results were calculated for depressive disorder alone (Open Targets ID `MONDO_0002050`).

## Analytical choices

S13 retained Open Targets associations scoring at least 0.1. S14 included a gene if either the Open Targets criterion or the GeneCards relevance criterion was satisfied, then deduplicated gene symbols. During exploration, the researchers aimed to keep the intersection at or below 500 genes. At a GeneCards cutoff of 30 the intersection contained 510 genes. The archived scan recorded 30.218447 as the boundary for 500 genes. The researchers adopted an integer cutoff of 31, yielding 480 genes. This was a working choice for this case.

All 480 genes were submitted to human STRING (species 9606, required score 700), below the 2,000-input cap. S19 combined normalized degree, betweenness, closeness, eigenvector and k-core measures. The final selection intersected the top 10% by composite score with the multi-metric consensus set. Human GO and KEGG enrichment used p-value and q-value cutoffs of 0.05.

## Archived results

| Measurement | Result |
| --- | ---: |
| Drug-associated genes | 3,438 |
| Open Targets disease genes | 652 |
| GeneCards disease genes at cutoff 31 | 1,060 |
| Distinct disease genes from either source | 1,521 (all passed the human-gene check) |
| Drug–disease intersection | 480 |
| Regulatory network | 1,088 nodes and 6,853 edges, including 477 intersecting targets with ingredient evidence |
| STRING mapping | 470 of 480 inputs mapped |
| High-confidence PPI network | 437 connected nodes, 3,228 edges and 33 additional mapped isolates |
| Core genes | 44 |
| Core gene–ingredient mapping | All 44 genes mapped, with 1,157 associations involving 406 ingredients |
| Significant enrichment terms | 1,966 GO biological processes, 49 cellular components, 96 molecular functions and 183 KEGG pathways |

The S17 network places the disease in the centre, with target rings and eight outer material–ingredient clusters. S18 exports the interaction table and graphic. S19 saves the scores and selected symbols, S20 writes the enrichment tables and figures, and S21 links core genes to ingredients. See [the filename guide](FILENAMES.md) for the exact historical filenames.

The distribution contains the author-prepared formulation and disease inputs and the Open Targets association workbook. Other source data and downstream results are held separately. Replaying these counts requires the corresponding snapshots. Live queries can return different records. Consult the [source terms](DATA_LICENSES.md), [input acquisition instructions](DATA_ACQUISITION.md), and [recorded threshold comparison](examples/threshold/SESSION.md).

## Reanalysis of screening choices

The S14 stage and the workflow driver accept the inclusive `--gc-cutoff` option. For example, use `python S14.merge_disease_gene_symbols.py --gc-cutoff 35` in a fresh branch. The original cutoff of 31 was chosen for the case-specific target of at most 500 intersecting genes. It is an exploratory setting.

For each higher cutoff we reran S14–S16 with the same drug table, Open Targets snapshot and NCBI reference. Each resulting intersection was a subset of the archived 480. We kept an archived score-700 edge only when both endpoints remained in the new intersection, rebuilt the largest connected component and reran S19. This isolates the cutoff from changes in STRING. At cutoff 30 the intersection instead expands to 510 and its complete network cannot be reconstructed from the cutoff-31 edge table.

| GeneCards cutoff | Intersection | Core list | Shared with original 44 |
| --- | ---: | ---: | ---: |
| 31 | 480 | 44 | 44 |
| 32 | 466 | 43 | 43 |
| 35 | 421 | 38 | 38 |
| 40 | 367 | 33 | 33 |

S3 and the driver accept `--exclude-missing`. This requires observed OB, DL, molecular weight, logP, hydrogen-bond donors and acceptors, as well as passing both screens. The archived policy retains qualifying incomplete records. Of 2,268 HERB records screened, 1,451 were retained by that policy, including 700 with missing measurements.

| Stage | Archived policy | Complete measurements only |
| --- | ---: | ---: |
| S3 HERB / TCMSP retained records | 1,451 / 172 | 751 / 172 |
| S5 unique compounds | 1,027 | 638 |
| S12 drug-associated symbols | 3,438 | 1,994 |
| S16 intersection at GeneCards 31 | 480 | 383 |
| S19 core targets | 44 | 35 |

For the complete-case branch we reran S3–S5 using the archived S2 tables and PubChem cache. We retained archived HERB ingredient–target rows matching the surviving material and ingredient ID pairs. The S4 TCMSP pairs were identical under both policies. We reused their mappings, the formulation-level HERB associations and the empty historical prediction table. We reran S12 and S14–S16 and used the induced archived STRING network for S19. All 35 selected targets were members of the original 44. For a new live run, obtain case- and policy-matched retrieval results.

## S20 enrichment background

S20 defaults to the distinct drug-associated symbols in the local S12 workbook. The background and foreground use the same SYMBOL-to-Entrez mapping. The effective universe for each test comprises mapped genes with the relevant annotations. The workbook records the input background, its mapping, the source checksum and analysis settings. For the revision, 3,417 background Entrez IDs mapped from 3,438 S12 symbols, and all 44 foreground genes mapped. GO and KEGG both use Benjamini–Hochberg adjustment with p-value and q-value cutoffs of 0.05. Use `--annotation-background` for the published case's background policy or `--bg FILE` at S20 for a custom symbol list. The historical enrichment counts above refer to the original annotation-background analysis.
