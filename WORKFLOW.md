# Running a formulation–disease analysis

Run from the NP-Agent checkout using the [locked environments](reproducibility/README.md). Start Cytoscape with cyREST to render the regulatory network. Choose the Python interpreter in the Python environment and the Rscript executable in the enrichment environment.

```sh
python run_workflow.py --input-dir /path/to/private/inputs \
  --output-dir /path/to/runs/case-01 --source-mode snapshots \
  --rscript /path/to/np-r/bin/Rscript
```

The input directory contains the S1 formulation workbook, the single-disease S13 input workbook, and the authorized GeneCards export. Use the [filename guide](FILENAMES.md) and the distributed workbook headers. Each output directory must be new. The runner copies the inputs, then runs the stages there. Fixed worksheet and file names serve as interfaces inside each run. For a second set of parameters or a retry, choose a different output directory.

In snapshot mode, also supply both S2 ingredient workbooks, both S6 and both S7 target workbooks, the S13 Open Targets association workbook, and the S18 score-700 edge workbook for **this exact case and intersection**. The S2/S6/S7 files must match the formulation and screening choices. Obtain the files as described in [DATA_ACQUISITION.md](DATA_ACQUISITION.md). Snapshot mode still runs S18b, enrichment and pathway rendering, which can access live services. For a fully offline check of the historical intersection and ranking, use the M6 verifier.

With `--source-mode live`, the runner invokes the existing retrieval scripts at these stages. This requires authorized service access and available endpoints. See the acquisition notes for the legacy TCMSP endpoint. The default excludes optional SwissTargetPrediction associations. Pass `--predict` only for an authorized prediction run. With predictions disabled, the runner writes an empty S11 workbook so downstream readers use database associations. An optional `cashe/` directory beneath the inputs supplies the stage caches.

## Minimal end-to-end example with verification

Start from the repository root in the locked Python environment. Install the R environment and start Cytoscape with cyREST. Put the formulation workbook, one-row depression workbook and authorized GeneCards export in the input directory. Use the archived S2 (both sources), S6 (both), S7 (both), S13 Open Targets and score-700 S18 workbooks. Include the matching PubChem, gene-mapping and NCBI caches under `cashe/`. Supply the permitted snapshots listed in the acquisition guide. The full run also uses live services for downstream STRING and KEGG steps. [Environment setup](reproducibility/README.md) · [Input acquisition](DATA_ACQUISITION.md) · [Historical checksums](reproducibility/snapshot-files.sha256)

```sh
python run_workflow.py --input-dir /private/xiaoyao-depression-inputs \
  --output-dir /private/xiaoyao-run-01 --source-mode snapshots --gc-cutoff 31 \
  --annotation-background --rscript /path/to/np-r/bin/Rscript
python reproducibility/verify_case.py check /private/xiaoyao-run-01
```

The tested run finished at S21. Expected verification output is `PASS  intersection: 480 distinct symbols match the archived worksheet` and `PASS  core targets: 44 distinct symbols match the archived worksheet`. Inspect `status.json` for `complete`. The `logs/` directory contains 25 stage JSON records. The S16 and S19 workbooks contain the checked gene lists. The S21 workbook contains 1,157 gene–ingredient associations, covering all 44 targets and 406 ingredients. Live enrichment terms and plots depend on the queried annotations. The shorter offline replay in the reproducibility guide checks S14–S19 without running the entire workflow.

## Audit records and exploratory runs

The driver creates a new directory for every run. An existing output directory causes it to stop before writing there. Each stage can therefore use its standard workbook names. When invoking stage scripts directly, create a fresh working directory for each branch to preserve earlier files.

`run.json` records a unique run ID, start time and effective driver parameters. `status.json` records the run outcome. The JSON files in `logs/` identify stage commands, execution or snapshot mode, timestamps, input and output hashes, script hashes, and database metadata supplied by the researcher. For an imported S18 workbook, the driver corrects confidence labels in the run's working copy and records how many labels changed.

For a follow-up, pass the previous run directory and choose a new output directory. The example assumes the inputs and snapshots match the follow-up case, including its S18 network.

```sh
python run_workflow.py --input-dir /path/to/follow-up-inputs \
  --output-dir /path/to/runs/follow-up --parent-run /path/to/runs/baseline \
  --gc-cutoff 31 --request-file /path/to/instruction.txt --agent-client Codex \
  --decision-note "Use the integer GeneCards cutoff selected after inspecting the threshold scan."
```

The child manifest records the parent run ID, the SHA-256 digest of its manifest, and the old and new values of changed driver parameters. The optional UTF-8 instruction is copied verbatim to `request.txt` in the run directory and identified by checksum. The client name and decision note are operator-supplied. Coding-client conversations, actions outside the driver, and exploratory branches that the researcher does not link require separate records. An abruptly terminated process may leave a running status and a partial stage log.

## Stage dependencies

Read each row as “recompute the stage when a listed input changes.” Follow the affected products through subsequent rows. H and T identify HERB and TCMSP. The driver performs a full run into a new directory; this table also supports selective reruns using the individual scripts.

```mermaid
flowchart LR
  S1 --> S2 --> S3 --> S4 --> S5
  S1 --> S6H
  S4 --> S6T --> S8
  S4 --> S7H
  S4 --> S7T --> S9
  S8 -. mapping cache .-> S9
  S1 & S6H & S7H & S8 & S9 --> S10
  S5 & S10 --> S11
  S6H & S7H & S8 & S9 & S11 --> S12
  Disease --> S13
  S13 & GeneCards --> S14
  S12 & S14 --> S15
  S12 & S14 & S15 --> S16
  S1 & Disease & S4 & S5 & S7H & S9 & S11 & S16 --> S17
  S14 & S16 --> S18 --> S19
  S19 --> S18b
  S19 & S12 --> S20
  S19 & S20 --> S20b
  S19 & S4 & S5 & S7H & S9 & S11 --> S21
```

| Stage | Direct inputs and dependencies |
| --- | --- |
| S2H, S2T | S1 formulation, respective source |
| S3 → S4 → S5 | Both S2 tables → screening → identifier checks → deduplication |
| S6H / S6T | S1 / S4 TCMSP |
| S7H / S7T | S4 retained ingredients for the respective source |
| S8 / S9 | S6T / S7T plus the gene-name mapping cache shared with S8 |
| S10 / S11 | S1, S6H, S7H, S8, S9 / S5 and S10 for optional prediction |
| S12 | S6H, S7H, S8, S9, S11 |
| S13 / S14 | Disease name and Open Targets ID / S13 associations, GeneCards export, disease label and relevance cutoff |
| S15 / S16 | S15 validates S12 and S14 against the human NCBI reference. S16 checks both input symbol sets against the S15 report and intersects only symbols accepted on both sides. |
| S17 | Formulation and disease label, S4, S5, S7H, S9, S11, S16 |
| S18 / S19 | S16 intersection, S14 scores if an input cap applies / S18 protein network |
| S18b / S20 | S19 core genes → core-gene STRING network / S19 foreground and S12 drug-gene universe for enrichment |
| S20b / S21 | S19 and S20 / S19 core list plus S4, S5, S7H, S9, S11 |

For example, changing the GeneCards cutoff affects S14, S15 and S16. A change in the intersection requires new S17 and S18 results before recomputing S19 and its dependents. The ingredient workbooks can be reused. A snapshot from an earlier intersection cannot substitute for a new S18 query.

## Second combination: a two-material formulation and metabolic syndrome

This is a step-by-step reuse example. Its outputs must be calculated for the supplied records.

1. Create a new private input folder. Copy the **structure** of the S1 workbook, replace its example rows with 黄连 (Coptidis Rhizoma) and 黄芩 (Scutellariae Radix), and fill in the names used by the intended databases. Inspect the matched herb IDs and ingredient records after retrieval. This two-material formulation defines the computational input.
2. Keep the header in `S13疾病.xlsx`. Replace the example row with `代谢综合征` and `EFO_0000195`, the [Open Targets identifier for metabolic syndrome](https://platform.opentargets.org/disease/EFO_0000195). Obtain the permitted GeneCards export for **metabolic syndrome**, retain its source notices and save it as `S14.GeneCards.csv`. Check the search term in the export.
3. Specify a GeneCards cutoff for this study. The value 31 in the Xiaoyao case was an exploratory decision for that particular dataset. Supply the chosen value explicitly when invoking the driver. For example, from the package directory, after setting the numeric shell variable `GC_CUTOFF` to your chosen cutoff, run:

   ```sh
   python run_workflow.py --input-dir /path/to/coptis-scutellaria-metabolic/inputs \
     --output-dir /path/to/runs/metabolic-01 --source-mode live \
     --gc-cutoff "${GC_CUTOFF:?set a numeric cutoff}" --rscript /path/to/np-r/bin/Rscript
   ```

4. Inspect S14 for the chosen disease and both evidence sources, then inspect the S16 intersection list. Check that the S17 node table and figure carry the new disease label and that material nodes correspond to the input materials with ingredient–target evidence. Follow the resulting S18 edges through S19 ranking, S20 enrichment and S21 ingredient mapping. An empty intersection leaves no network to prioritize. Record that finding and revisit inputs before interpreting downstream results.

## Stage records

Each driver step writes a JSON record in `logs/`. Records contain the UTC start and end times, execution mode, command, script and driver digests, direct input and output file hashes, and completion status. Script defaults that are not command-line options can be traced to the recorded script hash. Console output from executed scripts is saved alongside the records. For online stages a successful process exit can include a skipped optional plot or provider warning; inspect the log and listed output files.

Pass `--source-metadata /path/to/sources.json` to attach known releases or acquisition dates to the corresponding stage keys. For example:

```json
{"13": {"provider": "Open Targets", "query_date": "2026-08-19", "release": null}}
```

This entry describes the saved Xiaoyao case workbook. Supply case-specific evidence for your run. An omitted entry is written as null. The run timestamp records local execution. It cannot establish when a reused source workbook was queried.
