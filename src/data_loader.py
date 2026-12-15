from __future__ import annotations

from pathlib import Path
from typing import Dict

import numpy as np
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"

FILES = {
    "degs_full": DATA_DIR / "GSE214334_DEGs_full_n18.csv",
    "degs_core": DATA_DIR / "GSE214334_DEGs_robust_core_67.csv",
    "ora_immune": DATA_DIR / "GSE214334_ORA_pure_immune.csv",
    "phenodata": DATA_DIR / "GSE214334_phenodata_audited.csv",
}


def _wrap_gene_list(genes_str: str, per_line: int = 6) -> str:
    """Format semicolon-separated genes into clean multi-line HTML for Plotly hover."""
    if pd.isna(genes_str) or not str(genes_str).strip():
        return "-"
    genes = [g.strip() for g in str(genes_str).split(";") if g.strip()]
    lines = [", ".join(genes[i : i + per_line]) for i in range(0, len(genes), per_line)]
    return "<br>".join(lines)


def _clean_pathway_label(term: str, max_len: int = 48) -> str:
    """Create readable Y-axis labels while keeping full IDs in hover."""
    text = str(term).split(" (GO:")[0].split(" R-HSA-")[0].strip()
    return text if len(text) <= max_len else text[: max_len - 3].rstrip() + "..."


@st.cache_data(show_spinner=False)
def load_all_datasets() -> Dict[str, pd.DataFrame]:
    """Load, validate, and enrich all four core CSV assets."""
    missing = [str(path) for path in FILES.values() if not path.exists()]
    if missing:
        raise FileNotFoundError(
            "Missing required data file(s):\n" + "\n".join(missing)
        )

    # 1. Full DEGs (n=18)
    degs_full = pd.read_csv(FILES["degs_full"])
    degs_full["Geneid"] = degs_full["Geneid"].astype(str).str.strip()
    degs_full["Robust_in_n15"] = (
        degs_full["Robust_in_n15"].fillna(False).astype(bool)
    )
    degs_full["padj_plot"] = degs_full["padj"].clip(lower=1e-300)
    degs_full["neg_log10_padj"] = -np.log10(degs_full["padj_plot"])
    degs_full["Direction"] = np.where(
        degs_full["log2FoldChange"] >= 0, "Up-regulated", "Down-regulated"
    )

    # 2. Robust Core 67 Biomarkers
    degs_core = pd.read_csv(FILES["degs_core"])
    degs_core["Geneid"] = degs_core["Geneid"].astype(str).str.strip()
    degs_core["Direction"] = np.where(
        degs_core["log2FoldChange"] >= 0, "Up-regulated", "Down-regulated"
    )
    degs_core["abs_log2FC"] = degs_core["log2FoldChange"].abs()
    degs_core = degs_core.sort_values(by="padj", ascending=True).reset_index(drop=True)

    # 3. Pure Immune ORA Pathways (17 pathways)
    ora_immune = pd.read_csv(FILES["ora_immune"])
    ora_immune["Short_Term"] = ora_immune["Term"].apply(_clean_pathway_label)
    ora_immune["Genes_Hover"] = ora_immune["Genes"].apply(_wrap_gene_list)
    ora_immune["Database"] = ora_immune["Gene_set"].replace(
        {
            "Reactome_2022": "Reactome",
            "GO_Biological_Process_2023": "GO Biological Process",
            "KEGG_2021_Human": "KEGG",
        }
    )
    ora_immune = ora_immune.sort_values(
        by="neg_log10_padj", ascending=True
    ).reset_index(drop=True)

    # 4. Audited Phenodata (n=18)
    phenodata = pd.read_csv(FILES["phenodata"])
    phenodata["GreyMatter_Flag"] = (
        phenodata["GreyMatter_Flag"].fillna(False).astype(bool)
    )

    return {
        "degs_full": degs_full,
        "degs_core": degs_core,
        "ora_immune": ora_immune,
        "phenodata": phenodata,
    }


if __name__ == "__main__":
    data = load_all_datasets()
    for name, df in data.items():
        null_summary = df.isna().sum()
        nulls = null_summary[null_summary > 0].to_dict()
        print(f"[OK] {name}: {df.shape[0]} rows x {df.shape[1]} cols | nulls: {nulls}")