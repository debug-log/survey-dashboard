# Variable Type Inference Rules

This document defines the logic used by SurveyAnalytics to automatically infer variable types from raw survey data.

## 1. Boolean (BOOL)
-   **Definition**: Columns representing True/False, Yes/No, or binary flags.
-   **Detection Logic**:
    -   **Explicit Boolean**: Pandas dtype is `bool`.
    -   **Soft Boolean**: Object/String columns where >90% of values match boolean keywords (case-insensitive):
        -   `true`, `false`, `yes`, `no`, `t`, `f`, `y`, `n`.
    -   **Binary Numeric**: Numeric columns containing only {0, 1} AND low cardinality (<= 2).
-   **Handling**: Converted to nullable boolean (`Int64` backend often used for mixed 1/0/NaN).
-   **Visualization**: Horizontal Bar Chart (True > False).

## 2. Numeric (NUM)
-   **Definition**: Quantitative variables (Integers, Floats, Likert Scales).
-   **Detection Logic**:
    -   Pandas `api.types.is_numeric_dtype(series)`.
    -   **Exclusion**: If cardinality is very low (2) and values are 0/1, it may be prioritized as Boolean.
-   **Handling**:
    -   Missing values in Likert scales (e.g. 1-5) are preserved (filled with 0 count) for consistent visualization.
-   **Visualization**: Horizontal Bar Chart (High Value > Low Value) + Average Mean.

## 3. Date (DATE)
-   **Definition**: Timestamp or Date strings.
-   **Detection Logic**:
    -   **Pandas Parse**: Successfully parsed via `pd.to_datetime`.
    -   **Keywords**: Column name contains 'date', 'time', '일시', '시간' (case-insensitive).
-   **Visualization**: Hidden by default (too high cardinality for bar charts).

## 4. Multi-Choice (MULTI)
-   **Definition**: Single column containing multiple answers separated by commas.
-   **Detection Logic**:
    -   **Delimiter**: Contains commas `,`.
    -   **Vocabulary Check**: Splitting by comma results in a concise set of unique tokens (Average tokens per row > 1 but Unique Tokens < Column Length).
-   **Handling**: Exploded into individual rows for counting.
-   **Visualization**: Horizontal Bar Chart (Most Frequent Option Top).

## 5. ID (ID)
-   **Definition**: Unique identifiers (e.g., User ID, Transaction Code).
-   **Detection Logic**:
    -   **Keywords**: Column name contains 'id', 'iso', 'code', '번호'.
    -   **Cardinality**: High uniqueness (>90% unique).
    -   **Format**: Usually short strings, no spaces (checked via regex).
-   **Visualization**: Hidden (No aggregations meaningful).

## 6. Text (TEXT)
-   **Definition**: Open-ended qualitative responses.
-   **Detection Logic**:
    -   **Open-Ended**: High uniqueness (>50% unique) AND long average length (>10 chars) AND contains spaces.
    -   **Short Text**: Semi-unique but short strings not fitting other categories.
-   **Visualization**: Data Table.

## 7. Categorical (CAT)
-   **Definition**: Nominal variables with limited unique values.
-   **Detection Logic**: Follow-through default if no other type matches.
-   **Visualization**: Horizontal Bar Chart (Most Frequent Category Top).
