import csv
import json
import os

from apify_client import ApifyClient
from dotenv import load_dotenv

# Load api key from .env
load_dotenv()
apify_api_key = os.getenv("APIFY_API_KEY")

# Initialize the ApifyClient with Apify API token
client = ApifyClient(apify_api_key)

# Prepare the Actor input
with open("config/gmap_reviews_scraper_input.json", "r", encoding="utf-8") as file:
  run_input = json.load(file)

# Run the Actor and wait for it to finish
run = client.actor("compass/Google-Maps-Reviews-Scraper").call(run_input=run_input)

# Save dataset to CSV
dataset_id = run.default_dataset_id
items = list(client.dataset(dataset_id).iterate_items())
if items:
    with open(f"data/raw/apify_dataset_{dataset_id}.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=items[0].keys())
        writer.writeheader()
        writer.writerows(items)
    print(f"Saved {len(items)} rows to apify_dataset_{dataset_id}.csv", flush=True)
else:
    print("Dataset empty, no CSV written", flush=True)

# ponytail: keep single-threaded write + in-memory list; chunked/iterative CSV stream if dataset grows large

print(f"💾 Check your data here: https://console.apify.com/storage/datasets/{run.default_dataset_id}")
