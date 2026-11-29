# Obtain external data for local analysis

Read [DATA_LICENSES.md](DATA_LICENSES.md) before obtaining or sharing data.
These instructions replace bundled database exports; they do not grant access
or redistribution rights. Use a private working copy when loading data subject
to source-specific restrictions. Keep acquired data and generated outputs out
of public commits and release archives unless their redistribution has been
reviewed.

## GeneCards input for S14

1. Visit [GeneCards](https://www.genecards.org/) and review its current terms and
   the access rights for your intended use. Request provider permission where
   required; do not use scraping or an alternative account to bypass access
   restrictions.
2. For the manuscript's example, search for **depression**. The workflow's
   corresponding Open Targets disease identifier is `MONDO_0002050`.
   Do not substitute the separate insomnia search for this disease input.
3. Use the provider-authorized search-results export, if available under your
   access agreement. If it is unavailable, request authorized access from the
   provider instead of constructing an automated download workaround.
4. Preserve the original copyright and source notices. Save the permitted CSV
   as `S14.GeneCards.csv` in your local working directory. The S14 parser expects
   the columns in this order:

   ```text
   Symbol,Name,Type,Relevance Score,Knowledge
   ```

   The first four columns are used by the parser; the final column is retained
   in the input format. Do not strip the provider's leading notice lines:
   the parser locates the `Symbol` header and skips those lines when reading.
5. Record the exact query, acquisition date, source release if supplied, export
   settings, applicable access terms, and a checksum of the unmodified export.
   A local checksum can be recorded with:

   ```bash
   shasum -a 256 S14.GeneCards.csv
   ```

6. Place `S13.疾病靶点.xlsx` alongside the permitted CSV. The included Open Targets
   workbook contains 652 genes at score >= 0.1. S14 applies the existing
   `GC_RELEVANCE_MIN = 31.0` setting to GeneCards records. Then run locally:

   ```bash
   python S14.merge_disease_gene_symbols.py
   ```

   The output is `S14.全部疾病GeneSymbol-纳入.xlsx`. It combines both sources and
   therefore must not be treated as newly unrestricted data merely because a
   Python script generated it.

The source CSV is intentionally absent from this distribution. No GeneCards
account, credential, or restricted export is supplied. Current search results
may differ from the historical snapshot; the counts reported in the paper are
not a promise about a new export.

## Other sources and local stages

| Source / stages | Acquisition and expected local artifacts |
| --- | --- |
| TCMSP, S2-S9 | The author input is `S1复方表.xlsx`. Obtain the relevant legacy records via the [official legacy database](https://old.tcmsp-e.com/tcmsp.php), subject to ODbL/DbCL and applicable access rules. Existing retrieval scripts produce `S2.TCMSP成分表.xlsx` and subsequent TCMSP workbooks. The legacy endpoint has moved; scripts' original endpoint constants may need to be checked against the provider before a new online run. This licensing revision does not claim that live retrieval has been retested. |
| HERB 2.0, S2-S7 | Consult the [official site](http://herb.ac.cn/v2) or [alternate site](http://47.92.70.12/). Confirm access and intended-use rights with the provider; public redistribution permission was not verified. The scripts identify the required herb/ingredient records and local workbook schemas. No HERB data are bundled. |
| PubChem, S4 and identifier completion | Use [PUG REST](https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest), respecting service limits and any contributing-source rights. `cashe/pubchem_cache.json` is generated locally and is not included. |
| UniProt / MyGene.info, S8-S9 | Obtain identifier mappings through the documented services under their applicable source conditions. The scripts produce a local combined mapping cache; retain the source labels. |
| Open Targets, S13 | The included disease workbook supplies the query input. `S13.fetch_disease_targets.py` queries the [official GraphQL endpoint](https://api.platform.opentargets.org/api/v4/graphql) and writes `S13.疾病靶点.xlsx`. The retained historical result can be used offline for this stage. |
| NCBI Gene, S15 | The script downloads the [human gene-info file](https://ftp.ncbi.nlm.nih.gov/gene/DATA/GENE_INFO/Mammalia/Homo_sapiens.gene_info.gz) into `cashe/` when absent. Preserve its acquisition details and applicable notices. |
| STRING, S18 | After obtaining lawful upstream inputs and calculating S16, use the [official STRING API](https://string-db.org/help/api/) subject to its access rules. The manuscript's archived setting is human proteins and score 700. Cite STRING, state the filtering, and retain CC BY 4.0 notices if redistributing a covered output. |
| Gene Ontology / KEGG, S20-S20b | Obtain the required annotations and pathways under the respective provider terms. Do not assume that the license on an R package licenses KEGG content. KGML and pathway images must remain local unless redistribution is permitted. |
| SwissTargetPrediction, optional S11 | Check the [service terms](https://www.swisstargetprediction.ch/termsofuse.php). Licensed Materials and service access are different matters; do not run the existing automated retrieval without appropriate authorization. This stage contributed no additional associations to the archived example. |

The omitted S2-S12 and S14-S21 tables are regenerated locally from authorized
inputs using the existing stages. For the locked revision environments and the offline case check, follow the [reproducibility guide](reproducibility/README.md). The [source register](reproducibility/DATA_SOURCES.md) identifies the historical evidence for each database.

## Publication checklist for data

Before adding any acquired data or derived results to a public release, record
their source-specific permissions and attributions and inspect the actual
release contents. The included `.gitignore` helps avoid accidental new commits
but does not untrack old files or clean repository history. Do not copy the
authors' local revision backups into the software release.
