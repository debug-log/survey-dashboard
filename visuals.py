import streamlit as st
import pandas as pd
from utils import get_multi_choice_exploded_counts

def render_univariate_visual(col, ctype, df):
    """
    Renders the appropriate chart/table for a single variable based on its type.
    """
    try:
        import altair as alt

        if any(x in ctype for x in ['ID', '날짜']):
            return # Skip

        # Prepare Data for Visualization
        chart_data = None
        count_col = 'Count'
        label_col = 'Response'
        
        # Color Palette
        primary_color = '#2563EB' # Brand Blue

        if '숫자' in ctype:
            mean_val = df[col].mean()
            st.markdown(f"**Average**: `{mean_val:.2f}`")
            
            # Numeric Distribution (Count per Value)
            # Use value_counts to get discrete distribution for Likert/Scores
            counts = df[col].value_counts().sort_index(ascending=True)
            
            # Fill Missing Likert Values (range check 1-5 or 1-10)
            _min, _max = df[col].min(), df[col].max()
            if pd.notnull(_min) and pd.notnull(_max) and (_max - _min) < 12:
                try:
                    full_index = range(int(_min), int(_max) + 1)
                    counts = counts.reindex(full_index, fill_value=0)
                except:
                    pass
            
            chart_df = counts.reset_index()
            chart_df.columns = [label_col, count_col]
            # Ensure label is string for categorical axis in Altair
            chart_df[label_col] = chart_df[label_col].astype(str)
            
            chart = alt.Chart(chart_df).mark_bar(color=primary_color).encode(
                x=alt.X(count_col, title='Count'),
                y=alt.Y(label_col, title='Score', sort=None), # Already sorted by index
                tooltip=[label_col, count_col]
            ).properties(height=300)
            
            st.altair_chart(chart, use_container_width=True)

        elif '복수' in ctype or 'Multi-Choice' in ctype or 'Comma' in ctype:
            # Multi-choice Logic
            counts = get_multi_choice_exploded_counts(df[col])
            chart_df = counts.reset_index()
            chart_df.columns = [label_col, count_col]
            
            chart = alt.Chart(chart_df).mark_bar(color=primary_color).encode(
                x=alt.X(count_col, title='Count'),
                y=alt.Y(label_col, title='Option', sort='-x'),
                tooltip=[label_col, count_col]
            ).properties(height=max(300, len(chart_df)*20))
            
            st.altair_chart(chart, use_container_width=True)

        elif 'Boolean' in ctype:
            counts = df[col].value_counts().sort_index(ascending=False)
            chart_df = counts.reset_index()
            chart_df.columns = [label_col, count_col]
            chart_df[label_col] = chart_df[label_col].astype(str)

            # Boolean Specific Colors
            color_scale = alt.Scale(domain=['True', 'False'], range=['#1D4ED8', '#64748B'])
            
            chart = alt.Chart(chart_df).mark_bar().encode(
                x=alt.X(count_col, title='Count'),
                y=alt.Y(label_col, title='Response'),
                color=alt.Color(label_col, scale=color_scale, legend=None),
                tooltip=[label_col, count_col]
            ).properties(height=150)
            
            st.altair_chart(chart, use_container_width=True)

        elif ('주관식' in ctype and 'Open-ended' in ctype) or ('Short' in ctype) or ('Text' in ctype):
            st.dataframe(df[[col]].dropna().head(50), hide_index=True, use_container_width=True)

        else:
            # Categorical / Default
            counts = df[col].value_counts().sort_values(ascending=False)
            chart_df = counts.reset_index()
            chart_df.columns = [label_col, count_col]
            chart_df[label_col] = chart_df[label_col].astype(str)
            
            chart = alt.Chart(chart_df).mark_bar(color=primary_color).encode(
                x=alt.X(count_col, title='Count'),
                y=alt.Y(label_col, title='Response', sort='-x'),
                tooltip=[label_col, count_col]
            ).properties(height=max(300, len(chart_df)*20))
            
            st.altair_chart(chart, use_container_width=True)
            
    except Exception as e:
        st.warning(f"Could not visualize {col}: {e}")
