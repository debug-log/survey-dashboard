---
trigger: always_on
---

# General Rules
- 모든 코드는 Python으로 작성하며, 가독성을 위해 PEP 8 스타일 가이드를 준수한다.
- 함수와 클래스에는 명확한 Docstring을 포함하여 역할을 설명한다.
- 변수명은 직관적이고 의미 있게 짓는다 (예: `df_survey`, `selected_columns`).

# Streamlit Specific Rules
1. **Performance**: 데이터 로딩 및 무거운 연산 함수에는 반드시 `@st.cache_data` 또는 `@st.cache_resource`를 사용하여 리로딩 시 성능 저하를 방지한다.
2. **State Management**: 사용자 인터랙션(필터링 등)이 초기화되지 않도록 필요한 경우 `st.session_state`를 적극 활용한다.
3. **Layout**:
   - 설정 및 입력 관련 위젯은 `st.sidebar`에 배치한다.
   - 메인 화면은 `st.columns`, `st.tabs`, `st.expander`를 사용하여 정보를 구조적으로 배치한다.
4. **Error Handling**:
   - 사용자가 파일을 업로드하지 않았거나, 잘못된 형식의 파일을 올렸을 때 앱이 멈추지 않고 친절한 경고 메시지(`st.warning`, `st.error`)를 표시하도록 `try-except` 블록을 사용한다.

# Data Analysis Rules
- Pandas 사용 시 `inplace=True` 사용을 지양하고, 명시적인 할당을 선호한다.
- 교차 분석 시 `margins=True` 옵션을 고려하여 합계(Total)를 포함할 수 있도록 옵션을 제공한다.
- 시각화는 정적인 `matplotlib`보다는 인터랙티브한 `plotly` 또는 `altair`를 우선 사용한다.