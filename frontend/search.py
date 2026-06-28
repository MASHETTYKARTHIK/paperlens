import streamlit as st
import pandas as pd
from database.sqlite import DatabaseManager

def render_search_section(db: DatabaseManager):
    st.header("Search Knowledge Base")
    
    with st.form("search_form"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            title = st.text_input("Title")
            author = st.text_input("Author")
        
        with col2:
            keyword = st.text_input("Keyword")
            domain = st.text_input("Domain")
            
        with col3:
            dataset = st.text_input("Dataset")
            algorithm = st.text_input("Algorithm")
            
        submit = st.form_submit_button("Search")
        
    if submit:
        query = {}
        if title: query['title'] = title
        if author: query['author'] = author
        if keyword: query['keyword'] = keyword
        if domain: query['domain'] = domain
        if dataset: query['dataset'] = dataset
        if algorithm: query['algorithm'] = algorithm
        
        with st.spinner("Searching..."):
            try:
                results = db.search_papers(query)
                
                if results:
                    st.success(f"Found {len(results)} matching papers.")
                    
                    for paper in results:
                        with st.expander(f"📄 {paper['title']} ({paper['year']})"):
                            st.write(f"**Authors:** {', '.join(paper['authors'])}")
                            st.write(f"**Domain:** {paper['domain']}")
                            st.write(f"**Summary:** {paper['summary']}")
                            
                            # Show full JSON
                            if st.button("Show full JSON", key=f"btn_{paper['id']}"):
                                st.json(paper['jsonContent'])
                else:
                    st.info("No papers found matching your criteria.")
                    
            except Exception as e:
                st.error(f"Search failed: {str(e)}")
