# Univariate Analysis Rules (Visualization)

Rules for rendering single-variable visualizations in SurveyAnalytics.

## 1. Exclusion Rules
- **Skip ID and Date**: Columns inferred as 'ID' or '날짜' (Date) are skipped to avoid meaningless charts.
- **Selective Rendering**: Only visualizable types (Numeric, Boolean, Multi-Choice, Categorical, Short Text) are rendered in the report.

## 2. Visualization by Type
### Numeric (Likert Scales)
- **Format**: Horizontal Bar Chart.
- **Logic**: 
    - Automatically fill missing scale values (e.g., if no one picked 2, still show 2 with 0%).
    - Always display the **Average** next to the subcategory title.
- **Sort**: High values (e.g., 5) at the top.

### Multi-Choice (Comma-Separated)
- **Format**: Horizontal Bar Chart.
- **Logic**: Split values by comma and explode to count unique occurrences.
- **Sort**: Most frequent item at the top.

### Boolean (Yes/No)
- **Format**: Horizontal Bar Chart.
- **Logic**: No complex splitting needed.
- **Sort**: "True/Yes" at the top.

### Categorical (Single-Choice)
- **Format**: Horizontal Bar Chart.
- **Sort**: Most frequent item at the top.

### Text (Short & Open-Ended)
- **Format**: Data Table.
- **Logic**: Display top rows to give a sense of the raw qualitative data.

## 3. General Style
- **Orientation**: Horizontal bars are preferred for readability of long survey labels.
- **Tooltips**: Include raw count and percentage.
- **Efficiency**: Use `st.bar_chart` for simple univariate plots to maintain high performance.
