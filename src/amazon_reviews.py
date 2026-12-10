"""
Gathers user reviews from the Amazon Reviews dataset.

Usage: ``python3 amazon_reviews.py``
"""

import pandas as pd
from env import *
from pathlib import Path

REVIEWS_CATEGORY = os.getenv("REVIEWS_CATEGORY")
if REVIEWS_CATEGORY is None:
    print("Reviews category not specified in .env")
    exit(1)

if __name__ == '__main__':
    # Reviews
    reviews_df_columns = [
        "rating", "title", "text", "parent_asin", "user_id", "timestamp", "helpful_vote",
    ]
    reviews_input_path = Path(INPUT_FOLDER, f"{REVIEWS_CATEGORY}.jsonl")
    reviews_df = pd.read_json(reviews_input_path, lines=True, encoding='utf-8')[reviews_df_columns]

    clean_line_breaks = lambda ln: ln.replace("<br />", "<br>")
    reviews_df['text'] = reviews_df['text'].apply(clean_line_breaks)

    output_path = Path(OUTPUT_FOLDER, f"reviews_{REVIEWS_CATEGORY}.csv")
    print(f"Saved reviews list to {output_path}")
    reviews_df.to_csv(output_path, index=False)

    # Items
    items_df_columns = [
        "title", "average_rating", "rating_number", "features", "price", "parent_asin",
    ]
    items_input_path = Path(INPUT_FOLDER, f"meta_{REVIEWS_CATEGORY}.jsonl")
    items_df = pd.read_json(items_input_path, lines=True, encoding='utf-8')[items_df_columns]

    clean_features = lambda lns: "<br>".join(lns)
    items_df['features'] = items_df['features'].apply(clean_features)

    output_path = Path(OUTPUT_FOLDER, f"items_{REVIEWS_CATEGORY}.csv")
    print(f"Saved items list to {output_path}")
    items_df.to_csv(output_path, index=False)

