# Reproducing the Xiaoyao case

The paper reports 480 genes shared by the formulation and the disease, and 44 core targets selected from a STRING protein interaction network. These are two separate calculations. The intersection depends on the drug and disease gene sets. The ranking also depends on the edges returned by STRING. For the same 480 inputs and score cutoff of 700, a new query on 30 November 2026 produced 3,312 edges versus 3,228 in the archive. Both rankings selected 44 targets, with 39 identities in common.

## Install the revision environment

Start in a fresh clone or unpacked release **containing this directory**. The lock files capture the environments used for the November 2026 revision runs on Apple Silicon macOS. Each line gives a package URL with its exact build and SHA-256 digest, including transitive dependencies. The top-level requirements.txt also lists the pinned direct Python dependencies. The two locked environments are installed separately. Use micromamba 2.10.0. The package downloads and Bioconductor annotation installation require network access on first installation.

```sh
micromamba create -y -n np-python -f reproducibility/python-osx-arm64.lock
micromamba run -n np-python python reproducibility/verify_case.py bundled
```

The bundled check verifies the Open Targets workbook and its **652 distinct genes**. For the optional enrichment stages, install the R environment and verify its namespaces:

```sh
micromamba create -y -n np-r -f reproducibility/r-osx-arm64.lock
micromamba run -n np-r Rscript --vanilla -e 'for (p in c("clusterProfiler","org.Hs.eg.db","enrichplot","ggplot2","openxlsx","pathview","readxl","GO.db")) stopifnot(requireNamespace(p, quietly=TRUE))'
```

The revisions were tested with Python 3.12.16, NetworkX 3.7, R 4.4.3 and clusterProfiler 4.14.0. Cytoscape Desktop 3.10.5 with cyREST was used for interactive network rendering. The verification below only needs the Python environment. The explicit lock files target `osx-arm64`; other operating systems require their own builds.

## Supply the case inputs and human reference

The package supplies the historical Open Targets table. Place the following files, preserving the cache subdirectory, in a private directory outside the checkout. The five expected file checksums are in [case-reference.json](case-reference.json).

| Private file | Required contents |
| --- | --- |
| `S12.全部GeneSymbol汇总.xlsx` | Historical S12 table of drug-associated gene symbols for the eight-material formulation |
| `S14.GeneCards.csv` | Authorized GeneCards depression export, with its original header, notices and relevance scores |
| `cashe/Homo_sapiens.gene_info.gz` | Archived NCBI human reference used to validate each side in S15 |
| `S18.STRING-PPI-score700.xlsx` | Historical human STRING network for the 480 inputs, required score 700, including the edge worksheet |

Researchers who do not hold these snapshots can contact the corresponding authors listed in the article, quoting the filenames and checksums. Access to each file depends on the source terms and the requester's permissions. The [acquisition instructions](../DATA_ACQUISITION.md) describe authorized acquisition. A current export can differ from the historical snapshot. Without the matching case files and reference, the checkout supports the bundled check but cannot establish the two historical results independently.

## Run the offline calculation

Choose a new private output directory. The verifier checks input file hashes before and after copying them, executes the distributed stage scripts, then reads the generated workbooks. Stage console output can be redirected to a local log.

```sh
micromamba run -n np-python python reproducibility/verify_case.py replay \
  --inputs /path/to/authorized-snapshots --out /path/to/new-private-run
```

1. **S14** retains GeneCards relevance scores ≥31 and takes the union with the genes in the saved S13 Open Targets table (score ≥0.1). The case contains 1,521 distinct disease genes.
2. **S15** validates the 3,438 drug symbols and 1,521 disease symbols against the archived human reference. **S16** intersects the 3,436 accepted drug symbols with all 1,521 accepted disease symbols, producing 480 genes.
3. **S19** reads the archived S18 edge table, ranks the largest connected component, and applies the distributed defaults for composite rank and consensus. The verifier disables Cytoscape for this step and checks all 44 selected identities. Supplying the saved S18 edges fixes the network used for ranking.

These gene-set calculations run offline and are deterministic for the specified files, scripts and locked Python environment. Upstream S2, S6, S7, S13 and a fresh S18 query external services. S4, S8, S9 and S15 can require the network on cache misses. S20 queries KEGG and uses the installed GO annotations. S20b may download pathway files. A new online analysis can therefore yield different results.

## Check an existing output directory

```sh
micromamba run -n np-python python reproducibility/verify_case.py check /path/to/archived-or-regenerated-tables
```

This reads the intersection worksheet in S16 and the final-selection flag in the S19 scoring worksheet. It checks uniqueness and counts and compares a SHA-256 digest of each sorted gene list with the corresponding original archived worksheet. Each symbol is encoded as UTF-8 followed by a newline. A different set of the same size fails. All three verifier commands return a nonzero exit status on failure. Checksums of entire regenerated Excel files may vary with file metadata.

The revised replay includes S15 and updates confidence labels in its local copy of the archived S18 workbook. It uses the archived numerical edge scores.

Run the offline regression tests from the package root with `python reproducibility/test_review_fixes.py`. They check human-gene filtering, workbook and Cytoscape confidence assignments, run lineage, and protection of existing output directories. The Cytoscape test inspects the outgoing network data locally.

## Verification during revision

On 30 November 2026 the authors created fresh Python and R prefixes from these locks and checked their installed package builds. All eight R namespaces listed above loaded. From a clean local Git clone of the revised distribution, with network access disabled for the computation, the bundled check passed and the original three-stage replay reproduced the archived 480 and 44 gene identities. Checking the original S16/S19 tables also passed. Replacing one gene symbol in a test copy of S16 while preserving the row count caused the verifier to exit with a mismatch.
