import pandas as pd
from utils import infer_column_types, clean_column_names, normalize_boolean

print("Loading data...")
df = pd.read_csv("tripholic5_final.csv")
df = clean_column_names(df)
df = normalize_boolean(df)

col1 = "트립홀릭 시즌5 활동에 대한 전반적인 만족도를 알려주세요."
col2 = "서비스(App, Web)를 사용하기 쉽다"

cols = [col1, col2]
col_types = infer_column_types(df)

for c in cols:
    print(f"\n--- Analysis of '{c}' ---")
    if c not in df.columns:
        print("  [ERROR] Column not found!")
        continue
        
    ctype = col_types.get(c, "Unknown")
    dtype = df[c].dtype
    print(f"  Inferred Type: {ctype}")
    print(f"  Pandas Dtype: {dtype}")
    print(f"  Unique Values ({df[c].nunique()}): {df[c].unique()}")
    
    # Check if Numeric
    if pd.api.types.is_numeric_dtype(df[c]):
        print("  -> Is Numeric")
    else:
        print(" -> Is Not Numeric")

