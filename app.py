import streamlit as st
import pandas as pd
from utils import load_data, filter_dataframe, normalize_boolean, infer_column_types, clean_column_names, get_multi_choice_exploded_counts, plot_chart
from analytics import track_visitor, get_visitor_stats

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
            
            # --- UNIVARIATE ANALYSIS (No Standard Variable) ---
            if standard_col == "None":
                for col in relevant_cols:
                    ctype = col_types.get(col, "Unknown")
                    
                    # Rule 1: Skip ID & Date
                    if 'ID' in ctype or '날짜' in ctype:
                        continue
                        
                    with st.expander(f"{col}", expanded=True):
                        try:
                            # Rule 2: Numeric (Bar + Mean)
                            if '숫자' in ctype:
                                mean_val = filtered_df[col].mean()
                                st.markdown(f"**Average**: `{mean_val:.2f}`")
                                
                                # Value Counts
                                counts = filtered_df[col].value_counts().sort_index()
                                
                                # Fill Missing Likert Values (range check)
                                _min, _max = filtered_df[col].min(), filtered_df[col].max()
                                if (_max - _min) < 12:
                                    full_index = range(int(_min), int(_max) + 1)
                                    counts = counts.reindex(full_index, fill_value=0)
                                
                                # Explicit frame + Altair Sort (Label Desc: 5->1)
                                chart_df = pd.DataFrame({'val': counts.index, 'count': counts.values})
                                chart = plot_chart(chart_df, x_col='count', y_col='val', sort_msg='label_desc')
                                st.altair_chart(chart, use_container_width=True)
                                
                            # Rule 4: Multi-Choice Comma (Split + Bar)
                            elif '복수' in ctype or 'Comma' in ctype:
                                counts = get_multi_choice_exploded_counts(filtered_df[col])
                                chart_df = pd.DataFrame({'val': counts.index, 'count': counts.values})
                                # Count Desc (Max->Min)
                                chart = plot_chart(chart_df, x_col='count', y_col='val', sort_msg='count_desc')
                                st.altair_chart(chart, use_container_width=True)
                                
                            # Rule 5: Boolean (Horizontal Bar)
                            elif 'Boolean' in ctype:
                                counts = filtered_df[col].value_counts()
                                chart_df = pd.DataFrame({'val': counts.index.astype(str), 'count': counts.values})
                                # Label Desc (True->False)
                                chart = plot_chart(chart_df, x_col='count', y_col='val', sort_msg='label_desc')
                                st.altair_chart(chart, use_container_width=True)
                                
                            # Rule 6: Open-Ended Text (Table)
                            elif ('주관식' in ctype and 'Open-ended' in ctype) or ('Short' in ctype):
                                st.dataframe(filtered_df[[col]].dropna(), use_container_width=True)

                            # Rule 3: Categorical (Bar)
                            else:
                                counts = filtered_df[col].value_counts()
                                chart_df = pd.DataFrame({'val': counts.index, 'count': counts.values})
                                # Count Desc (Max->Min)
                                chart = plot_chart(chart_df, x_col='count', y_col='val', sort_msg='count_desc')
                                st.altair_chart(chart, use_container_width=True)
                                
                        except Exception as e:
                            st.warning(f"Could not visualize {col}: {e}")

            # --- BIVARIATE ANALYSIS (Cross-Tab) ---
            else:
                st.info(f"Cross-analyzing against: **{standard_col}**")
                
                for col in relevant_cols:
                    ctype = col_types.get(col, "Unknown")
                    
                    # Rule 1: Skip ID, Date, and Text (Open-Ended)
                    if any(x in ctype for x in ['ID', '날짜', '주관식', 'Short']):
                        continue

                    # Rule 2: Skip Self-Comparison
                    if col == standard_col:
                        continue

                    with st.expander(f"{col}  (by {standard_col})", expanded=True):
                        try:
                            # For Visualizations, prepare Cross-Tab
                            # --- DATA PREPARATION (Safe Series Extraction) ---
                            # Robustly extract exactly one series for each variable (handle duplicate collisions)
                            s_data = filtered_df[standard_col]
                            if hasattr(s_data, 'ndim') and s_data.ndim > 1: s_data = s_data.iloc[:, 0]
                            
                            t_data = filtered_df[col]
                            if hasattr(t_data, 'ndim') and t_data.ndim > 1: t_data = t_data.iloc[:, 0]

                            # Multi-Choice Handling
                            if '복수' in ctype or 'Multi-Choice' in ctype or 'Comma' in ctype:
                                # Safe explicit construction of sub_df with unique internal names temporarily
                                sub_df = pd.DataFrame({'__G__': s_data, '__T__': t_data}).dropna().copy().reset_index(drop=True)
                                sub_df['__split_val'] = sub_df['__T__'].astype(str).str.split(',')
                                
                                exploded = sub_df.explode('__split_val')
                                exploded = exploded.reset_index(drop=True)
                                exploded['__split_val'] = exploded['__split_val'].str.strip()
                                
                                crosstab = pd.crosstab(exploded['__G__'], exploded['__split_val'], normalize='index')
                                # For subsequent table/sorting logic
                                working_df = pd.DataFrame({standard_col: s_data, col: t_data})
                            else:
                                crosstab = pd.crosstab(s_data, t_data, normalize='index')
                                working_df = pd.DataFrame({standard_col: s_data, col: t_data})

                            # Global Sort Order: Sort Groups by Total Count Descending (Popularity)
                            group_order = s_data.dropna().value_counts().index.tolist()

                            # --- CROSS-TAB TABLE PREPARATION ---
                            # Columns: Group Variable (standard_col), Rows: Target Variable (col)
                            # Cell Value: "Count (Percentage%)"
                            
                            # Determine Target Row Order
                            if '숫자' in ctype:
                                # Likert 1-5 Ascending (ensure strings for table alignment)
                                try:
                                    t_range = [int(v) for v in crosstab.columns if str(v).lower().replace('.0','') .isdigit()]
                                    t_order = [str(v) for v in sorted(t_range)] if t_range else [str(x) for x in sorted(crosstab.columns)]
                                except:
                                    t_order = [str(x) for x in sorted(crosstab.columns)]
                            elif 'Boolean' in ctype:
                                # Use explicit string labels to prevent checkbox rendering and ensure alignment
                                t_order = ["True", "False"]
                            else:
                                # Categorical / Multi: Sort by popularity
                                t_order = [str(x) for x in crosstab.sum(axis=0).sort_values(ascending=False).index.tolist()]

                           # --- CROSS-TAB TABLE PREPARATION (Transposed: Groups as Rows) ---
                            if '복수' in ctype or 'Multi-Choice' in ctype or 'Comma' in ctype:
                                ct_counts = pd.crosstab(exploded['__G__'], exploded['__split_val'])
                                ct_perc = pd.crosstab(exploded['__G__'], exploded['__split_val'], normalize='index')
                            else:
                                ct_counts = pd.crosstab(s_data, t_data)
                                ct_perc = pd.crosstab(s_data, t_data, normalize='index')

                            # ENSURE STRING COLUMNS: Fix for '0 (0.0%)' bug where numeric 1 != string '1'
                            ct_counts.columns = ct_counts.columns.astype(str)
                            ct_perc.columns = ct_perc.columns.astype(str)

                            # Align with orders (all strings now)
                            ct_counts = ct_counts.reindex(index=group_order, columns=t_order).fillna(0).astype(int)
                            ct_perc = ct_perc.reindex(index=group_order, columns=t_order).fillna(0)

                            # Format Cells
                            display_table = pd.DataFrame(index=group_order, columns=t_order)
                            for r in group_order:
                                for c in t_order:
                                    val_c = ct_counts.loc[r, c]
                                    val_p = ct_perc.loc[r, c]
                                    display_table.loc[r, c] = f"{val_c:,} ({val_p*100:.1f}%)"

                            # For Numeric: Add Average Column
                            if '숫자' in ctype:
                                means = working_df.groupby(standard_col)[col].mean()
                                display_table['Average'] = means.reindex(group_order).map(lambda x: f"{x:.2f}" if pd.notnull(x) else "-")

                            # UI Refinement
                            display_table.index = display_table.index.astype(str)
                            display_table = display_table.reset_index().rename(columns={'index': 'Group'})

                            # Display Table
                            st.write(f"**Summary Table**: {col}")
                            
                            # Build column config to ensure equal widths for category columns
                            col_config = {"Group": st.column_config.TextColumn("Group", width="medium")}
                            for c in t_order:
                                col_config[str(c)] = st.column_config.TextColumn(str(c), width="small")
                            if '숫자' in ctype:
                                col_config['Average'] = st.column_config.TextColumn("Average", width="small")

                            st.dataframe(
                                display_table, 
                                use_container_width=True, 
                                hide_index=True,
                                column_config=col_config
                            )

                            # Sorting for Chart Columns (Target Categories) remains as before
                            if '숫자' in ctype:
                                sorted_cols = sorted(crosstab.columns)
                                crosstab = crosstab.reindex(columns=sorted_cols)
                            elif 'Boolean' in ctype:
                                sorted_cols = sorted(crosstab.columns, reverse=True)
                                crosstab = crosstab.reindex(columns=sorted_cols)
                            else:
                                col_sums = crosstab.sum(axis=0).sort_values(ascending=False)
                                crosstab = crosstab.reindex(columns=col_sums.index)

                            # Visualize: 100% Stacked Bar Chart with Explicit Labels
                            # Reset index to make the Group Variable a column
                            vis_df = crosstab.reset_index()
                            # SAFE RENAMING: Rename the group column to 'GroupLabel' to avoid Altair issues with special chars (., [], etc.)
                            safe_group_col = "__GroupLabel__"
                            vis_df.rename(columns={vis_df.columns[0]: safe_group_col}, inplace=True)
                            
                            # Melt to long format for Altair
                            melted = vis_df.melt(id_vars=safe_group_col, var_name='Response', value_name='Proportion')
                            
                            import altair as alt
                            
                            # --- COLOR ENCODING (Restore Gradient) ---
                            if '숫자' in ctype:
                                # Enforce 1-5 Gradient Scale (Red -> Blue)
                                domain = ['1', '2', '3', '4', '5']
                                color_range = ['#EF4444', '#FCA5A5', '#E5E7EB', '#93C5FD', '#2563EB']
                                color_scale = alt.Scale(domain=domain, range=color_range)
                                color_encoding = alt.Color('Response', legend=None, scale=color_scale)
                            else:
                                color_encoding = alt.Color('Response', legend=None)
                            
                            chart = alt.Chart(melted).mark_bar().encode(
                                x=alt.X('Proportion', stack='normalize', axis=alt.Axis(format='%', title='Percentage')),
                                y=alt.Y(safe_group_col, title=None, sort=group_order), 
                                color=color_encoding,
                                tooltip=[
                                    alt.Tooltip(safe_group_col, title='Group'),
                                    alt.Tooltip('Response', title='Response'),
                                    alt.Tooltip('Proportion', format='.1%', title='Percentage')
                                ]
                            ).properties(height=300 + (len(vis_df) * 10)) # Dynamic height
                            
                            st.altair_chart(chart, use_container_width=True)
                            
                        except Exception as e:
                            import traceback
                            st.warning(f"Analysis failed for **{col}**")
                            with st.expander("Show Detailed Error (Debugging)"):
                                st.code(traceback.format_exc())

if __name__ == "__main__":
    main()
