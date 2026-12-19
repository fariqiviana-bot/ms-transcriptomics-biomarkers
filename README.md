# MS NAWM Biomarker Explorer

Reproducible bulk RNA-Seq analysis pipeline and interactive web application for studying differential gene expression and immune pathways in **Multiple Sclerosis (MS)** normal-appearing white matter (NAWM) using public dataset **GSE214334**.

**Live Application:** [ms-nawm-biomarker-explorer.streamlit.app](https://ms-nawm-biomarker-explorer.streamlit.app/)

---

## Overview

Post-mortem transcriptomic analyses of MS normal-appearing white matter are sensitive to technical defects, post-mortem interval (PMI) imbalance, and accidental gray-matter inclusion. This repository documents a four-stage auditing and modeling pipeline alongside a deployed Streamlit interface designed for inspecting differential expression and pathway enrichment results without running notebooks.

| Metric | Value | Notes |
| :--- | :--- | :--- |
| **Dataset** | `GSE214334` | Human post-mortem CNS NAWM (NCBI GEO) |
| **Cohort Size** | `n = 18` | 7 Controls vs. 11 MS (3 RRMS, 4 SPMS, 4 PPMS) |
| **Tested Genes** | `20,636` | Filtered expression matrix rendered in Volcano Explorer |
| **Sensitivity Concordance** | `r = 0.954` | Genome-wide `log2FoldChange` correlation (`n = 18` vs. `n = 15`) |
| **Consensus DEGs** | `67` | Shared across primary and sensitivity models (`45` up, `22` down) |
| **Filtered Immune Pathways** | `17` | Non-ribosomal enriched terms (`>= 3` overlapping genes) |

---

## Interactive Web Application

Built with **Streamlit** and **Plotly** using hybrid WebGL and SVG rendering to display all `20,636` tested genes without lag.

| Interactive Volcano Explorer (`n = 18` Primary GLM) | Audit Overview & Covariate QC (`PMI` vs. `Neuronal_Score`) |
| :---: | :---: |
| ![Interactive Volcano Plot](figures/app_volcano_preview.png) | ![Audit Overview](figures/app_audit_preview.png) |

### Modules
1. **Audit Overview:** Cohort summary metrics, overview of the three artifact-control steps, and an interactive `PMI` vs. `Neuronal_Score` plot marking the three flagged samples.
2. **Interactive Volcano Plot:** Adjustable `padj` and `|log2FC|` sliders, `n = 15` consensus overlays, multi-gene search (including `HLA-DRB1`, `IGKC`, `IGHG1`, `ALOX15B`, and `TTR`), and a summary table of pinned genes.
3. **67 Consensus Biomarkers Explorer:** Searchable table with direction filtering (`45` up, `22` down), column sorting, and CSV export.
4. **17 Pure Immune Pathways Explorer:** Interactive dotplot and barplot with gene-set details on hover, a pathway inspector showing overlap with the 67 consensus genes, and CSV export.

---

## Repository Structure

```text
ms-transcriptomics-biomarkers/
├── app.py                          # Streamlit application entry point
├── requirements.txt                # Python dependencies
├── .streamlit/
│   └── config.toml                 # Custom theme and layout settings
├── src/
│   ├── data_loader.py              # Cached data loading (@st.cache_data) and pathlib handling
│   └── charts.py                   # Plotly visualization builders
├── notebooks/
│   ├── 01_ms_data_audit_qc.ipynb
│   ├── 02_ms_confounders_pca.ipynb
│   ├── 03_ms_pydeseq2_deg.ipynb
│   └── 04_ms_pathway_enrichment.ipynb
├── data/
│   └── processed/                  # Cleaned count matrix, audited metadata, DEG and ORA tables
└── figures/                        # QC plots, enrichment figures, and application screenshots
```

---

## Analysis Pipeline and Findings

### 1. Data Integrity and QC (`01_ms_data_audit_qc.ipynb`)
- Audited the raw `featureCounts` matrix and aligned sample order with clinical phenodata prior to normalization.
- Resolved four formatting and alignment issues: removed genomic annotation columns (`Chr`–`Length`), stripped trailing whitespace from `Sample_ID`, corrected reversed sample ordering, and removed 3 malformed split rows (`ANK2`) containing `39` `NaN` values.
- **Clean Matrix:** `60,285` genes × `18` samples (`int64`, `0` `NaN`, `0` duplicates), with `28,324` reliably expressed genes (`>= 10` counts in `>= 3` samples).
- **Library Size QC:** `15.45M`–`25.24M` reads per sample (median `20.96M`, max/min ratio `1.63x`), with no failed samples or group-level depth bias.

### 2. Confounders, PCA, and Tissue Purity (`02_ms_confounders_pca.ipynb`)
- **Covariate Balance (Control `n = 7` vs. MS `n = 11`):** `Gender` (Fisher's exact `p = 1.000`) and `Age` (Mann-Whitney U `p = 0.294`) were balanced. **`PMI`** differed significantly between groups (`p = 0.0127`; Control median `27.0h` vs. MS `19.0h`).
- **PCA (`28,324` genes, `log2(CPM + 1)`):** `PC1` (`42.25%`) and `PC2` (`11.14%`) accounted for `53.39%` of total variance. `PMI`, `Age`, `Gender`, and `Library_Size` showed no significant association with `PC1` or `PC2` (`p > 0.08`).
- **Gray-Matter Contamination:** `PC1` loadings and cell-type marker expression identified cortical gray-matter inclusion (`Neuronal_Score` `7.84–8.58` vs. `2.16–5.07` baseline, paired with reduced `MBP`/`MOG` expression) in three SPMS samples (`SPMS_NAWM_10`, `SPMS_NAWM_12`, `SPMS_NAWM_13`). In contrast, `PPMS_NAWM_06` showed elevated `AIF1` and `PTPRC`, consistent with neuroinflammatory activity rather than neuronal contamination.

### 3. Differential Expression and Sensitivity Analysis (`03_ms_pydeseq2_deg.ipynb`)
- **Primary Model (`PyDESeq2`, `n = 18`, `~ PMI_z + Neuronal_z + Disease_state`):** Identified `219` significant DEGs (`padj < 0.05`: `173` up, `46` down), including `144` with `|log2FC| >= 1` (`106` up, `38` down). Adjusting for `Neuronal_Score` controlled neuronal and synaptic confounding.
- **Sensitivity Model (`n = 15`, excluding the 3 flagged SPMS samples, `~ PMI_z + Disease_state`):** Identified `87` DEGs with a `r = 0.954` genome-wide `log2FoldChange` correlation against the primary model, confirming **`67` consensus DEGs** (`45` up, `22` down) shared between both models.
- **Key Candidate Genes:** Consistent upregulation of antigen-presentation (`HLA-C`, `HLA-DRB1`), B-cell/immunoglobulin (`IGKC`, `IGHG1`), and myeloid/microglial (`ALOX15B`) genes, alongside downregulation of `TTR`.

### 4. Pathway Enrichment and Ribosomal Filtering (`04_ms_pathway_enrichment.ipynb`)
- **Over-Representation Analysis (`gseapy` / Enrichr):** Run across `GO Biological Process 2023`, `KEGG 2021 Human`, and `Reactome 2022` using the `44` official upregulated gene symbols (`114` raw significant terms, `padj < 0.05`). Downregulated enrichment (`3` terms, `2` genes) was flagged as underpowered, partly because `8` of the `22` downregulated targets are unannotated `ENSG` identifiers (likely non-coding transcripts) absent from standard pathway databases.
- **Ribosomal Bias Removal:** Ribosomal genes (`RPL*`/`RPS*`) dominated initial enrichment and produced unrelated viral KEGG hits (including `Coronavirus disease`). Applying strict non-ribosomal filtering (`>= 3` overlapping genes) isolated **`17` immune pathways**.
- **Enriched Pathways:** Cytokine and interleukin signaling (`padj = 0.0005`; `IL1RL1`, `CD4`, `IL10RA`, `IL16`, `IRAK3`), B-cell receptor signaling (`IGHG1`, `IGKC`, `NFAM1`), macrophage differentiation, and antigen processing and presentation (`CD4`, `HLA-C`, `HLA-DRB1`).

---

## Local Installation

```bash
git clone [https://github.com/fariqiviana-bot/ms-transcriptomics-biomarkers.git](https://github.com/fariqiviana-bot/ms-transcriptomics-biomarkers.git)
cd ms-transcriptomics-biomarkers
pip install -r requirements.txt
streamlit run app.py
```

---

## Data Source and Author

- **Original Dataset:** NCBI GEO accession `GSE214334`
- **Author:** Viana Fariqi ([GitHub](https://github.com/fariqiviana-bot) | [LinkedIn](https://www.linkedin.com/in/viana-fariqi-a3694a438/))
