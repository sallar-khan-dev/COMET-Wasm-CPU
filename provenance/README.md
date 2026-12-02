# Provenance and curation record

All selected original files were copied from the supplied archive of commit `e204cccf3d049bc99821a410baca258bc1aef2b0`. The archived final branch and the live GitHub final branch identified the same commit at inspection. The two latest uploaded ZIPs had identical file paths, sizes and CRCs. The four older uploaded snapshots contained no file paths absent from the final snapshot; some same-path contents differed. The additional live corrected branch was inspected through its Git tree and likewise contained no absent paths. This supports using the latest snapshot rather than merging old code over the final implementation; it does not make the older versions dispensable as historical evidence.

| File | Meaning |
|---|---|
| [`BRANCHES.tsv`](BRANCHES.tsv) | Six live branch names, full commit IDs and comparison counts |
| [`FILES.tsv`](FILES.tsv) | Source-path label, curated path, original byte count and SHA-256, and selection reason for each retained original file |
| [`EXCLUDED_FILES.tsv`](EXCLUDED_FILES.tsv) | Full excluded-file inventory and selection reason |
| [`EDITORIAL_RENAMES.json`](EDITORIAL_RENAMES.json) | Reversible path and terminology changes, revised-file hashes and original-byte restoration offsets |
| [`CURATION_SUMMARY.json`](CURATION_SUMMARY.json) | Counts and volume of retained and omitted original files |
| [`FROZEN_SOURCE_RECOVERY.json`](FROZEN_SOURCE_RECOVERY.json) | Exact checkpoint-matching route-source reconstruction, preserved original and transformation |
| [`REVIEW_CHECKS.json`](REVIEW_CHECKS.json) | Results of portable review checks performed during curation |

New Markdown documentation, indexes and portable scripts are not copies from the source commit. The original file manifest intentionally covers only retained original files, not these additions. Original scientific measurements and negative findings are retained. The revised publication copy uses neutral research terminology; affected paths and text are recorded in a reversible editorial change manifest. Original source checksums are verified after reversing those edits. The final archive contained a stale `serving/common_ingress/src/routes.rs` that did not match the recorded frozen source checksum. A recovered source version was reconstructed from that committed file using the archived scaled-model routing change and three recorded MLP-width IDs. Its SHA-256 exactly matches the frozen checkpoint; the original committed version and exact byte replacement are separately retained. This is a source-provenance recovery, not a new experiment or a change to the frozen scheduler. The selected-file layout can be reconstructed by [`../scripts/restore_original_layout.py`](../scripts/restore_original_layout.py).

The frozen scheduler checkpoint names one compiled ingress executable that is not included in the curated source archive; its expected hash remains recorded. The Python integrity check distinguishes omitted frozen binary artifacts from retained source/checkpoint entries and verifies the recovered route source against its exact frozen SHA-256. The curated repository is **not** a complete raw-data preservation solution. Do not delete the original Git history, full HPC workspace or independent archival copy solely because this artifact has been created.

No comprehensive software/dataset licensing or security audit has been performed. Common credential token patterns were screened in the selected files during curation; the absence of matches is not a guarantee of absence of secrets. Review data-sharing permissions before making a new repository public.

## Editorial terminology revision

The publication copy uses neutral research terminology in file names, paths, source comments, strings and report labels. Numerical evidence and frozen decision code are unchanged. The editorial manifest preserves original bytes in reversible encoded form solely to verify provenance and reconstruct the original source layout. Original-path labels in the TSV inventories use the revised terminology; exact retained paths can be recovered using the restoration tool. The restoration destination is outside this repository and intentionally recreates historical names. Historical experiment runners have not been rerun after these editorial changes.
