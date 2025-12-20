# 📊 SurveyAnalytics Dashboard

**SurveyAnalytics**는 설문 조사 데이터를 직관적이고 전문적으로 분석할 수 있는 대화형 Streamlit 대시보드입니다. 복잡한 설문 데이터를 자동으로 분류하고, 단일 변수 분석부터 정교한 교차 분석까지 원스톱으로 제공합니다.

---

## 🚀 주요 기능 (Key Features)

### 1. 스마트 데이터 처리
- **자동 시맨틱 타입 추론**: 데이터의 특성을 분석하여 숫자(Likert), 범주형, 복수 응답, 날짜, 고유 ID 등을 자동으로 분류합니다.
- **다이내믹 필터링**: 업로드된 데이터의 모든 컬럼에 대해 실시간 필터링 UI를 생성하여 특정 타겟군을 즉시 분석할 수 있습니다.

### 2. 단일 변수 분석 (Univariate Analysis)
- **변수별 최적 시각화**: 데이터 타입에 맞춰 자동 정렬되는 가로 막대 차트를 제공합니다 (예: 5점 척도 내림차순, 불리언 True 우선 등).
- **주관식 응답 관리**: 텍스트 응답을 한눈에 볼 수 있는 전용 데이터프레임 레이아웃을 지원합니다.

### 3. 고도화된 교차 분석 (Bivariate Analysis)
- **전치된 요약 테이블**: 그룹 변수를 행으로, 응답 카테고리를 열로 구성하여 높은 가독성을 제공합니다.
- **100% 누적 누적 막대 그래프**: 그룹 간의 비중 차이를 직관적으로 비교할 수 있는 정규화된 차트를 지원합니다.
- **복수 응답 최적화**: 단순히 전체 선택 기반 비율이 아닌, **응답자 수(Base size)** 기준의 퍼센티지를 계산하여 정확한 데이터 해석을 돕습니다.
- **고대비 컬러 팔레트**: 범주가 많은 경우에도 원활하게 식별할 수 있도록 Vivid 20색 팔레트와 척도별(Red-Blue) 다이버징 스케일을 적용했습니다.

### 4. 전문적인 UI/UX
- **독립 스크롤 레이아웃**: 변수 리스트(좌측)와 분석 리포트(우측)가 각각 독립적으로 스크롤되어 대량의 데이터 분석 시 피로도를 줄여줍니다.
- **반응형 패널**: 사이드바 및 대시보드 탭 구성을 통해 정보를 구조적으로 배치했습니다.

---

## 🛠 기술 스택 (Tech Stack)

- **Language**: Python 3.x
- **Frontend/App**: [Streamlit](https://streamlit.io/)
- **Data Manipulation**: [Pandas](https://pandas.pydata.org/)
- **Visualization**: [Altair](https://altair-viz.github.io/) / [Vega-Lite](https://vega.github.io/vega-lite/)
- **Database**: SQLite3 (방문자 통계 관리용)
- **Design**: Vanilla CSS (style.css)

---

## 📂 프로젝트 구조 (Architecture)

```text
├── app.py              # 메인 애플리케이션 엔트리 포인트 (UI 레이아웃)
├── analysis.py         # 교차 분석(Bivariate) 핵심 로직 및 시각화
├── visuals.py          # 단일 변수(Univariate) 시각화 렌더링
├── utils.py            # 데이터 로딩, 타입 추론, 세정 유틸리티
├── analytics.py        # 방문자 통계 트래킹 로직
├── style.css           # 대시보드 커스텀 스타일링
└── .agent/rules/       # 설문 분석 핵심 비즈니스 로직 가이드
```

---

## 📖 분석 규칙 (Formal Rules)
본 대시보드는 일관된 데이터 해석을 위해 엄격한 분석 규칙을 따릅니다:
- [변수 타입 정의 규칙](.agent/rules/variable_typing.md)
- [단일 변수 시각화 가이드](.agent/rules/univariate_analysis.md)
- [교차 분석 및 테이블 레이아웃 가이드](.agent/rules/bivariate_analysis.md)

---

## 🔧 설치 및 실행 방법

1. **저장소 클론**
   ```bash
   git clone https://github.com/your-repo/survey-dashboard.git
   cd survey-dashboard
   ```

2. **의존성 설치**
   ```bash
   pip install -r requirements.txt
   ```

3. **애플리케이션 실행**
   ```bash
   streamlit run app.py
   ```

---
Developed with 💙 using Antigravity AI.
