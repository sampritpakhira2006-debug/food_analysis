# Fast-food nutrition analysis

Place `fastfood.csv` beside `analyze_food.py`, then run:

```powershell
python -m pip install -r requirements.txt
python analyze_food.py
```

Or provide paths with `--input` and `--output`. Reports are written to `output`:

- `food_item_rankings.csv`: nutrition-based item ranking.
- `best_item_per_restaurant.csv`: highest-ranked menu item for each restaurant.
- `restaurant_summary.csv`: average nutrition information and relative score per restaurant.
- `top_3_restaurants.csv`: top three by the relative nutrition score.

The score rewards more protein and fiber and fewer calories, sodium, saturated fat, and
trans fat. It is a relative comparison within this dataset, not a medical assessment.
The dataset has no prices or sales records, so affordability and sales analysis are not
available.
