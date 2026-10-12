import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold


def evaluate_split(df: pd.DataFrame, test_indices_by_fold: list[np.ndarray], aspects: list[str]):
    """
    Evaluates whether a split satisfies acceptance criteria:
    - Each fold has >= 3 negative instances
    - Each fold has >= 3 neutral instances
    - Each fold has >= 1 instance of every aspect category
    """
    reasons = []
    fold_summaries = []
    total_aspect_var = 0.0
    total_sent_var = 0.0

    for fold_idx, test_idx in enumerate(test_indices_by_fold):
        fold_num = fold_idx + 1
        fold_df = df.iloc[test_idx]

        sent_counts = fold_df["sentiment"].value_counts().to_dict()
        neg_count = sent_counts.get("neg", 0)
        neu_count = sent_counts.get("neu", 0)

        if neg_count < 3:
            reasons.append(f"fold_{fold_num}_neg={neg_count}<3")
        if neu_count < 3:
            reasons.append(f"fold_{fold_num}_neu={neu_count}<3")

        asp_counts = fold_df["final_aspect"].value_counts().to_dict()
        for asp in aspects:
            count = asp_counts.get(asp, 0)
            if count < 1:
                reasons.append(f"fold_{fold_num}_missing_{asp}")

        fold_summaries.append({
            "fold": fold_num,
            "units": len(fold_df),
            "reviews": fold_df["review_id"].nunique(),
            "sentiments": sent_counts,
            "aspects": asp_counts,
        })

    is_valid = len(reasons) == 0

    # Calculate balance score (variance across folds for each sentiment and aspect)
    # Lower variance means more uniform distribution across folds
    for sent in ["pos", "neg", "neu", "none"]:
        counts = [f["sentiments"].get(sent, 0) for f in fold_summaries]
        total_sent_var += float(np.var(counts))

    for asp in aspects:
        counts = [f["aspects"].get(asp, 0) for f in fold_summaries]
        total_aspect_var += float(np.var(counts))

    balance_score = total_sent_var + total_aspect_var

    return is_valid, reasons, fold_summaries, balance_score


def search_valid_seeds(
    df: pd.DataFrame,
    aspects: list[str],
    target_count: int = 5,
    max_search: int = 200,
    n_splits: int = 3,
):
    """
    Sequentially tests seeds starting from 0 until `target_count` valid seeds
    are found or `max_search` is reached.
    Logs all attempts (accepted and rejected).
    """
    logs = []
    accepted_seeds = []

    for seed in range(max_search):
        sgkf = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
        splits = [test_idx for _, test_idx in sgkf.split(df, df["sentiment"], df["review_id"])]

        is_valid, reasons, summaries, score = evaluate_split(df, splits, aspects)

        logs.append({
            "seed": seed,
            "status": "ACCEPTED" if is_valid else "REJECTED",
            "balance_score": round(score, 4) if is_valid else None,
            "reasons": "; ".join(reasons) if reasons else "PASSED",
        })

        if is_valid:
            accepted_seeds.append({
                "seed": seed,
                "score": score,
                "summaries": summaries,
                "splits": splits,
            })
            if len(accepted_seeds) >= target_count:
                break

    log_df = pd.DataFrame(logs)
    return accepted_seeds, log_df


def run_pipeline(
    input_path: str = "data/final-corpus/analysis_units_v2_final.csv",
    output_path: str = "data/final-corpus/analysis_units_v2_kfold.csv",
    log_path: str = "data/final-corpus/seed_search_log.csv",
    target_accepted: int = 5,
    max_search: int = 200,
    n_splits: int = 3,
    none_label: str = "none",
):
    df = pd.read_csv(input_path)
    df_prepared = df.copy()
    df_prepared["sentiment"] = df_prepared["sentiment"].fillna(none_label)

    aspects = sorted(df_prepared["final_aspect"].unique().tolist())

    print(f"Loaded {len(df_prepared)} units, {df_prepared['review_id'].nunique()} reviews.")
    print(f"Categories to calibrate: {aspects}")
    print(f"Searching sequentially for first {target_accepted} valid seeds...\n")

    accepted_seeds, log_df = search_valid_seeds(
        df_prepared, aspects, target_count=target_accepted, max_search=max_search, n_splits=n_splits
    )

    # Save log
    Path(log_path).parent.mkdir(parents=True, exist_ok=True)
    log_df.to_csv(log_path, index=False)
    print(f"Logged {len(log_df)} seed evaluations to: {log_path}")
    print(f"Found {len(accepted_seeds)} passing seeds out of {len(log_df)} tested.")

    if not accepted_seeds:
        raise RuntimeError("No seeds met the acceptance criteria within the search limit.")

    # Rank accepted seeds by balance score (lowest variance)
    ranked = sorted(accepted_seeds, key=lambda x: x["score"])
    best_candidate = ranked[0]
    best_seed = best_candidate["seed"]

    print("\n" + "=" * 60)
    print(f"ACCEPTED SEEDS SUMMARY (Top {len(accepted_seeds)}):")
    for item in accepted_seeds:
        is_best_mark = " (BEST BALANCE)" if item["seed"] == best_seed else ""
        print(f" - Seed {item['seed']:3d} | Balance Score (Variance): {item['score']:.2f}{is_best_mark}")
    print("=" * 60)

    # Apply the best seed
    df_prepared["fold"] = -1
    for fold_idx, test_idx in enumerate(best_candidate["splits"]):
        df_prepared.loc[test_idx, "fold"] = fold_idx + 1

    # Print distribution
    print(f"\nApplying Seed {best_seed} to generate folds:")
    sent_summary = pd.crosstab(df_prepared["fold"], df_prepared["sentiment"], margins=True)
    asp_summary = pd.crosstab(df_prepared["fold"], df_prepared["final_aspect"], margins=True)
    rev_summary = df_prepared.groupby("fold")["review_id"].nunique()

    print("\n--- Distribusi Sentimen per Fold ---")
    print(sent_summary)

    print("\n--- Distribusi Aspek per Fold ---")
    print(asp_summary)

    print("\n--- Jumlah Ulasan per Fold ---")
    print(rev_summary)

    # Save final dataset
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    df_prepared.to_csv(output_path, index=False)
    print(f"\nFinal dataset saved to: {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="StratifiedGroupKFold Seed Calibration")
    parser.add_argument("--input", default="data/final-corpus/analysis_units_v2_final.csv")
    parser.add_argument("--output", default="data/final-corpus/analysis_units_v2_kfold.csv")
    parser.add_argument("--log", default="data/final-corpus/seed_search_log.csv")
    parser.add_argument("--target-seeds", type=int, default=10)
    parser.add_argument("--max-search", type=int, default=200)
    args = parser.parse_args()

    run_pipeline(
        input_path=args.input,
        output_path=args.output,
        log_path=args.log,
        target_accepted=args.target_seeds,
        max_search=args.max_search,
    )
