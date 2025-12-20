# Bivariate Analysis Rules (Cross-Tabulation)

Comprehensive rules for generating bivariate analysis reports in SurveyAnalytics.

## 1. Analysis Logic
- **Safe Series Extraction**: Always use `.iloc[:, 0]` when accessing DataFrame columns by name to handle potential duplicate header collisions in user CSVs.
- **Deduplication**: Aggressively deduplicate CSV columns and reset index at load time to prevent alignment errors.
- **Type Casting**: Always cast categorical and numeric labels to strings (`astype(str)`) before cross-tabulation or reindexing to prevent type-mismatch bugs (e.g., `1` vs `'1'`).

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
- **Cell Format**: `Count (Percentage%)`, e.g., `123 (45.3%)`.
- **Special Columns**:
    - **Numeric Targets**: Append a dedicated **Average** column on the far right.
- **Width Control**: Match Streamlit's `column_config` to keep the "Group" column name compact and response columns equal.

## 3. Visualization Style
- **100% Normalized Stacked Bar**: All charts must be normalized to 100% width via Altair for direct proportion comparison.
- **Safe Labels**: Use internal safe names (e.g., `__GroupLabel__`) for axis encoding to avoid Altair issues with special characters in user question text.
- **Sorting**: Match the table's row order (Group Popularity Descending).
- **Colors**:
    - **Numeric (1-5)**: Diverging Red-Blue scale (`#EF4444` for 1 -> `#2563EB` for 5).
    - **Boolean**: Fixed colors (`#2563EB` for True, `#94A3B8` for False).
    - **Categorical**: Premium 20-color palette starting with Brand colors (#2563EB, #4F46E5, #06B6D4) followed by high-contrast qualitative colors (Amber, Emerald, Pink, etc.).
    - **Branding**: Legend hidden for cleaner horizontal flow.
- **Formatting**:
    - Tooltips must show Category, Percentage (1-decimal), and count.
