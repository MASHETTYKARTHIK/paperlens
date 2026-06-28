"""Reusable Streamlit theme styles for PaperLens."""

from __future__ import annotations

import streamlit as st


THEME_COLORS = {
    "Dark": {
        "bg": "#0b1020",
        "panel": "rgba(15, 23, 42, 0.76)",
        "panel_strong": "rgba(17, 24, 39, 0.94)",
        "text": "#f8fafc",
        "muted": "#94a3b8",
        "border": "rgba(148, 163, 184, 0.22)",
        "accent": "#38bdf8",
        "accent_2": "#a78bfa",
        "success": "#34d399",
        "warning": "#fbbf24",
        "danger": "#fb7185",
        "shadow": "0 22px 60px rgba(0, 0, 0, 0.30)",
    },
    "Light": {
        "bg": "#f6f8fc",
        "panel": "rgba(255, 255, 255, 0.78)",
        "panel_strong": "rgba(255, 255, 255, 0.96)",
        "text": "#0f172a",
        "muted": "#64748b",
        "border": "rgba(15, 23, 42, 0.12)",
        "accent": "#0284c7",
        "accent_2": "#7c3aed",
        "success": "#059669",
        "warning": "#d97706",
        "danger": "#e11d48",
        "shadow": "0 22px 60px rgba(15, 23, 42, 0.12)",
    },
}


def inject_global_styles(theme_name: str) -> None:
    """Inject the PaperLens visual system into Streamlit."""

    colors = THEME_COLORS.get(theme_name, THEME_COLORS["Dark"])
    st.markdown(
        f"""
        <style>
        :root {{
            --pl-bg: {colors["bg"]};
            --pl-panel: {colors["panel"]};
            --pl-panel-strong: {colors["panel_strong"]};
            --pl-text: {colors["text"]};
            --pl-muted: {colors["muted"]};
            --pl-border: {colors["border"]};
            --pl-accent: {colors["accent"]};
            --pl-accent-2: {colors["accent_2"]};
            --pl-success: {colors["success"]};
            --pl-warning: {colors["warning"]};
            --pl-danger: {colors["danger"]};
            --pl-shadow: {colors["shadow"]};
        }}

        .stApp {{
            color: var(--pl-text);
            background:
                radial-gradient(circle at 12% 18%, rgba(56, 189, 248, 0.18), transparent 28%),
                radial-gradient(circle at 86% 8%, rgba(167, 139, 250, 0.18), transparent 30%),
                linear-gradient(135deg, var(--pl-bg), var(--pl-bg));
        }}

        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, var(--pl-panel-strong), var(--pl-panel));
            border-right: 1px solid var(--pl-border);
        }}

        [data-testid="stSidebar"] * {{
            color: var(--pl-text);
        }}

        .block-container {{
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1220px;
        }}

        h1, h2, h3 {{
            letter-spacing: 0;
        }}

        .pl-hero,
        .pl-card,
        .pl-paper-card,
        .pl-empty,
        .pl-upload-shell {{
            background: var(--pl-panel);
            border: 1px solid var(--pl-border);
            box-shadow: var(--pl-shadow);
            backdrop-filter: blur(18px);
            border-radius: 8px;
        }}

        .pl-hero {{
            padding: 28px;
            margin-bottom: 22px;
            position: relative;
            overflow: hidden;
        }}

        .pl-hero:before {{
            content: "";
            position: absolute;
            inset: 0;
            background: linear-gradient(120deg, rgba(56, 189, 248, 0.16), rgba(167, 139, 250, 0.12), transparent);
            pointer-events: none;
        }}

        .pl-hero > * {{
            position: relative;
        }}

        .pl-kicker {{
            color: var(--pl-accent);
            font-size: 0.78rem;
            font-weight: 800;
            text-transform: uppercase;
            margin-bottom: 8px;
        }}

        .pl-hero h1 {{
            margin: 0;
            font-size: clamp(2rem, 4vw, 3.8rem);
            line-height: 1.02;
        }}

        .pl-hero p,
        .pl-muted {{
            color: var(--pl-muted);
        }}

        .pl-card {{
            padding: 18px;
            min-height: 118px;
            transition: transform 160ms ease, border-color 160ms ease;
        }}

        .pl-card:hover,
        .pl-paper-card:hover,
        .pl-upload-shell:hover {{
            transform: translateY(-2px);
            border-color: color-mix(in srgb, var(--pl-accent) 55%, var(--pl-border));
        }}

        .pl-card-label {{
            color: var(--pl-muted);
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
        }}

        .pl-card-value {{
            font-size: 1.75rem;
            font-weight: 800;
            margin-top: 8px;
        }}

        .pl-paper-card {{
            padding: 20px;
            margin: 16px 0;
        }}

        .pl-title {{
            font-size: 1.18rem;
            font-weight: 800;
            margin-bottom: 6px;
        }}

        .pl-badge {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
            border: 1px solid var(--pl-border);
            border-radius: 999px;
            color: var(--pl-text);
            background: rgba(148, 163, 184, 0.10);
            padding: 4px 10px;
            margin: 3px 5px 3px 0;
            font-size: 0.78rem;
            font-weight: 700;
        }}

        .pl-status-completed {{ color: var(--pl-success); }}
        .pl-status-processing {{ color: var(--pl-warning); }}
        .pl-status-failed {{ color: var(--pl-danger); }}

        .pl-empty {{
            padding: 34px;
            text-align: center;
            color: var(--pl-muted);
            margin: 18px 0;
        }}

        .pl-upload-shell {{
            padding: 20px;
            margin-bottom: 22px;
            border-style: dashed;
            animation: pl-breathe 2.4s ease-in-out infinite;
        }}

        @keyframes pl-breathe {{
            0%, 100% {{ box-shadow: var(--pl-shadow); }}
            50% {{ box-shadow: 0 24px 70px rgba(56, 189, 248, 0.20); }}
        }}

        div.stButton > button,
        div.stDownloadButton > button {{
            border-radius: 8px;
            border: 1px solid var(--pl-border);
            background: linear-gradient(135deg, var(--pl-accent), var(--pl-accent-2));
            color: white;
            font-weight: 800;
            min-height: 40px;
            transition: transform 140ms ease, filter 140ms ease;
        }}

        div.stButton > button:hover,
        div.stDownloadButton > button:hover {{
            transform: translateY(-1px);
            filter: brightness(1.05);
            border-color: var(--pl-accent);
            color: white;
        }}

        div[data-testid="stFileUploader"] section {{
            background: rgba(148, 163, 184, 0.08);
            border: 1px dashed var(--pl-accent);
            border-radius: 8px;
        }}

        div[data-testid="stMetric"] {{
            background: var(--pl-panel);
            border: 1px solid var(--pl-border);
            border-radius: 8px;
            padding: 14px;
        }}

        div[data-testid="stExpander"] {{
            border: 1px solid var(--pl-border);
            border-radius: 8px;
            background: var(--pl-panel);
        }}

        .pl-footer {{
            color: var(--pl-muted);
            font-size: 0.82rem;
            padding-top: 20px;
            border-top: 1px solid var(--pl-border);
            margin-top: 30px;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
