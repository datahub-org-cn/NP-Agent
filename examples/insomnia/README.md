# Xiaoyao formulation and insomnia

This second application reuses the original eight-material Xiaoyao formulation and its S12 drug-gene workbook. It changes the disease from depressive disorder to insomnia (MONDO_0013600). The worked example goes from disease retrieval through human-gene validation, intersection, and core-target ranking. Keeping the formulation fixed lets the reader change the disease without repeating ingredient collection. [Open Targets disease record](https://platform.opentargets.org/disease/MONDO_0013600)

## Inputs and execution

From the package root, use the locked Python environment. In a private input directory place the archived Xiaoyao `S12.全部GeneSymbol汇总.xlsx`, the authorized GeneCards **insomnia** export saved as `S14.GeneCards.csv`, and the human gene reference at `cashe/Homo_sapiens.gene_info.gz`. Preserve the GeneCards title, copyright notice and column headers. The script creates the single-row insomnia disease workbook and writes results in a new directory. [Source access](../../DATA_ACQUISITION.md) · [Locked environment](../../reproducibility/README.md)

```sh
python examples/insomnia/run.py run --inputs /private/insomnia-inputs --out /private/insomnia-live
```

For the recorded case, add the matching **insomnia** Open Targets S13 and STRING S18 workbooks to that input directory and use the offline command. The replay checks the resulting S16 and S19 gene identities. To obtain information about the recorded snapshots, contact the corresponding authors with the checksums below. Access to each file follows its source terms.

```sh
python examples/insomnia/run.py run --snapshots --inputs /private/insomnia-inputs --out /private/insomnia-replay
python examples/insomnia/run.py check /private/insomnia-replay
```

## Observed results

On 30 November 2026, we queried Open Targets (platform data release 26.09) and human STRING (v12.5). We held the original case cutoffs fixed to demonstrate reuse. They were not calibrated for insomnia.

| Stage | Observed output |
| --- | --- |
| S13–S14 | 486 Open Targets genes at score ≥0.1 and 113 GeneCards genes at relevance ≥31 gave 584 distinct disease symbols. |
| S15–S16 | Human validation retained 3,436 drug symbols and 584 disease symbols. Their intersection contained 140 genes. |
| S18 | Of 140 submitted genes, 137 mapped. At required score 700, 93 connected proteins formed 243 edges and 44 mapped proteins were isolated. |
| S19 | The largest component contained 87 proteins and 240 edges. Of 15 composite-score candidates, 12 passed the consensus rule. |

The endpoints are computational candidates for further investigation. The example verifies transfer to a second disease through target ranking. Live database updates can change the lists. The `check` command compares SHA-256 digests of sorted, newline-delimited symbols, so a same-size list with different members fails.

| Input snapshot | SHA-256 |
| --- | --- |
| S12 drug-gene workbook | `bc76b38c183907b0e7a4c319ca8e140a7df61765f3a7064f87f89ac3cd8ec570` |
| Insomnia GeneCards CSV | `8c44fb26b6a3353743cf00f4a73126c59143f69b17a5c149e8ffb40d5530b94b` |
| NCBI human reference | `66c5d554b1b476cbd623ca8d9de9a62723c1bcf5882e1e343e9b36f87a225877` |
| Insomnia Open Targets workbook | `635f63f9eb8c901a2e335c376a7af3065edd79d1860c0bca9146005844cd7227` |
| Insomnia STRING edge workbook | `0bd6f402a922edb20797b6ac123b65890316ea82f7bb7c4e3664d70bd31abb74` |
