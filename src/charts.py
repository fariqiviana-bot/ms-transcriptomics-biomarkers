from __future__ import annotations

from typing import List

import numpy as np
import pandas as pd
import plotly.graph_objects as go

PALETTE = {
    "bg": "#FFFFFF",
    "paper": "#FFFFFF",
    "grid": "#EDF1EF",
    "text": "#18201D",
    "muted": "#64706B",
    "up": "#C84B31",
    "down": "#2B6CB0",
    "ns": "#CBD4D0",
    "robust_ring": "#18201D",
    "highlight": "#E09F1F",
    "sage": "#1F5E4B",
    "ms": "#C84B31",
    "control": "#1F5E4B",
}

FONT_SANS = "Plus Jakarta Sans, Inter, -apple-system, BlinkMacSystemFont, sans-serif"
FONT_MONO = "JetBrains Mono, Consolas, monospace"


def _base_layout(height: int = 560) -> dict:
    return dict(
        height=height,
        paper_bgcolor=PALETTE["paper"],
        plot_bgcolor=PALETTE["bg"],
        font=dict(family=FONT_SANS, color=PALETTE["text"], size=12),
        margin=dict(l=60, r=24, t=54, b=52),
        hoverlabel=dict(
            bgcolor="#18201D",
            bordercolor="#18201D",
            font=dict(family=FONT_SANS, size=12, color="#FFFFFF"),
        ),
    )


def build_volcano_plot(
    degs_full: pd.DataFrame,
    padj_thresh: float = 0.05,
    lfc_thresh: float = 1.0,
    highlight_genes: List[str] | None = None,
    show_robust_overlay: bool = True,
) -> go.Figure:
    """Interactive Volcano Plot with WebGL background and crisp SVG callout layers."""
    highlight_genes = highlight_genes or []
    df = degs_full.dropna(subset=["log2FoldChange", "padj"]).copy()

    is_sig = (df["padj"] <= padj_thresh) & (df["log2FoldChange"].abs() >= lfc_thresh)
    df["Status"] = np.select(
        [
            is_sig & (df["log2FoldChange"] > 0),
            is_sig & (df["log2FoldChange"] < 0),
        ],
        ["Up-regulated", "Down-regulated"],
        default="Not significant",
    )
    df["Robust_Label"] = np.where(df["Robust_in_n15"], "Yes (Core 67)", "No")

    hover_tpl = (
        "<b>%{customdata[0]}</b><br>"
        "log2FC: <b>%{x:.3f}</b><br>"
        "padj: <b>%{customdata[1]:.2e}</b><br>"
        "baseMean: %{customdata[2]:.1f}<br>"
        "Robust (n=15): %{customdata[3]}"
        "<extra></extra>"
    )

    fig = go.Figure()

    # 1. Background non-significant points (WebGL)
    ns_df = df[df["Status"] == "Not significant"]
    if not ns_df.empty:
        fig.add_trace(
            go.Scattergl(
                x=ns_df["log2FoldChange"].to_numpy(),
                y=ns_df["neg_log10_padj"].to_numpy(),
                mode="markers",
                name=f"Not significant ({len(ns_df):,})",
                marker=dict(color=PALETTE["ns"], size=5, opacity=0.5),
                customdata=np.column_stack(
                    [
                        ns_df["Geneid"].astype(str),
                        ns_df["padj"].to_numpy(),
                        ns_df["baseMean"].to_numpy(),
                        ns_df["Robust_Label"].astype(str),
                    ]
                ),
                hovertemplate=hover_tpl,
            )
        )

    # 2. Significant Down & Up points
    for status, color in [
        ("Down-regulated", PALETTE["down"]),
        ("Up-regulated", PALETTE["up"]),
    ]:
        sub = df[df["Status"] == status]
        if sub.empty:
            continue
        fig.add_trace(
            go.Scatter(
                x=sub["log2FoldChange"].to_numpy(),
                y=sub["neg_log10_padj"].to_numpy(),
                mode="markers",
                name=f"{status} ({len(sub):,})",
                marker=dict(
                    color=color,
                    size=7.5,
                    opacity=0.86,
                    line=dict(width=0.6, color="#FFFFFF"),
                ),
                customdata=np.column_stack(
                    [
                        sub["Geneid"].astype(str),
                        sub["padj"].to_numpy(),
                        sub["baseMean"].to_numpy(),
                        sub["Robust_Label"].astype(str),
                    ]
                ),
                hovertemplate=hover_tpl,
            )
        )

    # 3. Robust Core 67 ring overlay
    if show_robust_overlay:
        rob = df[df["Robust_in_n15"]]
        if not rob.empty:
            fig.add_trace(
                go.Scatter(
                    x=rob["log2FoldChange"].to_numpy(),
                    y=rob["neg_log10_padj"].to_numpy(),
                    mode="markers",
                    name=f"Robust Core n=15 ({len(rob)})",
                    marker=dict(
                        symbol="circle-open",
                        size=11,
                        color=PALETTE["robust_ring"],
                        line=dict(width=1.5, color=PALETTE["robust_ring"]),
                    ),
                    customdata=np.column_stack(
                        [
                            rob["Geneid"].astype(str),
                            rob["padj"].to_numpy(),
                            rob["baseMean"].to_numpy(),
                            rob["Robust_Label"].astype(str),
                        ]
                    ),
                    hovertemplate=hover_tpl,
                )
            )

    # 4. Selected / searched genes
    if highlight_genes:
        hi = df[df["Geneid"].isin(highlight_genes)]
        if not hi.empty:
            fig.add_trace(
                go.Scatter(
                    x=hi["log2FoldChange"].to_numpy(),
                    y=hi["neg_log10_padj"].to_numpy(),
                    mode="markers+text",
                    name=f"Selected ({len(hi)})",
                    text=hi["Geneid"].astype(str),
                    textposition="top center",
                    textfont=dict(size=11, color=PALETTE["text"], family=FONT_MONO),
                    marker=dict(
                        symbol="diamond",
                        size=13,
                        color=PALETTE["highlight"],
                        line=dict(width=1.8, color="#18201D"),
                    ),
                    customdata=np.column_stack(
                        [
                            hi["Geneid"].astype(str),
                            hi["padj"].to_numpy(),
                            hi["baseMean"].to_numpy(),
                            hi["Robust_Label"].astype(str),
                        ]
                    ),
                    hovertemplate=hover_tpl,
                )
            )

    y_thresh = -np.log10(max(padj_thresh, 1e-300))
    line_style = dict(color="#94A19C", width=1.1, dash="dot")
    fig.add_hline(y=y_thresh, line=line_style)
    if lfc_thresh > 0:
        fig.add_vline(x=lfc_thresh, line=line_style)
        fig.add_vline(x=-lfc_thresh, line=line_style)

    layout = _base_layout(height=550)
    layout.update(
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            bgcolor="rgba(255,255,255,0)",
            font=dict(size=11.5),
        ),
        xaxis=dict(
            title=dict(text="log2 Fold Change (MS vs. Control)", font=dict(size=12)),
            gridcolor=PALETTE["grid"],
            zeroline=True,
            zerolinecolor="#D5DDD9",
            zerolinewidth=1.2,
        ),
        yaxis=dict(
            title=dict(text="-log10 (Adjusted P-value)", font=dict(size=12)),
            gridcolor=PALETTE["grid"],
            zeroline=False,
        ),
    )
    fig.update_layout(**layout)
    return fig


def build_pathway_chart(
    ora_df: pd.DataFrame,
    chart_type: str = "Dotplot",
    sort_metric: str = "neg_log10_padj",
) -> go.Figure:
    """Interactive Pure Immune Pathway Dotplot or Horizontal Barplot with gene hover."""
    df = ora_df.sort_values(by=sort_metric, ascending=True).copy()

    hover_tpl = (
        "<b>%{customdata[0]}</b><br>"
        "Database: %{customdata[1]}<br>"
        "Adjusted P-value: <b>%{customdata[2]:.2e}</b><br>"
        "Overlap: <b>%{customdata[3]}</b> (Gene Ratio: %{customdata[4]:.3f})<br>"
        "Odds Ratio: %{customdata[5]:.2f} | Combined Score: %{customdata[6]:.1f}<br>"
        "<br><b>Contributing Genes:</b><br>%{customdata[7]}"
        "<extra></extra>"
    )

    customdata = np.column_stack(
        [
            df["Term"].astype(str),
            df["Database"].astype(str),
            df["Adjusted P-value"].to_numpy(),
            df["Overlap"].astype(str),
            df["Gene_Ratio"].to_numpy(),
            df["Odds Ratio"].to_numpy(),
            df["Combined Score"].to_numpy(),
            df["Genes_Hover"].astype(str),
        ]
    )

    fig = go.Figure()

    if chart_type == "Dotplot":
        max_count = max(int(df["Count"].max()), 1)
        sizes = 13 + (df["Count"] / max_count) * 20

        fig.add_trace(
            go.Scatter(
                x=df["Gene_Ratio"].to_numpy(),
                y=df["Short_Term"].astype(str),
                mode="markers",
                marker=dict(
                    size=sizes,
                    color=df["neg_log10_padj"].to_numpy(),
                    colorscale=[
                        [0.0, "#B7D9CE"],
                        [0.5, "#2F856D"],
                        [1.0, "#103D31"],
                    ],
                    showscale=True,
                    colorbar=dict(
                        title=dict(text="-log10(padj)", side="top", font=dict(size=11)),
                        thickness=12,
                        len=0.72,
                        y=0.48,
                    ),
                    line=dict(width=1.2, color="#18201D"),
                ),
                customdata=customdata,
                hovertemplate=hover_tpl,
            )
        )
        x_title = "Gene Ratio (Overlap / Pathway Size)"
    else:
        db_colors = {
            "Reactome": "#1F5E4B",
            "GO Biological Process": "#2B6CB0",
            "KEGG": "#B76E3C",
        }
        for db_name, grp in df.groupby("Database", sort=False):
            idx = grp.index
            fig.add_trace(
                go.Bar(
                    x=grp[sort_metric].to_numpy(),
                    y=grp["Short_Term"].astype(str),
                    orientation="h",
                    name=str(db_name),
                    marker=dict(
                        color=db_colors.get(str(db_name), "#1F5E4B"),
                        line=dict(width=0),
                    ),
                    customdata=customdata[df.index.get_indexer(idx)],
                    hovertemplate=hover_tpl,
                )
            )
        x_title = (
            "-log10 (Adjusted P-value)"
            if sort_metric == "neg_log10_padj"
            else "Combined Enrichment Score"
        )

    height = max(470, len(df) * 34 + 110)
    layout = _base_layout(height=height)
    layout.update(
        margin=dict(l=275, r=36, t=54, b=52),
        barmode="stack",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
        ),
        xaxis=dict(
            title=dict(text=x_title, font=dict(size=12)),
            gridcolor=PALETTE["grid"],
            zeroline=False,
        ),
        yaxis=dict(
            title="",
            gridcolor="#F5F7F6",
            tickfont=dict(size=11.5),
            categoryorder="array",
            categoryarray=df["Short_Term"].astype(str).tolist(),
        ),
    )
    fig.update_layout(**layout)
    return fig


def build_audit_qc_plot(phenodata: pd.DataFrame) -> go.Figure:
    """PMI vs Neuronal_Score cohort audit plot showing grey-matter flagged samples."""
    df = phenodata.copy()
    df["Subtype"] = df["Type"].fillna("Control").astype(str)

    fig = go.Figure()

    for state, color in [("Control", PALETTE["control"]), ("MS", PALETTE["ms"])]:
        sub = df[df["Disease_state"] == state]
        if sub.empty:
            continue

        clean = sub[~sub["GreyMatter_Flag"]]
        if not clean.empty:
            fig.add_trace(
                go.Scatter(
                    x=clean["PMI"].to_numpy(),
                    y=clean["Neuronal_Score"].to_numpy(),
                    mode="markers",
                    name=f"{state} (Clean NAWM)",
                    marker=dict(
                        color=color,
                        size=11,
                        opacity=0.9,
                        line=dict(width=1.2, color="#FFFFFF"),
                    ),
                    customdata=np.column_stack(
                        [
                            clean["Sample_ID"].astype(str),
                            clean["Subtype"].astype(str),
                            clean["Age"].astype(str),
                            clean["Gender"].astype(str),
                        ]
                    ),
                    hovertemplate=(
                        "<b>%{customdata[0]}</b> (%{customdata[1]})<br>"
                        "PMI: %{x:.1f} h | Neuronal Score: %{y:.2f}<br>"
                        "Age: %{customdata[2]} | Sex: %{customdata[3]}"
                        "<extra></extra>"
                    ),
                )
            )

        flagged = sub[sub["GreyMatter_Flag"]]
        if not flagged.empty:
            fig.add_trace(
                go.Scatter(
                    x=flagged["PMI"].to_numpy(),
                    y=flagged["Neuronal_Score"].to_numpy(),
                    mode="markers+text",
                    text=flagged["Sample_ID"].astype(str),
                    textposition="top center",
                    textfont=dict(size=10, color=PALETTE["text"], family=FONT_MONO),
                    name=f"{state} (Grey-Matter Flagged, n=15 excl.)",
                    marker=dict(
                        symbol="diamond",
                        color=color,
                        size=13,
                        line=dict(width=2, color="#18201D"),
                    ),
                    customdata=np.column_stack(
                        [
                            flagged["Sample_ID"].astype(str),
                            flagged["Subtype"].astype(str),
                            flagged["Age"].astype(str),
                            flagged["Gender"].astype(str),
                        ]
                    ),
                    hovertemplate=(
                        "<b>%{customdata[0]}</b> (%{customdata[1]})<br>"
                        "<b>Grey-Matter Flagged</b><br>"
                        "PMI: %{x:.1f} h | Neuronal Score: %{y:.2f}<br>"
                        "Age: %{customdata[2]} | Sex: %{customdata[3]}"
                        "<extra></extra>"
                    ),
                )
            )

    layout = _base_layout(height=360)
    layout.update(
        margin=dict(l=58, r=24, t=50, b=48),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(size=11),
        ),
        xaxis=dict(
            title=dict(text="Post-Mortem Interval — PMI (hours)", font=dict(size=12)),
            gridcolor=PALETTE["grid"],
        ),
        yaxis=dict(
            title=dict(text="Neuronal Score (Grey-Matter Proxy)", font=dict(size=12)),
            gridcolor=PALETTE["grid"],
        ),
    )
    fig.update_layout(**layout)
    return fig