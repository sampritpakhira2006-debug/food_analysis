"""Rank food items and restaurants using nutrition information in a CSV."""

import argparse
from pathlib import Path

import pandas as pd


METRICS = {
    "calories": "lower",
    "sodium": "lower",
    "sat_fat": "lower",
    "trans_fat": "lower",
    "protein": "higher",
    "fiber": "higher",
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("fastfood.csv"))
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("output"))
    args = parser.parse_args()

    if not args.input.exists():
        raise FileNotFoundError(f"Dataset not found: {args.input}")
    data = pd.read_csv(args.input)
    required = {"restaurant", "item", *METRICS}
    missing = required.difference(data.columns)
    if missing:
        raise ValueError(f"{args.input.name} is missing columns: {', '.join(sorted(missing))}")

    args.output.mkdir(parents=True, exist_ok=True)
    data["restaurant"] = data["restaurant"].fillna("").astype(str).str.strip()
    data["item"] = data["item"].fillna("").astype(str).str.strip()
    score_columns = []
    for column, direction in METRICS.items():
        data[column] = pd.to_numeric(data[column], errors="coerce")
        ranks = data[column].rank(pct=True, method="average")
        score_column = f"{column}_score"
        data[score_column] = ranks if direction == "higher" else 1 - ranks
        score_columns.append(score_column)
    data["nutrition_score"] = data[score_columns].mean(axis=1) * 100

    restaurant_stats = (
        data.groupby("restaurant")
        .agg(
            menu_items=("item", "count"),
            average_calories=("calories", "mean"),
            average_sodium=("sodium", "mean"),
            average_saturated_fat=("sat_fat", "mean"),
            average_trans_fat=("trans_fat", "mean"),
            average_protein=("protein", "mean"),
            average_fiber=("fiber", "mean"),
            average_nutrition_score=("nutrition_score", "mean"),
        )
        .reset_index()
        .sort_values("average_nutrition_score", ascending=False)
    )
    restaurant_stats.to_csv(args.output / "restaurant_summary.csv", index=False)
    data.sort_values("nutrition_score", ascending=False).to_csv(
        args.output / "food_item_rankings.csv", index=False
    )
    (
        data.sort_values("nutrition_score", ascending=False)
        .groupby("restaurant", as_index=False)
        .first()[["restaurant", "item", "nutrition_score", "calories", "sodium", "protein"]]
        .to_csv(args.output / "best_item_per_restaurant.csv", index=False)
    )
    restaurant_stats.head(3).to_csv(args.output / "top_3_restaurants.csv", index=False)

    print(f"Food reports saved to: {args.output.resolve()}")
    print("Nutrition scores are relative to this dataset; food prices and sales are not provided.")


if __name__ == "__main__":
    main()
