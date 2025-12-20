import pandas as pd
from utils import clean_column_names

df = pd.read_csv("tripholic5_final.csv")
df = clean_column_names(df)

target = "만족도"
matches = [c for c in df.columns if target in c]

print(f"Columns matching '{target}':")
for m in matches:
    print(f"- {m}")
