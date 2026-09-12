import json
import os
import sys

from apify_client import ApifyClient
from dotenv import load_dotenv

# Load api key from .env
try:
    load_dotenv()
    apify_api_key = os.getenv("APIFY_API_KEY")
except Exception as e:
    print("Failed to get API key from `.env`:\n", e)

# sys.exit(0)

# Initialize the ApifyClient with Apify API token
client = ApifyClient("apify_api_key")

# Prepare the Actor input
with open("gmap_reviews_scraper_input.json", "r", encoding="utf-8") as file:
    run_input = json.load(file)


# Run the Actor and wait for it to finish
run = client.actor("compass/Google-Maps-Reviews-Scraper").call(run_input=run_input)

# Fetch and print Actor results from the run's dataset (if there are any)
print(
    f"💾 Check your data here: https://console.apify.com/storage/datasets/{run.default_dataset_id}"
)
for item in client.dataset(run.default_dataset_id).iterate_items():
    print(item)

# 📚 Want to learn more 📖? Go to → https://docs.apify.com/api/client/python/docs/quick-start
