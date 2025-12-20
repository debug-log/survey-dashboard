# Bivariate Analysis Rules (Cross-Tabulation)

Comprehensive rules for generating bivariate analysis reports in SurveyAnalytics.

## 1. Analysis Logic
- **Safe Series Extraction**: Always use `.iloc[:, 0]` when accessing DataFrame columns by name to handle potential duplicate header collisions in user CSVs.
- **Deduplication**: Aggressively deduplicate CSV columns and reset index at load time to prevent alignment errors.
- **Type Casting**: 
    - Always cast categorical and numeric labels to strings (`astype(str)`) before cross-tabulation or reindexing.
    - **CRITICAL**: Ensure `crosstab.columns = crosstab.columns.astype(str)` and `crosstab.index = crosstab.index.astype(str)` before visualizing or reindexing to prevent mapping failures for Boolean and Numeric types.

## 2. Summary Table Layout
- **Transposed Format**: 
    - **Rows**: Categories of the **Group Variable** (Standard Variable).
    - **Columns**: Categories of the **Target Variable**.
- **Sorting**: 
    - **Rows**: Sorted by the total respondent count of each group (Popularity Descending).
    - **Columns**:
        - Numeric (1-5): Ascending (1 to 5).
        - Boolean: Fixed order (True, False).
        - Categorical: Popularity Descending.
- **Cell Format**: `Count (Percentage%)`.
- **Multi-Choice logic**:
    - **Base Population**: Percentages are calculated based on the total number of respondents in the Group, not the total number of selections.
    - **Non-exclusive**: Row totals can exceed 100% due to multiple selections per respondent.
- **Special Columns**:
    - **Numeric Targets**: Append a dedicated **Average** column on the far right.

## 3. Visualization Style
- **100% Normalized Stacked Bar**: All charts must be normalized to 100% width via Altair for direct proportion comparison.
- **Multi-Choice Exclusion**: **Do not display graphs** for multi-choice bivariate reports (Table only).
- **Safe Labels**: Use internal safe names (e.g., `__GroupLabel__`) for axis encoding to avoid Altair issues with special characters in user question text.
- **Colors & Legends**:
    - **Numeric (1-5)**: Red-Gray-Blue Diverging (`#EF4444`, `#FCA5A5`, `#E5E7EB`, `#93C5FD`, `#2563EB`). 3 is central Gray.
    - **Boolean**: High-contrast labels (`#1D4ED8` for True, `#64748B` for False).
    - **Categorical**: Vivid 20-color qualitative palette for maximum distinguishability.
    - **Legends**: Always display legends for stacked bar charts.
- **Formatting**:
    - Tooltips must show Category, Percentage (1-decimal), and count.
