import pandas as pd
from utils import clean_column_names, infer_column_types

df = pd.read_csv("tripholic5_final.csv")
df = clean_column_names(df)

# Identifying the problematic column by partial match again to handle NBSP
col_name = [c for c in df.columns if "전반적인 만족도" in c][0]

print(f"Target Column: '{col_name}'")
print(f"Dtype: {df[col_name].dtype}")
print(f"Unique Values: {df[col_name].unique()}")

# Inference Logic Check
types = infer_column_types(df)
print(f"Inferred Type: {types.get(col_name)}")

# Check why it might not be numeric
# If it is object, let's see why
if df[col_name].dtype == 'object':
    print("Column is Object. Trying to convert to numeric...")
    try:
        pd.to_numeric(df[col_name])
        print("-> Success! It CAN be numeric.")
    except Exception as e:
        print(f"-> Failed: {e}")
