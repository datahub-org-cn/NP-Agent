# Working with NP-Agent

Run each stage from a private working directory containing its named inputs. Invoke the stage by its absolute path so it can load adjacent modules. If copying the STRING stages, also copy `string_confidence.py` beside them. Stage help lists its input and output filenames. See [FILENAMES.md](FILENAMES.md) for their English meanings.

## Select the stages needed for the question

| Question | Dependencies and outputs |
| --- | --- |
| Which ingredients are retained? | S1 supplies the formulation. Both S2 branches feed S3 screening, S4 identifier checks and S5 merging. |
| Which drug-associated genes are available? | S6 and S7 retrieve material- and ingredient-level targets. S8 and S9 map TCMSP target names. S10 counts targets, S11 handles predictions, and S12 merges targets. The current S12 reader expects an S11 workbook even when no predictions contributed to the case. |
| How does a disease-score cutoff affect the intersection? | Hold S12 and the S13 Open Targets workbook fixed. Run S14 on the same GeneCards export for each cutoff, then run S15 with the same human reference in each branch. S16 requires a complete S15 report for the current S12 and S14 symbol sets and intersects only the accepted symbols. |
| Which downstream results change? | S17 joins the intersection to material and ingredient tables. S18 queries STRING on S16 genes, and S19 ranks the S18 network. S18b can query the selected S19 genes. S20 enriches them and S20b draws enriched pathways. S21 maps the S19 list back to ingredient records. |

## Preserve the baseline and record the decision

1. Identify the researcher's question, parameter, baseline and proposed value. Record who selected the values and which input snapshot is being reused. Use documented CLI options where available. If a change requires editing code, make the edit in a separate working copy and keep the diff with the run.
2. Create a fresh directory per alternative before running stages with fixed output names. Copy authorized inputs there with their original names. Keep restricted exports, caches, derived gene lists and workbook copies in a private workspace. Follow [DATA_ACQUISITION.md](DATA_ACQUISITION.md) for source access.
3. Record the working directory, commands, effective parameters, software versions, timestamps, input and script digests, and output digests. Record database releases or retrieval dates when known. Mark missing information as unknown. For the threshold replay, the example writes these execution details to a local JSON file and keeps each stage's console log.
4. When using the driver, supply the agreed instruction with `--request-file` and the reason with `--decision-note` when these should be preserved. For a follow-up, pass the earlier run directory with `--parent-run`.
5. Check the result against the generated files and report the scope of the recalculation. For an intersection, check the distinct symbols in the list against the statistics worksheet. If the user requests downstream effects, rerun the dependent stages on the changed branch.

## Worked request

“Using the saved inputs for the Xiaoyao case, compare GeneCards relevance cutoffs 30 and 31. Keep the Open Targets and drug gene sets fixed and report the intersection at each cutoff.”

Use the [recorded session and replay instructions](examples/threshold/SESSION.md). The researcher sets the comparison. The agent selects S14, S15 and S16, executes them in separate directories and reports the checked counts.
