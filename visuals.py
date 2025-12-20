import streamlit as st
import pandas as pd
from utils import get_multi_choice_exploded_counts

def render_univariate_visual(col, ctype, df):
    """
    Renders the appropriate chart/table for a single variable based on its type.
    """
    try:
        if any(x in ctype for x in ['ID', '날짜']):
            return # Skip

        if '숫자' in ctype:
            mean_val = df[col].mean()
            st.markdown(f"**Average**: `{mean_val:.2f}`")
            
            counts = df[col].value_counts().sort_index(ascending=False)
            # Fill Missing Likert Values (range check)
            _min, _max = df[col].min(), df[col].max()
            if pd.notnull(_min) and pd.notnull(_max) and (_max - _min) < 12:
                full_index = range(int(_min), int(_max) + 1)
                counts = counts.reindex(full_index, fill_value=0).sort_index(ascending=False)
            
            st.bar_chart(counts, horizontal=True)

        elif '복수' in ctype or 'Multi-Choice' in ctype or 'Comma' in ctype:
            counts = get_multi_choice_exploded_counts(df[col])
            st.bar_chart(counts, horizontal=True)

        elif 'Boolean' in ctype:
            counts = df[col].value_counts().sort_index(ascending=False)
            st.bar_chart(counts, horizontal=True)

        elif ('주관식' in ctype and 'Open-ended' in ctype) or ('Short' in ctype) or ('Text' in ctype):
            st.dataframe(df[[col]].dropna().head(50), hide_index=True, use_container_width=True)

        else:
            counts = df[col].value_counts().sort_values(ascending=False)
            st.bar_chart(counts, horizontal=True)
            
    except Exception as e:
        st.warning(f"Could not visualize {col}: {e}")
