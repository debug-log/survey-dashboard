import streamlit as st
import pandas as pd
from utils import load_data, filter_dataframe, normalize_boolean, infer_column_types, clean_column_names
from analytics import track_visitor, get_visitor_stats

# Page Config
st.set_page_config(
    page_title="SurveyAnalytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Analytics Tracking ---
track_visitor()
today_count, total_count = get_visitor_stats()

# Title
# Title moved to Sidebar

# Custom CSS for "Premium" Card Look and Right Panel
# Custom CSS for "Premium" Card Look and Right Panel
with open("style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

st.markdown("---")

# Sidebar
with st.sidebar:
    st.title("📊 SurveyAnalytics")
    st.header("📂 데이터 업로드")
    uploaded_file = st.file_uploader("CSV 파일을 업로드해주세요", type=["csv"])
    
    st.markdown("---")
    st.header("변수 리스트")

# Main Logic
if uploaded_file is not None:
    df = load_data(uploaded_file)

    if df is not None:
        # Clean Column Names (Decode HTML entities)
        df = clean_column_names(df)

        # Normalize Booleans
        df = normalize_boolean(df)
        
        # Infer Types
        col_types = infer_column_types(df)

        # Initialize session state for filter visibility
        if 'show_filters' not in st.session_state:
            st.session_state['show_filters'] = True
            
        # --- Sidebar: Variable Cards ---
        with st.sidebar:
            st.markdown('<div style="margin-top: 10px; border: 1px solid #e5e7eb; border-radius: 6px; overflow: hidden;">', unsafe_allow_html=True)
            
            for col_name in df.columns:
                c_type_raw = col_types.get(col_name, "Unknown")
                
                # Map raw type to CSS class and Short Label
                badge_class = "badge-cat" # Default
                short_label = "CAT"
                
                if "ID" in c_type_raw:
                    badge_class = "badge-id"
                    short_label = "ID"
                elif "날짜" in c_type_raw:
                    badge_class = "badge-date"
                    short_label = "DATE"
                elif "Boolean" in c_type_raw:
                    badge_class = "badge-bool"
                    short_label = "BOOL"
                elif "숫자" in c_type_raw:
                    badge_class = "badge-num"
                    short_label = "NUM"
                elif "복수" in c_type_raw:
                    badge_class = "badge-multi"
                    short_label = "MULTI"
                elif "주관식" in c_type_raw:
                    badge_class = "badge-text"
                    short_label = "TEXT"
                
                # Render Row
                st.markdown(f"""
                <div class="variable-row">
                    <span class="variable-name" title="{col_name}">{col_name}</span>
                    <span class="type-badge {badge_class}">{short_label}</span>
                </div>
                """, unsafe_allow_html=True)
                
            st.markdown('</div>', unsafe_allow_html=True)

        # --- Tabs ---
        tab_preview, tab_report = st.tabs(["데이터 미리보기", "보고서"])

        # TAB 1: Data Preview
        with tab_preview:
            st.subheader("데이터 미리보기 (상위 50행)")
            
            # Apply Styling using Pandas Styler
            styled_df = df.head(50).style.set_properties(**{
                'text-align': 'left',
                'white-space': 'nowrap'
            }).set_table_styles([
                dict(selector='th', props=[('background-color', '#F3F4F6'), ('color', '#111827'), ('font-weight', 'bold'), ('text-align', 'center')])
            ])
            
            st.dataframe(styled_df, use_container_width=True)
        
        # TAB 2: Report
        with tab_report:
            # Layout: Main Analysis (Left/Center) vs Filters (Right)
            main_area, filter_col = st.columns([3, 1])
            
            # --- Right Panel: Filters ---
            with filter_col:
                st.subheader("응답 필터")
                # Use the modified filter_dataframe with force_show=True
                filtered_df = filter_dataframe(df, force_show=True)
            
            # --- Main Panel: Analysis ---
            with main_area:
                st.subheader("교차 분석 및 시각화")

                # Selection Area (Standard Variable)
                standard_col = st.selectbox(
                    "분석 기준 변수 (Standard Variable) 선택", 
                    filtered_df.columns, 
                    index=None, 
                    placeholder="선택 시 교차분석 모드로 전환됩니다..."
                )
                
                st.markdown("---")

                # MODE 1: Univariate Analysis (Default)
                if not standard_col:
                    st.info("📌 기준 변수를 선택하지 않으면, 전체 문항에 대한 기본 빈도 분석을 표시합니다.")
                    
                    for col in filtered_df.columns:
                        # Skip ID-like columns for visualization noise reduction
                        if col_types.get(col) == '고유 ID':
                            continue
                            
                        with st.expander(f"📊 {col}", expanded=True):
                            try:
                                # Determine Chart Type
                                if pd.api.types.is_numeric_dtype(filtered_df[col]):
                                    st.bar_chart(filtered_df[col])
                                else:
                                    # Categorical / String / Boolean: Show Count
                                    counts = filtered_df[col].value_counts()
                                    st.bar_chart(counts)
                            except Exception as e:
                                st.warning(f"Could not visualize {col}: {e}")

                # MODE 2: Bivariate Analysis (Crosstab)
                else:
                    st.success(f"📌 **{standard_col}** 변수를 기준으로 교차 분석을 수행합니다.")
                    
                    # Loop through ALL other columns
                    target_cols = [c for c in filtered_df.columns if c != standard_col]
                    
                    for target_col in target_cols:
                        # Skip ID-like columns
                        if col_types.get(target_col) == '고유 ID':
                             continue

                        with st.expander(f"📌 {standard_col} x {target_col}", expanded=True):
                            try:
                                # Create Crosstab
                                crosstab = pd.crosstab(filtered_df[target_col], filtered_df[standard_col], margins=True)
                                
                                # Visualize (Exclude Margins for Chart)
                                chart_data = pd.crosstab(filtered_df[target_col], filtered_df[standard_col])
                                st.bar_chart(chart_data)
                                
                                # Show Data Table
                                st.dataframe(crosstab, use_container_width=True)
                            except Exception as e:
                                st.error(f"Error analyzing {target_col}: {e}")

else:
    # Landing State
    st.info("👈 왼쪽 사이드바에서 CSV 파일을 업로드해주세요.")

# --- Sidebar Footer: Visitor Stats ---
with st.sidebar:
    st.markdown("---")
    st.markdown(
        f"""
        <div style="background-color: #f1f5f9; padding: 10px; border-radius: 6px; text-align: center; font-size: 0.75rem; color: #4b5563; border: 1px solid #e5e7eb;">
            📊 <b>Visitor Analytics</b><br>
            <span style="font-size: 0.85rem;">Today: <b style="color: #2563EB;">{today_count}</b> &nbsp;|&nbsp; Total: <b>{total_count}</b></span>
        </div>
        """,
        unsafe_allow_html=True
    )
