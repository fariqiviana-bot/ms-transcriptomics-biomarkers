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
 
- **Week 2 — Clinical Confounders, PCA & Cell-Type Audit (`02_ms_confounders_pca.ipynb`):**
  - **Confounder Balance (Control `n=7` vs. MS `n=11`):** `Gender` (Fisher's exact `p = 1.000`) and `Age` (Mann-Whitney `p = 0.294`) are balanced, whereas **`PMI`** shows significant imbalance (`p = 0.0127`; Control median `27.0h` vs. MS `19.0h`), requiring covariate adjustment in Week 3 modeling.
  - **PCA (`28,324` filtered genes, `log2(CPM + 1)`):** `PC1` (`42.25%`) + `PC2` (`11.14%`) capture `53.39%` of total variance. Clinical/technical variables (`PMI`, `Age`, `Gender`, `Library_Size`) showed no significant association with `PC1`/`PC2` (`p > 0.08`).
  - **Silent Biological Artifact Detected:** `PC1` loading inspection and cell-type marker heatmap revealed strong grey-matter/neuronal contamination (`Neuronal_Score` `7.84–8.58` vs. `2.16–5.07` baseline, paired with reduced myelin markers `MBP`/`MOG`) in 3 samples (`SPMS_NAWM_10`, `SPMS_NAWM_12`, `SPMS_NAWM_13`), while `PPMS_NAWM_06` reflects true neuroinflammatory signal (`AIF1`/`PTPRC` high).
  - **Week 3 Modeling Plan:** Primary `PyDESeq2` comparison (`MS` vs. `Control`) adjusting for `PMI` and continuous `Neuronal_Score`, accompanied by a sensitivity analysis excluding the 3 grey-matter-flagged samples (`n = 15`).

- **Week 3 — Differential Expression & Sensitivity Analysis (`03_ms_pydeseq2_deg.ipynb`):**
  - **Primary Model (`PyDESeq2`, `n = 18`, `~ PMI_z + Neuronal_z + Disease_state`):** Identified `219` significant DEGs (`padj < 0.05`: `173` up, `46` down in MS), including `144` strong DEGs (`|log2FC| >= 1`: `106` up, `38` down). Neuronal/synaptic contamination artifacts were successfully controlled.
  - **Sensitivity Analysis (`n = 15`, excluding 3 grey-matter-flagged SPMS samples, `~ PMI_z + Disease_state`):** Identified `87` DEGs with a **`r = 0.954`** genome-wide `log2FoldChange` correlation against the primary model, confirming **`67` robust core DEGs** shared across both models.
  - **Key Validated Immune & MS Biomarkers:** Strong, stable upregulation of antigen-presentation (`HLA-C`, `HLA-DRB1`), B-cell/oligoclonal antibody (`IGKC`, `IGHG1`), and macrophage/microglial inflammation (`ALOX15B`) signatures alongside downregulation of `TTR`.
 
- **Week 4 — Functional Pathway Enrichment (`04_ms_pathway_enrichment.ipynb`):**
  - **ORA (`gseapy` / Enrichr across GO BP, KEGG, Reactome):** Analyzed `44` official upregulated core biomarkers (`114` significant terms, `padj < 0.05`). Downregulated terms (`3` pathways, `2` genes) were flagged as underpowered.
  - **Artifact & Redundancy Audit:** Identified ribosomal gene dominance (`RPL`/`RPS` driving redundant translation and misleading viral/Coronavirus terms) and applied strict non-ribosomal filtering (`>= 3` overlapping genes) to isolate **`17` pure immune pathways**.
  - **Core Enriched MS Biology:** Strong enrichment of **Cytokine & Interleukin Signaling** (`IL1RL1`, `CD4`, `IL10RA`, `IL16`, `IRAK3`), **B-Cell Receptor Signaling** (`IGHG1`, `IGKC`, `NFAM1`), **Macrophage Differentiation**, and **Antigen Processing & Presentation** (`HLA-C`, `HLA-DRB1`, `CD4`).
