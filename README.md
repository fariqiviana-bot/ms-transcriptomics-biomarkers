# MS Transcriptomics Biomarkers (Bulk RNA-Seq)

End-to-end bulk RNA-Seq transcriptomics pipeline to identify differentially expressed genes, biological pathways, and candidate biomarkers in **Multiple Sclerosis (MS)** normal-appearing white matter (NAWM) using public dataset **GSE214334**.

## Dataset Overview
- **Source:** NCBI GEO (`GSE214334`)
- **Tissue:** Human post-mortem CNS normal-appearing white matter (NAWM)
- **Cohort (`n = 18`):** 7 Healthy Controls (`Control`) vs. 11 MS donors (`3 RRMS`, `4 SPMS`, `4 PPMS`)

## Repository Structure
- `notebooks/` — Step-by-step reproducible Google Colab analysis notebooks
- `data/processed/` — Cleaned integer raw count matrix and aligned sample phenodata
- `figures/` — Publication-ready quality control and analysis plots

## Progress & Key Audit Findings
- **Week 1 — Data Audit & QC (`01_ms_data_audit_qc.ipynb`):**
  - Audited raw count matrix (`featureCounts` output) and aligned sample ordering with phenodata.
  - Resolved 4 silent data issues: removed genomic annotation columns (`Chr`–`Length`), stripped trailing whitespaces in `Sample_ID`, aligned mismatched sample order, and removed 3 malformed split rows (`ANK2`) containing `39 NaN` values.
  - **Clean Matrix:** `60,285` genes × `18` samples (`int64`, `0 NaN`, `0` duplicates).
  - **Expression Filtering Preview:** `28,324` reliably expressed genes (at least 10 counts in at least 3 samples).
  - **Library Size QC:** Range `15.45M`–`25.24M` reads (median `20.96M`, max/min ratio `1.63x`); no failed samples or group-level depth bias.
