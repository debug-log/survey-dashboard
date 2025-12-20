import pandas as pd
import streamlit as st


@st.cache_data
def load_data(file):
    """
    Load CSV data from an uploaded file.
    """
    try:
        df = pd.read_csv(file)
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None

def clean_column_names(df):
    """
    Decodes HTML entities in column names and normalizes spaces.
    e.g. &nbsp; -> space, &gt; -> >, &lt; -> <
    Also replaces non-breaking spaces (\xa0) with regular spaces using logic.
    """
    import html
    import re
    df.columns = [
        re.sub(r'\s+', ' ', html.unescape(col).replace('\xa0', ' ')).strip()
        for col in df.columns
    ]
    return df

def get_multi_choice_exploded_counts(series):
    """
    Splits comma-separated values and returns value counts of individual tokens.
    """
    return series.dropna().astype(str).str.split(',').explode().str.strip().value_counts()

def filter_dataframe(df, force_show=False):
    """
    Adds a UI on top of a dataframe to let viewers filter columns
    """
    if not force_show:
        modify = st.checkbox("Add filters")
        if not modify:
            return df
    else:
        # If forced, we assume we want to filter, dropping the checkbox
        pass

    df = df.copy()
    
    # Try to convert datetimes into a standard format
    for col in df.columns:
        if pd.api.types.is_object_dtype(df[col]):
            try:
                df[col] = pd.to_datetime(df[col])
            except Exception:
                pass

    modification_container = st.container()

    with modification_container:
        to_filter_columns = st.multiselect("Filter dataframe on", df.columns)
        
        for column in to_filter_columns:
            left, right = st.columns((1, 20))
            # Treat columns with < 10 unique values as categorical
            if pd.api.types.is_categorical_dtype(df[column]) or df[column].nunique() < 10:
                user_cat_input = right.multiselect(
                    f"Values for {column}",
                    df[column].unique(),
                    default=list(df[column].unique()),
                )
                df = df[df[column].isin(user_cat_input)]
            elif pd.api.types.is_numeric_dtype(df[column]):
                _min = float(df[column].min())
                _max = float(df[column].max())
                step = (_max - _min) / 100
                user_num_input = right.slider(
                    f"Values for {column}",
                    min_value=_min,
                    max_value=_max,
                    value=(_min, _max),
                    step=step,
                )
                df = df[df[column].between(*user_num_input)]
            elif pd.api.types.is_datetime64_any_dtype(df[column]):
                user_date_input = right.date_input(
                    f"Values for {column}",
                    value=(
                        df[column].min(),
                        df[column].max(),
                    ),
                )
                if len(user_date_input) == 2:
                    user_date_input = tuple(map(pd.to_datetime, user_date_input))
                    start_date, end_date = user_date_input
                    df = df.loc[df[column].between(start_date, end_date)]
            else:
                user_text_input = right.text_input(
                    f"Substring or regex in {column}",
                )
                if user_text_input:
                    df = df[df[column].astype(str).str.contains(user_text_input)]

    return df



def normalize_boolean(df):
    """
    Convert string 'TRUE'/'FALSE' to boolean objects.
    """
    BOOLEAN_MAP = {'TRUE': True, 'FALSE': False, 'T': True, 'F': False, 'YES': True, 'NO': False, '1': True, '0': False}
    VALID_BOOL_STRS = set(BOOLEAN_MAP.keys())

    for col in df.columns:
        if df[col].dtype == 'object':
            valid_vals = df[col].dropna().astype(str).str.upper().str.strip()
            total_valid = len(valid_vals)
            if total_valid == 0:
                continue
            
            # Check ratio
            match_count = valid_vals.isin(VALID_BOOL_STRS).sum()
            if match_count / total_valid > 0.9:
                 df[col] = df[col].astype(str).str.upper().str.strip().map(BOOLEAN_MAP)
                 df[col] = df[col].astype('boolean')
    return df

def infer_column_types(df):
    """
    Infers semantic types for each column.
    """
    types = {}
    BOOLEAN_MAP = {'TRUE': True, 'FALSE': False, 'T': True, 'F': False, 'YES': True, 'NO': False, '1': True, '0': False}
    VALID_BOOL_STRS = set(BOOLEAN_MAP.keys())
    
    for col in df.columns:
        valid_rows = df[col].dropna()
        n_unique = valid_rows.nunique()
        n_total = len(valid_rows) if len(valid_rows) > 0 else 0
        
        # 0. Boolean Check (Highest Priority)
        # Strict Dtype Check
        if pd.api.types.is_bool_dtype(df[col]):
            types[col] = 'Boolean'
            continue
            
        # 1. Numeric Check
        if pd.api.types.is_numeric_dtype(df[col]):
            # Check if it's actually 0/1 boolean
            if n_unique <= 2:
                unique_vals = set(valid_rows.unique())
                if unique_vals.issubset({0, 1}) or unique_vals.issubset({0.0, 1.0}):
                     types[col] = 'Boolean'
                     continue
            
            # If it's numeric but name suggests ID and is unique...
            if ('id' in col.lower() or '아이디' in col) and n_unique == len(df):
                 types[col] = '고유 ID'
            else:
                 types[col] = '숫자형'
            continue
            
        # 2. Date Check
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            types[col] = '날짜형'
            continue
            
        date_keywords = ['at', 'date', 'time', '일시', '날짜']
        if any(k in col.lower() for k in date_keywords):
             try:
                 # Try strict parsing
                 pd.to_datetime(valid_rows.iloc[:50], errors='raise')
                 types[col] = '날짜형'
                 continue
             except:
                 pass

        # Soft Content Check (Relaxed) for Objects that look like Booleans
        if pd.api.types.is_object_dtype(df[col]) or pd.api.types.is_string_dtype(df[col]):
            valid_vals = valid_rows.astype(str).str.upper().str.strip()
            total_valid = len(valid_vals)
            if total_valid > 0:
                match_count = valid_vals.isin(VALID_BOOL_STRS).sum()
                if match_count / total_valid > 0.9:
                    types[col] = 'Boolean'
                    continue
            
        # String Logic
        if pd.api.types.is_object_dtype(df[col]):
            valid_rows_str = valid_rows.astype(str)
            avg_len = valid_rows_str.str.len().mean() if len(valid_rows_str) > 0 else 0
            
            # 3. ID Check (Strict)
            # Rule: Unique (or High Cardinality), No Missing, Alphanumeric only
            # Ref: User said ID might not be unique.
            is_high_cardinality = (n_unique > len(df) * 0.9)
            no_missing = (df[col].isnull().sum() == 0)
            
            if is_high_cardinality and no_missing:
                # Check if strictly alphanumeric
                is_alphanumeric = valid_rows_str.str.match(r'^[a-zA-Z0-9]+$').all()
                
                if is_alphanumeric:
                     # It's high cardinality, no missing, and alphanumeric -> High confidence ID
                     types[col] = '고유 ID'
                     continue
                
                # If not strictly alphanumeric, but name says ID?
                if ('id' in col.lower() or '아이디' in col or 'code' in col.lower()) and avg_len < 30:
                     types[col] = '고유 ID'
                     continue
            
            # 4. Multi-Choice (Comma Separated) vs Open-Ended
            if valid_rows_str.str.contains(',').any():
                # Get all tokens
                all_tokens = valid_rows_str.str.split(',').explode().str.strip()
                unique_tokens = all_tokens.nunique()
                
                # If vocabulary is small relative to rows, it's multi-choice
                if unique_tokens < 100 and avg_len < 100:
                    types[col] = '복수응답 (Comma)'
                    continue

            # 5. Open-Ended Check (Remaining)
            if avg_len > 30: 
                types[col] = '주관식 (Open-ended)'
                continue
                
            # 6. Categorical Check
            if n_unique < len(df) * 0.5:
                types[col] = '범주형'
            else:
                types[col] = '주관식 (Short)' # Fallback for semi-unique short text
    
    return types

def plot_chart(df, x_col, y_col, sort_msg=None):
    """
    Creates a horizontal bar chart using Altair with strict sorting control.
    sort_msg options:
    - 'count_desc': Sort Y by X (Count) descending. (For Categories)
    - 'label_desc': Sort Y by Label descending. (For Numeric 5->1, Boolean True->False)
    """
    import altair as alt
    
    # Base Chart
    base = alt.Chart(df).mark_bar().encode(
        x=alt.X(f"{x_col}:Q", title=None), # Quantitative
        y=alt.Y(
            f"{y_col}:N", # Nominal
            title=None, 
            sort=alt.EncodingSortField(field=x_col, order="descending") if sort_msg == 'count_desc' 
            else alt.SortField(field=y_col, order="descending") # label_desc or default
        ),
        tooltip=[y_col, x_col]
    ).properties(
        height=alt.Step(30) # Fixed height per bar for readability
    ).configure_axis(
        grid=False
    ).configure_view(
        strokeWidth=0
    )
    
    return base
