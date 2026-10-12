import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

def split_and_evaluate_kfold(
    input_path: str = "data/final-corpus/analysis_units_v2_final.csv",
    output_path: str = "data/final-corpus/analysis_units_v2_kfold.csv",
    n_splits: int = 3,
    random_state: int = 42,
    drop_na_sentiment: bool = True
):
    df = pd.read_csv(input_path)

    if drop_na_sentiment:
        df_target = df.dropna(subset=['sentiment']).copy().reset_index(drop=True)
    else:
        df_target = df.copy()
        df_target['sentiment'] = df_target['sentiment'].fillna('none')

    sgkf = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=random_state)
    df_target['fold'] = -1

    for fold_idx, (_, test_idx) in enumerate(sgkf.split(df_target, df_target['sentiment'], df_target['review_id'])):
        df_target.loc[test_idx, 'fold'] = fold_idx + 1

    # Rekapitulasi per fold
    summary = pd.crosstab(df_target['fold'], df_target['sentiment'], margins=True)
    reviews_per_fold = df_target.groupby('fold')['review_id'].nunique()

    print("=== Distribusi Sentimen per Fold ===")
    print(summary)
    print("\n=== Jumlah Ulasan per Fold ===")
    print(reviews_per_fold)

    # Simpan dataset berlabel fold
    df_target.to_csv(output_path, index=False)
    print(f"\nHasil disimpan ke: {output_path}")

if __name__ == "__main__":
    split_and_evaluate_kfold()
