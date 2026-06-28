import json
import os
import html
from typing import Any, Dict, List

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from database.sqlite import DatabaseManager
from frontend.components.ui import (
    render_badges,
    render_empty_state,
    render_hero,
    render_metric_card,
)


PAGE_SIZE_OPTIONS = [5, 10, 20]


def _paper_title(paper: Dict[str, Any]) -> str:
    return paper.get("title") or paper.get("filename") or "Untitled paper"


def _safe(value: object) -> str:
    return html.escape(str(value or ""))


def _make_markdown(papers: List[Dict[str, Any]]) -> str:
    lines = ["# PaperLens Export", ""]
    for paper in papers:
        lines.extend(
            [
                f"## {_paper_title(paper)}",
                f"- Filename: {paper.get('filename', 'N/A')}",
                f"- Authors: {', '.join(paper.get('authors', [])) or 'Unknown'}",
                f"- Year: {paper.get('year') or 'Unknown'}",
                f"- Domain: {paper.get('research_domain') or 'Unknown'}",
                f"- Dataset: {paper.get('dataset') or 'N/A'}",
                f"- Algorithm: {paper.get('algorithm') or 'N/A'}",
                "",
                "### Summary",
                paper.get("summary") or "N/A",
                "",
            ]
        )
    return "\n".join(lines)


def _export_dataframe(papers: List[Dict[str, Any]]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "title": _paper_title(paper),
                "filename": paper.get("filename", ""),
                "authors": ", ".join(paper.get("authors", [])),
                "year": paper.get("year", ""),
                "domain": paper.get("research_domain", ""),
                "dataset": paper.get("dataset", ""),
                "algorithm": paper.get("algorithm", ""),
                "summary": paper.get("summary", ""),
                "favorite": bool(paper.get("isFavorite")),
                "pinned": bool(paper.get("isPinned")),
            }
            for paper in papers
        ]
    )


def _copy_button(label: str, content: str, key: str) -> None:
    payload = json.dumps(content)
    components.html(
        f"""
        <button id="{key}" style="
            width:100%; min-height:38px; border-radius:8px; border:1px solid rgba(148,163,184,.35);
            color:white; font-weight:800; cursor:pointer;
            background:linear-gradient(135deg,#0284c7,#7c3aed);">{label}</button>
        <script>
        const btn = document.getElementById("{key}");
        btn.onclick = async () => {{
            await navigator.clipboard.writeText({payload});
            btn.innerText = "Copied";
            setTimeout(() => btn.innerText = "{label}", 1300);
        }};
        </script>
        """,
        height=46,
    )


def _render_dashboard(db: DatabaseManager) -> None:
    stats = db.get_dashboard_stats()
    metric_rows = [
        ("Total Papers", stats.get("Total", 0), "All uploaded papers"),
        ("Completed", stats.get("COMPLETED", 0), f"Success rate {stats.get('Success Rate', '0%')}"),
        ("Processing", stats.get("PROCESSING", 0), "Background jobs"),
        ("Failed", stats.get("FAILED", 0), "Needs attention"),
        ("Authors", stats.get("Authors", 0), "Unique extracted names"),
        ("Domains", stats.get("Domains", 0), "Research areas"),
        ("Algorithms", stats.get("Algorithms", 0), "Detected methods"),
        ("Datasets", stats.get("Datasets", 0), "Detected datasets"),
        ("Favorites", stats.get("Favorites", 0), "Saved for review"),
        ("Storage", stats.get("Storage", "0 KB"), "Local SQLite size"),
    ]

    for start in range(0, len(metric_rows), 5):
        cols = st.columns(5)
        for col, (label, value, caption) in zip(cols, metric_rows[start : start + 5]):
            with col:
                render_metric_card(label, value, caption)


def _render_exports(results: List[Dict[str, Any]]) -> None:
    if not results:
        return

    export_json = json.dumps(results, indent=2)
    export_csv = _export_dataframe(results).to_csv(index=False)
    export_md = _make_markdown(results)

    st.subheader("Export")
    col_json, col_csv, col_md = st.columns(3)
    with col_json:
        st.download_button(
            "Export JSON",
            data=export_json,
            file_name="paperlens-library.json",
            mime="application/json",
            use_container_width=True,
        )
    with col_csv:
        st.download_button(
            "Export CSV",
            data=export_csv,
            file_name="paperlens-library.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with col_md:
        st.download_button(
            "Export Markdown",
            data=export_md,
            file_name="paperlens-summary.md",
            mime="text/markdown",
            use_container_width=True,
        )


def _render_paper_card(db: DatabaseManager, paper: Dict[str, Any]) -> None:
    title = _paper_title(paper)
    authors = ", ".join(paper.get("authors", [])) if paper.get("authors") else "Unknown authors"
    summary = paper.get("summary") or "No summary was extracted."
    summary_short = summary[:260] + "..." if len(summary) > 260 else summary

    flags = []
    if paper.get("isPinned"):
        flags.append("Pinned")
    if paper.get("isFavorite"):
        flags.append("Favorite")
    if paper.get("research_domain"):
        flags.append(paper["research_domain"])
    if paper.get("year"):
        flags.append(str(paper["year"]))

    st.markdown(
        f"""
        <div class="pl-paper-card">
            <div class="pl-title">{_safe(title)}</div>
            <div class="pl-muted">{_safe(authors)}</div>
            <p>{_safe(summary_short)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    render_badges(
        flags
        + ([f"Dataset: {paper['dataset']}"] if paper.get("dataset") else [])
        + ([f"Algorithm: {paper['algorithm']}"] if paper.get("algorithm") else [])
        + [f"Keyword: {kw}" for kw in paper.get("keywords", [])[:4]]
    )

    actions = st.columns([0.16, 0.16, 0.18, 0.18, 0.16, 0.16])
    with actions[0]:
        favorite_label = "Unfavorite" if paper.get("isFavorite") else "Favorite"
        if st.button(favorite_label, key=f"fav_{paper['id']}", use_container_width=True):
            db.set_paper_flag(paper["id"], "isFavorite", not bool(paper.get("isFavorite")))
            st.toast(f"{favorite_label} updated.")
            st.rerun()
    with actions[1]:
        pin_label = "Unpin" if paper.get("isPinned") else "Pin"
        if st.button(pin_label, key=f"pin_{paper['id']}", use_container_width=True):
            db.set_paper_flag(paper["id"], "isPinned", not bool(paper.get("isPinned")))
            st.toast(f"{pin_label} updated.")
            st.rerun()
    with actions[2]:
        try:
            json_payload = json.dumps(json.loads(paper.get("jsonContent") or "{}"), indent=2)
        except json.JSONDecodeError:
            json_payload = paper.get("jsonContent") or "{}"
        _copy_button("Copy JSON", json_payload, f"copy_json_{paper['id']}")
    with actions[3]:
        _copy_button("Copy Summary", summary, f"copy_summary_{paper['id']}")
    with actions[4]:
        if paper.get("filepath") and os.path.exists(paper["filepath"]):
            with open(paper["filepath"], "rb") as pdf_file:
                st.download_button(
                    "PDF",
                    data=pdf_file,
                    file_name=paper.get("filename") or "paper.pdf",
                    mime="application/pdf",
                    key=f"dl_{paper['id']}",
                    use_container_width=True,
                )
        else:
            st.caption("PDF unavailable")
    with actions[5]:
        if st.button("Delete", key=f"del_{paper['id']}", use_container_width=True):
            db.delete_paper(paper["id"])
            if paper.get("filepath") and os.path.exists(paper["filepath"]):
                try:
                    os.unlink(paper["filepath"])
                except OSError:
                    st.warning("The database record was deleted, but the PDF file could not be removed.")
            st.toast("Paper deleted.")
            st.rerun()

    with st.expander("View extracted metadata"):
        st.markdown(f"**Filename:** {paper.get('filename') or 'N/A'}")
        st.markdown("#### Abstract")
        st.write(paper.get("abstract") or "N/A")
        st.markdown("#### Methodology")
        st.write(paper.get("methodology") or "N/A")

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### Evaluation Metrics")
            metrics = paper.get("evaluation_metrics", [])
            st.write("\n".join(f"- {metric}" for metric in metrics) if metrics else "N/A")
        with c2:
            st.markdown("#### Key Contributions")
            contributions = paper.get("key_contributions", [])
            st.write("\n".join(f"- {item}" for item in contributions) if contributions else "N/A")

        st.markdown("#### Complete Summary")
        st.write(summary)
        st.markdown("#### Structured JSON")
        try:
            st.json(json.loads(paper.get("jsonContent") or "{}"))
        except json.JSONDecodeError:
            st.code(paper.get("jsonContent") or "{}", language="json")


def render_search_section(db: DatabaseManager) -> None:
    """Render the search dashboard for finding and filtering processed papers."""
    render_hero(
        "Search your local research library",
        "Filter, export, pin, and inspect structured metadata extracted from papers on this machine.",
        "Search Dashboard",
    )
    _render_dashboard(db)

    st.subheader("Library Search")
    filter_options = db.get_filter_options()

    search_query = st.text_input(
        "Search by title, filename, author, keyword, dataset, algorithm, domain, or summary",
        key="universal_search",
        placeholder="Try: transformer, CIFAR, reinforcement learning...",
    )

    filter_cols = st.columns([0.18, 0.18, 0.18, 0.18, 0.16, 0.12])
    with filter_cols[0]:
        domain = st.selectbox("Domain", ["All"] + filter_options["domains"])
    with filter_cols[1]:
        year = st.selectbox("Year", ["All"] + filter_options["years"])
    with filter_cols[2]:
        algorithm = st.selectbox("Algorithm", ["All"] + filter_options["algorithms"])
    with filter_cols[3]:
        dataset = st.selectbox("Dataset", ["All"] + filter_options["datasets"])
    with filter_cols[4]:
        sort_by = st.selectbox("Sort", ["Newest", "Oldest", "Title A-Z", "Favorites"])
    with filter_cols[5]:
        page_size = st.selectbox("Page Size", PAGE_SIZE_OPTIONS, index=1)

    results = db.universal_search(
        search_query,
        domain=domain,
        year=year,
        algorithm=algorithm,
        dataset=dataset,
        sort_by=sort_by,
    )

    if not results:
        render_empty_state(
            "No matching papers",
            "Upload a paper or loosen the filters to explore your local library.",
        )
        return

    _render_exports(results)

    total_pages = max(1, (len(results) + page_size - 1) // page_size)
    page = st.number_input("Page", min_value=1, max_value=total_pages, value=1, step=1)
    start = (page - 1) * page_size
    visible_results = results[start : start + page_size]

    st.caption(f"Showing {start + 1}-{start + len(visible_results)} of {len(results)} papers")
    for paper in visible_results:
        _render_paper_card(db, paper)
