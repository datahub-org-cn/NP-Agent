# Data licensing and distribution

Terms reviewed on **2026-11-28**. This is the date of the licensing review, not
the acquisition date or release identifier of the historical analysis data.
The source-specific decisions below apply to this revised distribution.

The [MIT License](LICENSE) applies to NP-Agent's original software and software
documentation. It grants no additional rights in third-party data, services,
software, or database-derived content. No repository-wide CC BY 4.0 data grant
is made. A database article's publication license is not treated as a license
for the database itself.

## Sources and terms

| Source | Official terms or evidence reviewed | Redistribution assessment | Treatment in this distribution |
| --- | --- | --- | --- |
| GeneCards / LifeMap Sciences | [GeneCards terms](https://www.genecards.org/Guide/Terms); [official overview](https://docs.genecards.org/genecards/guide/homepage/overview); copyright notices in the two original CSV exports. The export notices require written permission for non-academic research. The full terms page returned HTTP 403 during this review. | An unrestricted public redistribution grant was **not established**. Academic access is not treated as permission to place an export under CC BY 4.0. | Both the depression export `S14.GeneCards.csv` and the separate insomnia export are omitted. Tables and outputs containing, or selected using, those records are also withheld from this package pending a separate redistribution assessment. Use the manual acquisition instructions. |
| TCMSP, legacy version 2.3 | The [legacy official database page](https://old.tcmsp-e.com/tcmsp.php) states [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) for the database and [DbCL 1.0](https://opendatacommons.org/licenses/dbcl/1-0/) for its individual contents. | Redistribution is permitted subject to those terms, including applicable attribution, notice retention, and share-alike obligations. This is **not** CC BY 4.0. The terms of the new TCMSP platform are not inferred from the legacy license. | No TCMSP extracts are bundled in this revision. In particular, mixed TCMSP/HERB tables are not relicensed under MIT or CC BY 4.0. Obtain the appropriate legacy source data and comply with its terms. |
| HERB 2.0 | [Official site](http://herb.ac.cn/v2) and [published alternate site](http://47.92.70.12/). The HTTP sites returned a JavaScript application shell; the HTTPS site timed out. No explicit database redistribution license was verified from the accessible material. | **Unverified**. Free access and the journal article's license are insufficient evidence of a database redistribution grant. | HERB extracts and mixed-source derivatives are omitted. Confirm the applicable access and redistribution rights with the provider before use or redistribution. |
| Open Targets Platform | [Official data license](https://platform-docs.opentargets.org/licence): CC0 1.0, distinct from the license on Open Targets software. | Redistribution is permitted under the provider's CC0 dedication. The provider requests citation. | `S13.疾病靶点.xlsx` is retained under CC0 1.0. It contains only Open Targets associations, not the GeneCards union. Attribution and transformation details are given below. |
| STRING | [Official access and licensing page](https://string-db.org/cgi/access): CC BY 4.0 for STRING data and listed outputs; third-party material retains its own terms. | Redistribution of covered STRING outputs is permitted with attribution, a license link, and identification of changes. | No case-specific STRING network is bundled because its selected genes arise from the mixed-source analysis. This is a conservative decision about the case artifact, not a claim that STRING prohibits redistribution. |
| PubChem | [NCBI policies](https://www.ncbi.nlm.nih.gov/home/about/policies/) and [PubChem usage guidance](https://pubchem.ncbi.nlm.nih.gov/docs/usage-guidelines). NCBI distinguishes government-created information from contributed content with its own rights. | No single blanket license is inferred for all contributed PubChem content. Check the contributing source and field before redistribution. | The PubChem query cache and compound tables are omitted. Users obtain the required identifiers through authorized source access. |
| UniProt | [Official license](https://www.uniprot.org/help/license), also available through the [official help API](https://rest.uniprot.org/help/license): CC BY 4.0 for copyrightable database content, with other rights reserved where applicable. | Covered data may be redistributed with the required attribution and notices. | No saved UniProt/MyGene mapping cache is bundled. This does not relicense underlying TCMSP records. |
| MyGene.info | [Official source documentation](https://docs.mygene.info/en/latest/doc/data.html) lists aggregated upstream resources. A blanket redistribution license for every returned field was not established in this review. | Check the relevant underlying annotation source; do not infer a data license from the service's software license. | The combined mapping cache is omitted. |
| NCBI Gene | [NCBI data policies](https://www.ncbi.nlm.nih.gov/home/about/policies/) and the [human gene-info download](https://ftp.ncbi.nlm.nih.gov/gene/DATA/GENE_INFO/Mammalia/Homo_sapiens.gene_info.gz). Government-produced material is public domain; contributed content can carry separate rights. | Apply the NCBI policy and any applicable source notices. | The downloaded gene-info cache and case-specific validation reports are not bundled; S15 obtains its reference file locally when needed. |
| Gene Ontology | [Official citation and licensing policy](https://geneontology.org/page/use-and-license): CC BY 4.0 for GO data and data products, with attribution and release identification. | Redistribution is permitted subject to the license and attribution requirements. | No case-specific GO enrichment output is bundled because it uses the mixed-source target set. |
| KEGG | [Official copyright and access conditions](https://www.kegg.jp/kegg/legal.html): copyright Kanehisa Laboratories; academic website access is allowed, non-academic use requires a commercial license, and academic service providers require an appropriate license. | A general open redistribution grant for downloaded KGML and pathway images was not established. | Downloaded `hsa*.xml`, pathway images, and mixed GO/KEGG case outputs are omitted. Obtain appropriate permission before reuse beyond the applicable terms. |
| SwissTargetPrediction (optional) | [Official terms](https://www.swisstargetprediction.ch/termsofuse.php): Licensed Materials are CC BY 4.0, while website Content and access have separate restrictions, including restrictions on automated retrieval. | Distinguish the Licensed Materials grant from permission to use the service. Automated access is not authorized merely by the availability of the script. | Saved predictions and caches are omitted; the reported case has no additional target associations from this optional stage. Do not run automated access without suitable authorization. |

## Explicitly included data files

| File | Origin and transformation | Applicable terms |
| --- | --- | --- |
| `S1复方表.xlsx` | Input prepared by the NP-Agent authors: eight medicinal materials and their names. | CC BY 4.0 for the authors' original contribution; credit NP-Agent contributors and cite the accompanying manuscript. |
| `S13疾病.xlsx` | Disease input prepared by the NP-Agent authors, including `MONDO_0002050`. | CC BY 4.0 for the authors' original contribution; credit NP-Agent contributors and cite the accompanying manuscript. No rights over third-party ontology content are asserted. |
| `S13.疾病靶点.xlsx` | Open Targets disease associations retrieved and formatted by `S13.fetch_disease_targets.py`; score cutoff 0.1; 652 genes in the retained table. This is not a raw full-database dump. | Open Targets CC0 1.0. Attribute Open Targets Platform, link its [license](https://platform-docs.opentargets.org/licence) and [citation guidance](https://platform-docs.opentargets.org/citation), and describe the filtering and spreadsheet conversion when reporting these data. |

License links: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/),
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
The reviewed licensing date does not establish the database release used in the
historical analysis. Do not invent release identifiers from file modification
times. For a new acquisition, record the source, release (if available), query,
date, applicable terms, and local file checksum.

## Mixed sources and historical copies

Combining records does not remove source-specific conditions. The revised
distribution omits archived S2-S12 database-derived workbooks (including the
empty optional-prediction output), S14-S21 case outputs, query caches, and
reports or figures that could reproduce these materials. The original files
are retained outside the distribution solely for the authors' local work and
are not offered as an alternative public download.

This local change does not remove older copies from a remote repository,
commit history, release asset, or third-party archive. Those publication
locations must be reviewed before claiming that historical public copies have
been removed. Retain source copyright notices in any lawfully acquired local
input; removing a notice does not change the rights in the data.
