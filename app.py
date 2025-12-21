import streamlit as st
import pandas as pd
from utils import load_data, filter_dataframe, normalize_boolean, infer_column_types, clean_column_names, get_multi_choice_exploded_counts
from analytics import track_visitor, get_visitor_stats
from visuals import render_univariate_visual
from analysis import run_bivariate_analysis
from _version import __version__ # Version import

# Page Config
st.set_page_config(page_title="SurveyAnalytics", layout="wide", page_icon="📊")

# Load CSS
with open("style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Main App
def main():
    # Sidebar
    st.sidebar.title("SurveyAnalytics")

    
    # Load Data
    uploaded_file = st.sidebar.file_uploader("Upload CSV", type=["csv"])
    
    if uploaded_file is None:
        st.info("Please upload a CSV file to begin.")
        
        # Visitor Stats in Sidebar (Bottom)
        stats = get_visitor_stats()
        st.sidebar.markdown("---")
        st.sidebar.markdown(
            f"""
            <div style="background-color: #f1f5f9; padding: 10px; border-radius: 6px; text-align: center; font-size: 0.75rem; color: #4b5563; border: 1px solid #e5e7eb;">
                <b>Visitor Analytics</b><br>
                <span style="font-size: 0.85rem;">Today: <b style="color: #2563EB;">{stats['today']}</b> &nbsp;|&nbsp; Total: <b>{stats['total']}</b></span>
            </div>
            <div style="text-align: right; font-size: 0.8rem; color: #9ca3af; margin-top: 5px;">
                v{__version__}
            </div>
            """,
            unsafe_allow_html=True
        )
        return

    df = load_data(uploaded_file)
    if df is None:
        return

    # Track Visitor (only on successful load)
    track_visitor()
    
    # Clean Column Names (NBSP Fix)
    df = clean_column_names(df)
    # Ensure all columns are unique (handle potential duplicates from cleaning or CSV)
    df = df.loc[:, ~df.columns.duplicated()]
    # Final robust index reset to prevent 'Item wrong length' alignment errors
    df = df.reset_index(drop=True)
    
    # 1. Infer Types
    col_types = infer_column_types(df)
    
    # 2. Normalize Booleans
    df = normalize_boolean(df)

    # Sidebar: Variable List
    st.sidebar.subheader("Variables")
    
    variable_list_html = "<div class='variable-list'>"
    for col, ctype in col_types.items():
        if "ID" in ctype:
            badge_class = "badge-id"
            short_label = "ID"
        elif "날짜" in ctype:
            badge_class = "badge-date"
            short_label = "DATE"
        elif "Boolean" in ctype:
            badge_class = "badge-bool"
            short_label = "BOOL"
        elif "숫자" in ctype:
            badge_class = "badge-num"
            short_label = "NUM"
        elif "복수" in ctype:
            badge_class = "badge-multi"
            short_label = "MULTI"
        elif "주관식" in ctype:
            badge_class = "badge-text"
            short_label = "TEXT"
        else:
            badge_class = "badge-cat"
            short_label = "CAT"
        
        # Truncate Long Names
        display_name = col
        if len(col) > 50:
            display_name = col[:50] + "..."
            
        variable_list_html += f"""
<div class='variable-item'>
    <span class='variable-name'>{display_name}</span>
    <span class='variable-badge {badge_class}'>{short_label}</span>
</div>
"""
    variable_list_html += "</div>"
    st.sidebar.markdown(variable_list_html, unsafe_allow_html=True)
    
    # Visitor Stats (Sidebar Bottom)
    stats = get_visitor_stats()
    st.sidebar.markdown("---")
    st.sidebar.markdown(
        f"""
        <div style="background-color: #f1f5f9; padding: 10px; border-radius: 6px; text-align: center; font-size: 0.75rem; color: #4b5563; border: 1px solid #e5e7eb;">
            <b>Visitor Analytics</b><br>
            <span style="font-size: 0.85rem;">Today: <b style="color: #2563EB;">{stats['today']}</b> &nbsp;|&nbsp; Total: <b>{stats['total']}</b></span>
        </div>
        <div style="text-align: right; font-size: 0.8rem; color: #9ca3af; margin-top: 5px;">
            v{__version__}
        </div>
        """,
        unsafe_allow_html=True
    )

    # Tabs
    tab1, tab2 = st.tabs(["데이터 미리보기", "보고서"])
    
    with tab1:
        st.subheader("데이터 미리보기 (상위 50행)")
        st.dataframe(
            df.head(50).style.set_properties(**{'text-align': 'left', 'white-space': 'nowrap'}),
            use_container_width=True
        )

    with tab2:
        col_main, col_filter = st.columns([3, 1])
        
        with col_filter:
            st.markdown("### Filters")
            filtered_df = filter_dataframe(df, force_show=True)
            
            st.markdown("---")
            st.markdown("### 교차분석")
            
            # Filter options for Cross Analysis (Standard Variable)
            # Allowed: Categorical, Boolean, Numeric
            # Blocked: ID, Date, Text
            
            # 1. Define Priority & Short Codes
            type_priority = {
                "범주형": 0, "복수": 0,  # CAT first
                "숫자": 1,             # NUM second
                "Boolean": 2           # BOOL third
            }
            
            def get_type_emoji(ctype_str):
                if "범주형" in ctype_str: return "🗂️"
                if "복수" in ctype_str: return "☑️"
                if "숫자" in ctype_str: return "🔢"
                if "Boolean" in ctype_str: return "🔘"
                return "❓"

            # 2. Filter & Sort Candidates
            cross_candidates = []
            for c, t in col_types.items():
                # Exclude ID, Date, Text, Multi-choice
                if any(x in t for x in ['ID', '날짜', '주관식', 'Short', '복수']):
                    continue
                cross_candidates.append(c)
            
            # Sort by Priority then Name
            cross_candidates.sort(key=lambda x: (
                type_priority.get(col_types[x].split()[0], 99), # Sort by Type
                x # Then by Name
            ))
                
            standard_col = st.selectbox(
                "그룹 변수 (Group Variable)", 
                options=["None"] + cross_candidates,
                index=0,
                format_func=lambda x: "None" if x == "None" else f"{get_type_emoji(col_types[x])}  {x}"
            )

        with col_main:
            st.markdown("### Analysis Report")
            
            relevant_cols = [c for c in filtered_df.columns if c != standard_col]
            
            if standard_col == "None":
                # --- UNIVARIATE ANALYSIS ---
                for col in relevant_cols:
                    ctype = col_types.get(col, "Unknown")
                    if 'ID' in ctype or '날짜' in ctype:
                        continue
                        
                    with st.expander(f"{col}", expanded=True):
                        render_univariate_visual(col, ctype, filtered_df)
            else:
                # --- BIVARIATE ANALYSIS ---
                st.info(f"Cross-analyzing against: **{standard_col}**")
                for col in relevant_cols:
                    ctype = col_types.get(col, "Unknown")
                    if any(x in ctype for x in ['ID', '날짜', '주관식', 'Short']):
                        continue
                    if col == standard_col:
                        continue

                    with st.expander(f"{col}  (by {standard_col})", expanded=True):
                        run_bivariate_analysis(standard_col, col, ctype, filtered_df)

if __name__ == "__main__":
    main()
