from __future__ import annotations

import pandas as pd
import streamlit as st

from src.charts import build_audit_qc_plot, build_pathway_chart, build_volcano_plot
from src.data_loader import load_all_datasets

# ---------------------------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="MS NAWM Biomarker Explorer | GSE214334",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

_ST_VER = tuple(int(p) for p in st.__version__.split(".")[:2])
STRETCH_KW = {"width": "stretch"} if _ST_VER >= (1, 50) else {"use_container_width": True}
PLOT_CFG = {"displayModeBar": "hover", "displaylogo": False}

# ---------------------------------------------------------------------------
# Bespoke Bio-SaaS Design System (Dot-Grid Canvas + 24px Flat White Islands + 999px Pills)
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #18201D;
    }

    /* Hide redundant Streamlit sidebar & chrome completely */
    section[data-testid="stSidebar"],
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"],
    #MainMenu,
    footer {
        display: none !important;
    }

    [data-testid="stHeader"] {
        background: transparent !important;
    }

    /* Architectural dual-tone sage & mist-blue dot-grid canvas */
    [data-testid="stAppViewContainer"] {
        background-color: #F4F6F5;
        background-image:
            radial-gradient(#C5D2CC 1.05px, transparent 1.05px),
            radial-gradient(#C8D5E2 1.05px, #F4F6F5 1.05px);
        background-size: 24px 24px;
        background-position: 0 0, 12px 12px;
    }

    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 3rem !important;
        max-width: 1320px !important;
    }

    /* Guaranteed Opaque Flat White Island Cards (24px radius) via Streamlit keyed containers */
    div[class*="st-key-island_"] {
        background-color: #FFFFFF !important;
        border: 1px solid #DFE6E2 !important;
        border-radius: 24px !important;
        padding: 1.45rem 1.7rem !important;
        box-shadow: 0 1px 2px rgba(24, 32, 29, 0.03), 0 10px 28px rgba(24, 32, 29, 0.035) !important;
    }

    /* Pill-shaped 999px buttons */
    button[kind="primary"],
    button[kind="secondary"],
    [data-testid="stDownloadButton"] button {
        border-radius: 999px !important;
        font-weight: 600 !important;
        font-size: 0.86rem !important;
        padding: 0.52rem 1.15rem !important;
        transition: all 0.16s ease !important;
    }
    button[kind="primary"] {
        background-color: #182622 !important;
        border: 1px solid #182622 !important;
        color: #FFFFFF !important;
        box-shadow: 0 4px 12px rgba(24, 38, 34, 0.16) !important;
    }
    button[kind="primary"]:hover {
        background-color: #1F5E4B !important;
        border-color: #1F5E4B !important;
    }
    button[kind="secondary"],
    [data-testid="stDownloadButton"] button {
        background-color: #FFFFFF !important;
        border: 1px solid #DCE3DF !important;
        color: #18201D !important;
    }
    button[kind="secondary"]:hover,
    [data-testid="stDownloadButton"] button:hover {
        background-color: #EEF3F0 !important;
        border-color: #1F5E4B !important;
        color: #1F5E4B !important;
    }

    /* Hero Header Typography & Provenance Pills */
    .hero-top-row {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 0.75rem;
        margin-bottom: 0.65rem;
    }
    .brand-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        background: #EDF5F2;
        color: #1F5E4B;
        border: 1px solid #CBE0D8;
        border-radius: 999px;
        padding: 0.28rem 0.82rem;
        font-size: 0.76rem;
        font-weight: 700;
        letter-spacing: 0.05em;
        text-transform: uppercase;
    }
    .dot-live {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: #1F5E4B;
        display: inline-block;
    }
    .meta-chip-group {
        display: flex;
        flex-wrap: wrap;
        gap: 0.45rem;
    }
    .meta-chip {
        background: #F6F8F7;
        border: 1px solid #E1E7E4;
        border-radius: 999px;
        padding: 0.26rem 0.75rem;
        font-size: 0.78rem;
        color: #46524D;
    }
    .meta-chip code {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.75rem;
        color: #18201D;
        background: transparent;
    }
    .hero-title {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 2.1rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #18201D;
        line-height: 1.18;
        margin: 0.1rem 0 0.45rem 0;
    }
    .hero-sub {
        font-size: 0.96rem;
        color: #5C6863;
        line-height: 1.55;
        max-width: 880px;
        margin: 0;
    }

    /* Island Internal Header */
    .island-header {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: baseline;
        gap: 0.5rem;
        margin-bottom: 0.95rem;
        padding-bottom: 0.7rem;
        border-bottom: 1px solid #EDF1EF;
    }
    .island-title {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1.12rem;
        font-weight: 700;
        color: #18201D;
        margin: 0;
    }
    .island-caption {
        font-size: 0.82rem;
        color: #64706B;
    }

    /* KPI Island Cards */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #DFE6E2;
        border-radius: 24px;
        padding: 1.25rem 1.4rem;
        box-shadow: 0 1px 2px rgba(24, 32, 29, 0.03), 0 8px 22px rgba(24, 32, 29, 0.03);
        min-height: 152px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .kpi-tag {
        display: inline-block;
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #1F5E4B;
        background: #EDF5F2;
        border-radius: 999px;
        padding: 0.18rem 0.62rem;
        margin-bottom: 0.55rem;
    }
    .kpi-value {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1.85rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #18201D;
        line-height: 1.15;
    }
    .kpi-desc {
        font-size: 0.83rem;
        color: #64706B;
        margin-top: 0.35rem;
        line-height: 1.4;
    }

    /* Audit Layer Cards */
    .layer-card {
        background: #F8FAF9;
        border: 1px solid #E3E9E6;
        border-radius: 18px;
        padding: 1.15rem 1.25rem;
        height: 100%;
    }
    .layer-num {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.74rem;
        font-weight: 600;
        color: #1F5E4B;
        margin-bottom: 0.3rem;
    }
    .layer-title {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 0.98rem;
        font-weight: 700;
        color: #18201D;
        margin-bottom: 0.4rem;
    }
    .layer-body {
        font-size: 0.85rem;
        color: #4D5954;
        line-height: 1.55;
    }
    .layer-body code {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.78rem;
        background: #EBF1EE;
        color: #18201D;
        padding: 0.1rem 0.35rem;
        border-radius: 6px;
    }

    /* Frosted Glassmorphic Telemetry Strip */
    .glass-strip {
        background: rgba(244, 248, 246, 0.82);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid #DCE5E0;
        border-radius: 18px;
        padding: 0.65rem 0.9rem;
        margin: 0.25rem 0 0.9rem 0;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.5rem;
    }
    .telemetry-pill {
        background: #FFFFFF;
        border: 1px solid #DCE3DF;
        border-radius: 999px;
        padding: 0.26rem 0.78rem;
        font-size: 0.81rem;
        color: #3B4742;
    }
    .telemetry-pill strong {
        font-family: 'JetBrains Mono', monospace;
        color: #18201D;
    }
    .telemetry-pill.up strong { color: #C84B31; }
    .telemetry-pill.down strong { color: #2B6CB0; }
    .telemetry-pill.core strong { color: #1F5E4B; }

    /* Gene Pills in Pathway Inspector */
    .gene-pill-wrap {
        display: flex;
        flex-wrap: wrap;
        gap: 0.42rem;
        margin-top: 0.5rem;
    }
    .gene-pill {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.79rem;
        font-weight: 500;
        padding: 0.26rem 0.68rem;
        border-radius: 999px;
        background: #F4F6F5;
        border: 1px solid #DCE3DF;
        color: #18201D;
    }
    .gene-pill.core-hit {
        background: #EDF5F2;
        border-color: #1F5E4B;
        color: #134738;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Load Cached Datasets
# ---------------------------------------------------------------------------
try:
    datasets = load_all_datasets()
except FileNotFoundError as exc:
    st.error(f"Data asset check failed.\n\n{exc}")
    st.stop()

degs_full: pd.DataFrame = datasets["degs_full"]
degs_core: pd.DataFrame = datasets["degs_core"]
ora_immune: pd.DataFrame = datasets["ora_immune"]
phenodata: pd.DataFrame = datasets["phenodata"]

LANDMARK_GENES = ["HLA-DRB1", "IGKC", "IGHG1", "ALOX15B", "TTR"]
all_gene_options = sorted(degs_full["Geneid"].dropna().unique().tolist())
valid_landmarks = [g for g in LANDMARK_GENES if g in set(all_gene_options)]
core_gene_set = set(degs_core["Geneid"].tolist())

# ---------------------------------------------------------------------------
# Top Command Header Island + Pill Navigation Dock
# ---------------------------------------------------------------------------
with st.container(key="island_hero"):
    st.markdown(
        """
        <div class="hero-top-row">
            <div class="brand-badge"><span class="dot-live"></span> GSE214334 · Neuroimmunology Bio-SaaS</div>
            <div class="meta-chip-group">
                <span class="meta-chip">GLM: <code>~ PMI_z + Neuronal_z + Disease_state</code></span>
                <span class="meta-chip">Sensitivity: <code>n=15 (r=0.954)</code></span>
                <span class="meta-chip">Cohort: <code>n=18 (11 MS / 7 Ctrl)</code></span>
            </div>
        </div>
        <h1 class="hero-title">MS NAWM Biomarker Explorer</h1>
        <p class="hero-sub">
            Confounder-adjusted transcriptomic workspace for Normal-Appearing White Matter in Multiple Sclerosis—isolating
            67 sensitivity-validated biomarkers and 17 pure immune pathways free from grey-matter and ribosomal artifacts.
        </p>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div style='height: 0.7rem;'></div>", unsafe_allow_html=True)

    NAV_ITEMS = [
        ("overview", "01 · Audit Overview"),
        ("volcano", "02 · Interactive Volcano"),
        ("core", "03 · 67 Robust Biomarkers"),
        ("pathways", "04 · 17 Pure Immune Pathways"),
    ]
    if "active_view" not in st.session_state:
        st.session_state["active_view"] = "overview"

    nav_cols = st.columns(4)
    for col, (key, label) in zip(nav_cols, NAV_ITEMS):
        with col:
            is_active = st.session_state["active_view"] == key
            if st.button(
                label,
                key=f"nav_{key}",
                type="primary" if is_active else "secondary",
                **STRETCH_KW,
            ):
                st.session_state["active_view"] = key
                st.rerun()

active_view = st.session_state["active_view"]
st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

# ===========================================================================
# VIEW 01: AUDIT OVERVIEW
# ===========================================================================
if active_view == "overview":
    n_total = len(phenodata)
    n_ms = int((phenodata["Disease_state"] == "MS").sum())
    n_ctrl = int((phenodata["Disease_state"] == "Control").sum())
    n_flagged = int(phenodata["GreyMatter_Flag"].sum())
    n_core = len(degs_core)
    n_pathways = len(ora_immune)

    k1, k2, k3, k4 = st.columns(4)
    kpis = [
        ("Cohort Size", f"{n_total} Samples", f"{n_ms} MS (RRMS/SPMS/PPMS) · {n_ctrl} Control"),
        ("Sensitivity r", "0.954", f"n=18 primary vs. n={n_total - n_flagged} grey-matter clean"),
        ("Core Biomarkers", f"{n_core} Genes", "Validated across both covariate & n=15 models"),
        ("Immune Pathways", f"{n_pathways} Terms", "Pure neuroimmune signal post-ribosomal filter"),
    ]
    for col, (tag, val, desc) in zip([k1, k2, k3, k4], kpis):
        with col:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-tag">{tag}</div>
                    <div class="kpi-value">{val}</div>
                    <div class="kpi-desc">{desc}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height: 0.7rem;'></div>", unsafe_allow_html=True)

    with st.container(key="island_layers"):
        st.markdown(
            """
            <div class="island-header">
                <div class="island-title">3-Layer Artifact Mitigation Architecture</div>
                <div class="island-caption">How technical, anatomical, and enrichment confounders were neutralized</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        a1, a2, a3 = st.columns(3)
        layers = [
            (
                "LAYER 01 · CLINICAL & RAW QC",
                "Pipeline Integrity & PMI Adjustment",
                "Audited count matrices and sample metadata to eliminate parsing defects and low-count noise, explicitly adjusting for Post-Mortem Interval (<code>PMI_z</code>) to prevent autolysis bias.",
            ),
            (
                "LAYER 02 · ANATOMICAL PURITY",
                "Grey-Matter Bleed-In Suppression",
                f"Scored cortical neuron contamination via <code>Neuronal_Score</code>, included <code>Neuronal_z</code> in the GLM, and confirmed <code>r = 0.954</code> stability after removing {n_flagged} flagged samples (<code>n={n_total - n_flagged}</code>).",
            ),
            (
                "LAYER 03 · ENRICHMENT SPECIFICITY",
                "Ribosomal Dominance Filtering",
                f"Removed overwhelming non-specific translation/ribosomal terms (<code>RPL*</code>/<code>RPS*</code>) from raw ORA output, isolating {n_pathways} specific adaptive and innate immune pathways.",
            ),
        ]
        for col, (num, title, body) in zip([a1, a2, a3], layers):
            with col:
                st.markdown(
                    f"""
                    <div class="layer-card">
                        <div class="layer-num">{num}</div>
                        <div class="layer-title">{title}</div>
                        <div class="layer-body">{body}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    st.markdown("<div style='height: 0.7rem;'></div>", unsafe_allow_html=True)

    with st.container(key="island_qc"):
        st.markdown(
            """
            <div class="island-header">
                <div class="island-title">Cohort Covariate Audit: PMI vs. Neuronal Score</div>
                <div class="island-caption">Dark-outlined diamonds mark GreyMatter_Flag = True samples excluded in n=15 check</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(build_audit_qc_plot(phenodata), config=PLOT_CFG, **STRETCH_KW)

        with st.expander("Inspect audited clinical metadata table (n = 18)", expanded=False):
            meta_view = phenodata[
                [
                    "Sample_ID",
                    "Disease_state",
                    "Type",
                    "Age",
                    "Gender",
                    "PMI",
                    "Brain_region",
                    "Neuronal_Score",
                    "GreyMatter_Flag",
                ]
            ].copy()
            meta_view["Type"] = meta_view["Type"].fillna("Control")
            st.dataframe(meta_view, hide_index=True, **STRETCH_KW)

# ===========================================================================
# VIEW 02: INTERACTIVE VOLCANO PLOT
# ===========================================================================
elif active_view == "volcano":
    if "volcano_genes" not in st.session_state:
        st.session_state["volcano_genes"] = valid_landmarks

    with st.container(key="island_volcano"):
        st.markdown(
            """
            <div class="island-header">
                <div class="island-title">Differential Expression Volcano Explorer (n = 18 Primary GLM)</div>
                <div class="island-caption">Tune significance cutoffs live and pin target genes onto the expression landscape</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        c_padj, c_lfc, c_rob, c_reset = st.columns([1.4, 1.4, 1.3, 1.1])
        with c_padj:
            padj_thresh = st.slider(
                "Adjusted P-value (padj)",
                min_value=0.001,
                max_value=0.100,
                value=0.050,
                step=0.001,
                format="%.3f",
            )
        with c_lfc:
            lfc_thresh = st.slider(
                "|log2 Fold Change| cutoff",
                min_value=0.0,
                max_value=3.0,
                value=1.0,
                step=0.1,
                format="%.1f",
            )
        with c_rob:
            st.markdown("<div style='height: 1.65rem;'></div>", unsafe_allow_html=True)
            show_robust_overlay = st.toggle("Outline 67 Core rings", value=True)
        with c_reset:
            st.markdown("<div style='height: 1.55rem;'></div>", unsafe_allow_html=True)
            if st.button("Reset 5 Landmarks", **STRETCH_KW):
                st.session_state["volcano_genes"] = valid_landmarks
                st.rerun()

        selected_genes = st.multiselect(
            "Search & highlight gene symbols",
            options=all_gene_options,
            key="volcano_genes",
            placeholder="Type any gene symbol (e.g., HLA-DRB1, IGKC, IGHG1, ALOX15B, TTR)...",
        )

        valid_degs = degs_full.dropna(subset=["log2FoldChange", "padj"])
        sig_mask = (valid_degs["padj"] <= padj_thresh) & (
            valid_degs["log2FoldChange"].abs() >= lfc_thresh
        )
        n_sig = int(sig_mask.sum())
        n_up = int((sig_mask & (valid_degs["log2FoldChange"] > 0)).sum())
        n_down = int((sig_mask & (valid_degs["log2FoldChange"] < 0)).sum())
        n_sig_robust = int((sig_mask & valid_degs["Robust_in_n15"]).sum())

        st.markdown(
            f"""
            <div class="glass-strip">
                <span class="telemetry-pill">Tested: <strong>{len(valid_degs):,}</strong></span>
                <span class="telemetry-pill">Significant: <strong>{n_sig:,}</strong></span>
                <span class="telemetry-pill up">Up-regulated: <strong>{n_up:,}</strong></span>
                <span class="telemetry-pill down">Down-regulated: <strong>{n_down:,}</strong></span>
                <span class="telemetry-pill core">Robust Core in window: <strong>{n_sig_robust} / {len(degs_core)}</strong></span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        volcano_fig = build_volcano_plot(
            degs_full=degs_full,
            padj_thresh=padj_thresh,
            lfc_thresh=lfc_thresh,
            highlight_genes=selected_genes,
            show_robust_overlay=show_robust_overlay,
        )
        st.plotly_chart(volcano_fig, config=PLOT_CFG, **STRETCH_KW)

    if selected_genes:
        st.markdown("<div style='height: 0.7rem;'></div>", unsafe_allow_html=True)
        with st.container(key="island_pinned"):
            st.markdown(
                """
                <div class="island-header">
                    <div class="island-title">Pinned Gene Telemetry</div>
                    <div class="island-caption">Exact DESeq2 Wald test statistics for currently highlighted genes</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            hi_table = (
                degs_full[degs_full["Geneid"].isin(selected_genes)][
                    [
                        "Geneid",
                        "log2FoldChange",
                        "padj",
                        "pvalue",
                        "baseMean",
                        "stat",
                        "Robust_in_n15",
                    ]
                ]
                .sort_values(by="padj", ascending=True)
                .reset_index(drop=True)
            )
            st.dataframe(
                hi_table,
                hide_index=True,
                column_config={
                    "Geneid": st.column_config.TextColumn("Gene Symbol"),
                    "log2FoldChange": st.column_config.NumberColumn("log2FC", format="%.3f"),
                    "padj": st.column_config.NumberColumn("Adjusted P-value", format="%.2e"),
                    "pvalue": st.column_config.NumberColumn("Raw P-value", format="%.2e"),
                    "baseMean": st.column_config.NumberColumn("Base Mean", format="%.1f"),
                    "stat": st.column_config.NumberColumn("Wald Stat", format="%.2f"),
                    "Robust_in_n15": st.column_config.CheckboxColumn("Robust Core (n=15)"),
                },
                **STRETCH_KW,
            )

# ===========================================================================
# VIEW 03: 67 ROBUST BIOMARKERS EXPLORER
# ===========================================================================
elif active_view == "core":
    with st.container(key="island_core"):
        st.markdown(
            """
            <div class="island-header">
                <div class="island-title">67 Sensitivity-Validated Core Biomarkers</div>
                <div class="island-caption">Intersection of primary n=18 model and n=15 grey-matter-clean sensitivity analysis</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        f1, f2, f3 = st.columns([2.2, 1.3, 1.5])
        with f1:
            gene_query = st.text_input(
                "Filter by gene symbol",
                placeholder="Search e.g. HLA, IGH, IGKC, ALOX15B, TTR...",
            ).strip()
        with f2:
            dir_filter = st.selectbox(
                "Regulation direction",
                options=["All", "Up-regulated", "Down-regulated"],
            )
        with f3:
            sort_by = st.selectbox(
                "Rank order",
                options=[
                    "Adjusted P-value (asc)",
                    "|log2FoldChange| (desc)",
                    "Base Mean (desc)",
                ],
            )

        filtered_core = degs_core.copy()
        if gene_query:
            filtered_core = filtered_core[
                filtered_core["Geneid"].str.contains(gene_query, case=False, na=False)
            ]
        if dir_filter != "All":
            filtered_core = filtered_core[filtered_core["Direction"] == dir_filter]

        if sort_by == "Adjusted P-value (asc)":
            filtered_core = filtered_core.sort_values(by="padj", ascending=True)
        elif sort_by == "|log2FoldChange| (desc)":
            filtered_core = filtered_core.sort_values(by="abs_log2FC", ascending=False)
        else:
            filtered_core = filtered_core.sort_values(by="baseMean", ascending=False)

        n_filt = len(filtered_core)
        n_filt_up = int((filtered_core["Direction"] == "Up-regulated").sum())
        n_filt_down = int((filtered_core["Direction"] == "Down-regulated").sum())

        s_left, s_right = st.columns([3.2, 1.2], vertical_alignment="center")
        with s_left:
            st.markdown(
                f"""
                <div class="glass-strip" style="margin-bottom: 0.4rem;">
                    <span class="telemetry-pill core">Matched: <strong>{n_filt} / {len(degs_core)}</strong></span>
                    <span class="telemetry-pill up">Up-regulated: <strong>{n_filt_up}</strong></span>
                    <span class="telemetry-pill down">Down-regulated: <strong>{n_filt_down}</strong></span>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with s_right:
            csv_bytes = filtered_core[
                [
                    "Geneid",
                    "Direction",
                    "log2FoldChange",
                    "lfcSE",
                    "stat",
                    "pvalue",
                    "padj",
                    "baseMean",
                    "Robust_in_n15",
                ]
            ].to_csv(index=False).encode("utf-8")
            st.download_button(
                label="Export Filtered CSV",
                data=csv_bytes,
                file_name="GSE214334_robust_core_filtered.csv",
                mime="text/csv",
                **STRETCH_KW,
            )

        st.markdown("<div style='height: 0.45rem;'></div>", unsafe_allow_html=True)

        st.dataframe(
            filtered_core[
                [
                    "Geneid",
                    "Direction",
                    "log2FoldChange",
                    "padj",
                    "pvalue",
                    "baseMean",
                    "stat",
                ]
            ],
            hide_index=True,
            height=500,
            column_config={
                "Geneid": st.column_config.TextColumn("Biomarker"),
                "Direction": st.column_config.TextColumn("Direction"),
                "log2FoldChange": st.column_config.NumberColumn("log2FC", format="%.3f"),
                "padj": st.column_config.NumberColumn("Adjusted P-value", format="%.2e"),
                "pvalue": st.column_config.NumberColumn("Raw P-value", format="%.2e"),
                "baseMean": st.column_config.NumberColumn("Base Mean", format="%.1f"),
                "stat": st.column_config.NumberColumn("Wald Stat", format="%.2f"),
            },
            **STRETCH_KW,
        )

# ===========================================================================
# VIEW 04: 17 PURE IMMUNE PATHWAYS EXPLORER
# ===========================================================================
elif active_view == "pathways":
    with st.container(key="island_pathways"):
        st.markdown(
            """
            <div class="island-header">
                <div class="island-title">17 Pure Neuroimmune Pathways (Post-Ribosomal Audit)</div>
                <div class="island-caption">Hover any point or bar for enrichment statistics and full contributing gene lists</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        p1, p2, p3 = st.columns([1.3, 1.6, 2.1])
        with p1:
            chart_type = st.radio(
                "Chart geometry",
                options=["Dotplot", "Barplot"],
                horizontal=True,
            )
        with p2:
            metric_label = st.selectbox(
                "Ranking metric",
                options=["Significance (-log10 padj)", "Combined Score"],
            )
            sort_metric = (
                "neg_log10_padj"
                if metric_label.startswith("Significance")
                else "Combined Score"
            )
        with p3:
            all_dbs = sorted(ora_immune["Database"].dropna().unique().tolist())
            selected_dbs = st.multiselect(
                "Annotation databases",
                options=all_dbs,
                default=all_dbs,
            )

        ora_filtered = ora_immune[ora_immune["Database"].isin(selected_dbs)].copy()

        if ora_filtered.empty:
            st.info("Select at least one annotation database to render pathways.")
        else:
            pathway_fig = build_pathway_chart(
                ora_df=ora_filtered,
                chart_type=chart_type,
                sort_metric=sort_metric,
            )
            st.plotly_chart(pathway_fig, config=PLOT_CFG, **STRETCH_KW)

    if not ora_filtered.empty:
        st.markdown("<div style='height: 0.7rem;'></div>", unsafe_allow_html=True)
        with st.container(key="island_gene_inspector"):
            st.markdown(
                """
                <div class="island-header">
                    <div class="island-title">Pathway Gene Set Inspector</div>
                    <div class="island-caption">Green-outlined pills denote genes validated in the 67 Robust Core</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            sorted_terms = ora_filtered.sort_values(
                by="Adjusted P-value", ascending=True
            )["Term"].tolist()
            chosen_term = st.selectbox(
                "Select a pathway to inspect its contributing genes",
                options=sorted_terms,
            )
            row = ora_filtered[ora_filtered["Term"] == chosen_term].iloc[0]
            genes_list = [
                g.strip() for g in str(row["Genes"]).split(";") if g.strip()
            ]
            core_overlap = sum(1 for g in genes_list if g in core_gene_set)

            st.markdown(
                f"""
                <div class="glass-strip">
                    <span class="telemetry-pill">Database: <strong>{row['Database']}</strong></span>
                    <span class="telemetry-pill">Overlap: <strong>{row['Overlap']}</strong></span>
                    <span class="telemetry-pill">padj: <strong>{row['Adjusted P-value']:.2e}</strong></span>
                    <span class="telemetry-pill">Odds Ratio: <strong>{row['Odds Ratio']:.2f}</strong></span>
                    <span class="telemetry-pill core">In Core 67: <strong>{core_overlap} / {len(genes_list)}</strong></span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            pills_html = "".join(
                f'<span class="gene-pill {"core-hit" if g in core_gene_set else ""}">{g}</span>'
                for g in genes_list
            )
            st.markdown(
                f'<div class="gene-pill-wrap">{pills_html}</div>',
                unsafe_allow_html=True,
            )

            st.markdown("<div style='height: 0.9rem;'></div>", unsafe_allow_html=True)
            tbl = ora_filtered.sort_values(by="Adjusted P-value", ascending=True)[
                [
                    "Database",
                    "Term",
                    "Overlap",
                    "Adjusted P-value",
                    "Odds Ratio",
                    "Combined Score",
                    "Genes",
                ]
            ]
            st.download_button(
                label="Export Pure Immune Pathways CSV",
                data=tbl.to_csv(index=False).encode("utf-8"),
                file_name="GSE214334_ORA_pure_immune_filtered.csv",
                mime="text/csv",
            )