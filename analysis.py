import streamlit as st
import pandas as pd
import altair as alt

def run_bivariate_analysis(standard_col, col, ctype, filtered_df):
    """
    Executes the bivariate analysis for a specific pair of columns.
    Includes summary table generation and 100% normalized stacked bar chart.
    """
    try:
        # 1. Safe Series Extraction
        s_data = filtered_df[standard_col]
        if hasattr(s_data, 'ndim') and s_data.ndim > 1: s_data = s_data.iloc[:, 0]
        
        t_data = filtered_df[col]
        if hasattr(t_data, 'ndim') and t_data.ndim > 1: t_data = t_data.iloc[:, 0]

        # 2. Data Preparation
        is_multi = any(x in ctype for x in ['복수', 'Multi-Choice', 'Comma'])
        
        if is_multi:
            # Multi-Choice: Calculate base sizes (respondents per group) before exploding
            sub_df = pd.DataFrame({'__G__': s_data, '__T__': t_data}).dropna().copy().reset_index(drop=True)
            # Ensure group labels are strings for alignment
            sub_df['__G__'] = sub_df['__G__'].astype(str)
            group_base_counts = sub_df['__G__'].value_counts()
            
            sub_df['__split_val'] = sub_df['__T__'].astype(str).str.split(',')
            exploded = sub_df.explode('__split_val')
            exploded = exploded.reset_index(drop=True)
            exploded['__split_val'] = exploded['__split_val'].str.strip()
            
            crosstab = pd.crosstab(exploded['__G__'], exploded['__split_val'], normalize='index')
            working_df = pd.DataFrame({standard_col: s_data, col: t_data})
        else:
            crosstab = pd.crosstab(s_data, t_data, normalize='index')
            working_df = pd.DataFrame({standard_col: s_data, col: t_data})

        # CRITICAL FIX: Ensure crosstab columns are strings to match t_order types (prevents empty charts)
        crosstab.columns = crosstab.columns.astype(str)

        # Global Sort Order (Groups by Popularity)
        group_order = s_data.dropna().value_counts().index.tolist()

        # 3. Determine Response Order for Table/Chart
        if '숫자' in ctype:
            try:
                t_range = [int(v) for v in crosstab.columns if str(v).lower().replace('.0','') .isdigit()]
                t_order = [str(v) for v in sorted(t_range)] if t_range else [str(x) for x in sorted(crosstab.columns)]
            except:
                t_order = [str(x) for x in sorted(crosstab.columns)]
        elif 'Boolean' in ctype:
            t_order = ["True", "False"]
        else:
            t_order = [str(x) for x in crosstab.sum(axis=0).sort_values(ascending=False).index.tolist()]

        # 4. Prepare Summary Table (Transposed: Groups as Rows)
        if is_multi:
            ct_counts = pd.crosstab(exploded['__G__'], exploded['__split_val'])
            # PERCENTAGE REFINEMENT: In Multi-choice, percentage is (Count / Total Respondents in Group)
            # This allows row totals to exceed 100%.
            ct_counts.index = ct_counts.index.astype(str)
            ct_counts.columns = ct_counts.columns.astype(str)
            ct_perc = ct_counts.div(group_base_counts, axis=0)
        else:
            ct_counts = pd.crosstab(s_data, t_data)
            ct_perc = pd.crosstab(s_data, t_data, normalize='index')

        ct_counts.columns = ct_counts.columns.astype(str)
        ct_perc.columns = ct_perc.columns.astype(str)
        ct_counts.index = ct_counts.index.astype(str)
        ct_perc.index = ct_perc.index.astype(str)

        ct_counts = ct_counts.reindex(index=group_order, columns=t_order).fillna(0).astype(int)
        ct_perc = ct_perc.reindex(index=group_order, columns=t_order).fillna(0)

        display_table = pd.DataFrame(index=group_order, columns=t_order)
        for r in group_order:
            for c in t_order:
                val_c = ct_counts.loc[r, c]
                val_p = ct_perc.loc[r, c]
                display_table.loc[r, c] = f"{val_c:,} ({val_p*100:.1f}%)"

        if '숫자' in ctype:
            means = working_df.groupby(standard_col)[col].mean()
            # Ensure index match via string cast
            means.index = means.index.astype(str)
            display_table['Average'] = means.reindex(group_order).map(lambda x: f"{x:.2f}" if pd.notnull(x) else "-")

        display_table = display_table.reset_index().rename(columns={'index': 'Group'})

        st.write(f"**Summary Table**: {col}")
        col_config = {"Group": st.column_config.TextColumn("Group", width="medium")}
        for c in t_order:
            col_config[str(c)] = st.column_config.TextColumn(str(c), width="small")
        if '숫자' in ctype:
            col_config['Average'] = st.column_config.TextColumn("Average", width="small")

        st.dataframe(display_table, use_container_width=True, hide_index=True, column_config=col_config)

        # 5. Visualize (100% Stacked Bar)
        # Skip charts for Multi-choice as requested
        if is_multi:
            return

        # Always use t_order for consistency between table and chart columns
        vis_df = crosstab.reindex(index=group_order, columns=t_order).reset_index()
        
        safe_group_col = "__GroupLabel__"
        vis_df.rename(columns={vis_df.columns[0]: safe_group_col}, inplace=True)
        melted = vis_df.melt(id_vars=safe_group_col, var_name='Response', value_name='Proportion')

        # Convert Response to string for reliable color scale mapping
        melted['Response'] = melted['Response'].astype(str)

        if '숫자' in ctype:
            # Red-Blue Diverging style with Gray in the middle (Red, light red, gray, light blue, blue)
            domain = ['1', '2', '3', '4', '5']
            color_range = ['#EF4444', '#FCA5A5', '#E5E7EB', '#93C5FD', '#2563EB'] 
            color_encoding = alt.Color('Response', scale=alt.Scale(domain=domain, range=color_range), sort=domain)
        elif 'Boolean' in ctype:
            # High Visibility for Boolean: Vivid Blue vs Bright Gray/Slate
            domain = ['True', 'False']
            color_range = ['#1D4ED8', '#64748B'] # Vivid Blue, Slate Gray
            color_encoding = alt.Color('Response', scale=alt.Scale(domain=domain, range=color_range), sort=domain)
        else:
            # High-Visibility Qualitative Palette (Vivid)
            vivid_palette = [
                '#E6194B', '#3CB44B', '#FFE119', '#4363D8', '#F58231', 
                '#911EB4', '#42D4F4', '#F032E6', '#BFEF45', '#FABEBE', 
                '#469990', '#E6BEFF', '#9A6324', '#FFFAC8', '#800000', 
                '#AAFFC3', '#808000', '#FFD8B1', '#000075', '#A9A9A9'
            ]
            color_encoding = alt.Color('Response', scale=alt.Scale(range=vivid_palette))
        
        chart = alt.Chart(melted).mark_bar().encode(
            x=alt.X('Proportion', stack='normalize', axis=alt.Axis(format='%', title='Percentage')),
            y=alt.Y(safe_group_col, title=None, sort=group_order), 
            color=color_encoding,
            tooltip=[
                alt.Tooltip(safe_group_col, title='Group'),
                alt.Tooltip('Response', title='Response'),
                alt.Tooltip('Proportion', format='.1%', title='Percentage')
            ]
        ).properties(height=300 + (len(vis_df) * 10))
        
        st.altair_chart(chart, use_container_width=True)

    except Exception as e:
        import traceback
        st.warning(f"Analysis failed for **{col}**")
        with st.expander("Show Detailed Error (Debugging)"):
            st.code(traceback.format_exc())
