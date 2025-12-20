import streamlit as st
import pandas as pd
from utils import load_data, filter_dataframe, normalize_boolean, infer_column_types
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
st.markdown("""
<style>
    /* Global Text Color & Font Size */
    .stApp {
        color: #111827;
        background-color: #F9FAFB;
        font-size: 0.85rem;
    }
    html, body, [class*="css"] {
        font-size: 0.85rem;
    }

    /* Styling for Sidebar "Cards" replaced by Compact List */
    .variable-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 6px 8px;
        border-bottom: 1px solid #f0f0f0;
        font-size: 0.8rem;
        color: #374151;
        background-color: white;
    }
    .variable-row:hover {
        background-color: #f9fafb;
    }
    .variable-name {
        font-weight: 500;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        margin-right: 8px;
        flex-grow: 1;
    }
    .type-badge {
        font-size: 0.65rem;
        padding: 2px 6px;
        border-radius: 999px;
        text-transform: uppercase;
        font-weight: 600;
        white-space: nowrap;
        flex-shrink: 0;
    }
    
    /* Type Badge Colors */
    .badge-id { background-color: #F3F4F6; color: #4B5563; }
    .badge-date { background-color: #FEF3C7; color: #D97706; }
    .badge-bool { background-color: #D1FAE5; color: #059669; }
    .badge-num { background-color: #DBEAFE; color: #2563EB; }
    .badge-multi { background-color: #E0E7FF; color: #4F46E5; }
    .badge-text { background-color: #FCE7F3; color: #DB2777; }
    .badge-cat { background-color: #F1F5F9; color: #475569; }

    div[data-testid="stSidebar"] div[data-testid="stInfo"] {
         display: none; /* Hide old cards if any remain */
    }
    /* ... (rest of CSS) */

    
    /* Clean up the main header */
    .block-container {
        padding-top: 2rem;
    }

    /* 
       Main Layout Structure (Independent Scroll)
       Targeting the 2nd Horizontal Block (Main Content)
    */
    
    /* Center Column (Analysis) - Scrollable */
    div[data-testid="stHorizontalBlock"]:nth-of-type(2) > div[data-testid="column"]:nth-of-type(1) {
        height: calc(100vh - 100px); /* Adjust based on header height */
        overflow-y: auto;
        overflow-x: hidden;
        padding-right: 1rem; /* Space for scrollbar */
    }

    /* Right Panel (Filters) - Fixed, No Scroll */
    div[data-testid="stHorizontalBlock"]:nth-of-type(2) > div[data-testid="column"]:nth-of-type(2) {
        background-color: #FFFFFF; /* Card Background */
        border-left: 1px solid #e0e0e0;
        padding: 1.5rem;
        border-radius: 10px 0 0 10px;
        
        height: calc(100vh - 100px);
        overflow-y: hidden; /* Explicitly disable scrolling */
    }

    /* Buttons - Primary Color */
    div.stButton > button {
        background-color: #2563EB;
        color: white;
        border: none;
    }
    div.stButton > button:hover {
        background-color: #4F46E5; /* Secondary Violet on Hover */
        color: white;
    }
</style>
""", unsafe_allow_html=True)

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
    # Load Data
    df = load_data(uploaded_file)

    if df is not None:
        # Normalize Booleans
        df = normalize_boolean(df)
        
        # Infer Types
        col_types = infer_column_types(df)

        # Initialize session state for filter visibility
        if 'show_filters' not in st.session_state:
            st.session_state['show_filters'] = True

        # Toggle Button (placed at the top right of the main area or top of app)
        # Using columns to place it nicely
        t_col1, t_col2 = st.columns([8, 1])
        with t_col2:
            if st.button("필터 " + ("접기" if st.session_state['show_filters'] else "펼치기")):
                st.session_state['show_filters'] = not st.session_state['show_filters']
                st.rerun()

        # Dynamic Layout
        if st.session_state['show_filters']:
            main_col, filter_col = st.columns([3, 1])
        else:
            main_col = st.columns([1])[0]
            filter_col = None

        # --- Right Panel: Filters ---
        if st.session_state['show_filters'] and filter_col:
            with filter_col:
                st.subheader("응답 필터")
                # Use the modified filter_dataframe with force_show=True
                filtered_df = filter_dataframe(df, force_show=True)
        else:
            filtered_df = df
            if not st.session_state['show_filters']:
                st.toast("필터 패널이 숨겨져 있습니다. 전체 데이터를 표시합니다.", icon="ℹ️")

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

        # --- Main Panel: Analysis ---
        with main_col:
            st.subheader("교차 분석 및 시각화")

            # Selection Area (Standard Variable only)
            standard_col = st.selectbox(
                "분석 기준 변수 (Standard Variable) 선택", 
                filtered_df.columns, 
                index=None, 
                placeholder="변수를 선택해주세요..."
            )

            if standard_col:
                st.markdown("---")
                st.warning(f"⚠️ **{standard_col}** 변수를 기준으로 모든 컬럼과의 교차표를 생성합니다. 데이터 양에 따라 시간이 소요될 수 있습니다.")
                
                # Loop through ALL other columns
                target_cols = [c for c in filtered_df.columns if c != standard_col]
                
                for target_col in target_cols:
                    with st.expander(f"📌 {standard_col} x {target_col}", expanded=True):
                        try:
                            # Create Crosstab
                            crosstab = pd.crosstab(filtered_df[target_col], filtered_df[standard_col], margins=True)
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
