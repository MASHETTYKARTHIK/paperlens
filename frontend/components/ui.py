"""Small reusable UI helpers for Streamlit pages."""

from __future__ import annotations

import html
from typing import Iterable

import streamlit as st


def _safe(value: object) -> str:
    return html.escape(str(value or ""))


def render_hero(title: str, subtitle: str, kicker: str = "PaperLens Offline") -> None:
    """Render the page hero section."""

    st.markdown(
        f"""
        <section class="pl-hero">
            <div class="pl-kicker">{_safe(kicker)}</div>
            <h1>{_safe(title)}</h1>
            <p>{_safe(subtitle)}</p>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_metric_card(label: str, value: object, caption: str = "") -> None:
    """Render a glass metric card."""

    st.markdown(
        f"""
        <div class="pl-card">
            <div class="pl-card-label">{_safe(label)}</div>
            <div class="pl-card-value">{_safe(value)}</div>
            <div class="pl-muted">{_safe(caption)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state(title: str, body: str) -> None:
    """Render a polished empty state."""

    st.markdown(
        f"""
        <div class="pl-empty">
            <h3>{_safe(title)}</h3>
            <p>{_safe(body)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def badge(label: str) -> str:
    """Return a badge HTML snippet."""

    return f'<span class="pl-badge">{_safe(label)}</span>'


def render_badges(labels: Iterable[str]) -> None:
    """Render a row of compact badges."""

    badge_html = "".join(badge(label) for label in labels if label)
    if badge_html:
        st.markdown(badge_html, unsafe_allow_html=True)


def status_badge(status: str) -> str:
    """Return a status badge with semantic color."""

    normalized = (status or "UNKNOWN").upper()
    css = {
        "COMPLETED": "pl-status-completed",
        "PROCESSING": "pl-status-processing",
        "FAILED": "pl-status-failed",
        "ERROR": "pl-status-failed",
    }.get(normalized, "")
    return f'<span class="pl-badge {css}">{_safe(normalized)}</span>'
