import json
import pandas as pd

# dataset to convert
df = pd.read_csv("data/manual-preprocess/sentences_en_deduped.csv")

with open("data/processed/sentences_en_deduped.jsonl", "w", encoding="utf-8") as f:
  for _, row in df.iterrows():
    meta = {col: row[col] for col in df.columns if col != "sentence"}
    f.write(json.dumps({"text": row["sentence"], "meta": meta}, ensure_ascii=False) + "\n")
