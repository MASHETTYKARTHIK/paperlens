import streamlit as st
import json
import os
from database.sqlite import DatabaseManager

def render_search_section(db: DatabaseManager):
    # DASHBOARD
    stats = db.get_dashboard_stats()
    
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Total Papers", stats.get("Total", 0))
    with col2:
        st.metric("Completed", stats.get("COMPLETED", 0))
    with col3:
        st.metric("Processing", stats.get("PROCESSING", 0))
    with col4:
        st.metric("Failed", stats.get("FAILED", 0))
    with col5:
        st.metric("Last Upload", stats.get("Last Upload", "N/A"))
        
    st.markdown("---")
    
    # UNIVERSAL SEARCH
    st.header("Search Knowledge Base")
    search_query = st.text_input(
        "Search by paper title, filename, author, keyword, dataset, algorithm or domain...",
        key="universal_search"
    )
    
    # Run search if there's a query, otherwise show all completed papers
    if search_query:
        results = db.universal_search(search_query)
    else:
        results = db.universal_search("") # Returns all
        
    if not results:
        st.info("No matching research papers found.")
        return
        
    st.write(f"Found {len(results)} paper(s).")
    
    # DISPLAY MODERN CARDS
    for paper in results:
        with st.container():
            st.markdown(f"### {paper['title']}")
            
            col_info, col_actions = st.columns([0.8, 0.2])
            
            with col_info:
                authors = ", ".join(paper.get('authors', [])) if paper.get('authors') else "Unknown"
                st.write(f"**Authors:** {authors} | **Year:** {paper.get('year', 'Unknown')} | **Domain:** {paper.get('research_domain', 'Unknown')}")
                
                # Badges for keywords/dataset/algorithm
                badges = []
                if paper.get('dataset'): badges.append(f"📊 {paper['dataset']}")
                if paper.get('algorithm'): badges.append(f"⚙️ {paper['algorithm']}")
                for kw in paper.get('keywords', [])[:3]: badges.append(f"🏷️ {kw}")
                
                if badges:
                    st.markdown(" ".join([f"`{b}`" for b in badges]))
                    
                st.caption(paper.get('summary', '')[:200] + "..." if len(paper.get('summary', '')) > 200 else paper.get('summary', ''))
                
            with col_actions:
                if paper.get('filepath') and os.path.exists(paper['filepath']):
                    # Provide download button for PDF
                    with open(paper['filepath'], "rb") as f:
                        st.download_button(
                            label="📄 Open PDF",
                            data=f,
                            file_name=paper['filename'] or "paper.pdf",
                            mime="application/pdf",
                            key=f"dl_{paper['id']}"
                        )
                
                if st.button("🗑 Delete", key=f"del_{paper['id']}"):
                    db.delete_paper(paper['id'])
                    # Try to delete file
                    if paper.get('filepath') and os.path.exists(paper['filepath']):
                        try:
                            os.unlink(paper['filepath'])
                        except:
                            pass
                    st.rerun()

            # View Details expander
            with st.expander("📖 View Details"):
                st.markdown(f"**Filename:** {paper.get('filename')}")
                st.markdown("#### Abstract")
                st.write(paper.get('abstract', 'N/A'))
                
                st.markdown("#### Methodology")
                st.write(paper.get('methodology', 'N/A'))
                
                c1, c2 = st.columns(2)
                with c1:
                    st.markdown("#### Evaluation Metrics")
                    metrics = paper.get('evaluation_metrics', [])
                    if metrics:
                        for m in metrics: st.markdown(f"- {m}")
                    else:
                        st.write("N/A")
                with c2:
                    st.markdown("#### Key Contributions")
                    contribs = paper.get('key_contributions', [])
                    if contribs:
                        for c in contribs: st.markdown(f"- {c}")
                    else:
                        st.write("N/A")
                        
                st.markdown("#### Complete Summary")
                st.write(paper.get('summary', 'N/A'))
            
            st.markdown("---")
