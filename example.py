"""Find Alibaba Ready-to-Ship (wholesale) products for small test orders with Python,
via the Alibaba Wholesale Scraper on Apify: https://apify.com/rel8ble/alibaba-wholesale-scraper

pip install -r requirements.txt
set APIFY_TOKEN in your environment
python example.py
"""
import csv
import os

from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])

run_input = {
    "keywords": ["phone case", "silicone baking mat"],
    "maxResultsPerSearch": 40,      # you pay per product ($0.80 / 1,000), keep it small while testing
    "maxMoq": 50,                   # low MOQ only
    "maxMinOrderValue": 200,        # smallest possible order costs at most $200
    "maxDispatchDays": 10,          # ships within 10 days
    "minSupplierOrders": 100,       # suppliers with a real order history
}

run = client.actor("rel8ble/alibaba-wholesale-scraper").call(run_input=run_input)
products = list(client.dataset(run["defaultDatasetId"]).iterate_items())

# Proven sellers first: most units sold, then cheapest first order
products.sort(key=lambda p: (-(p.get("soldCount") or 0), p.get("minOrderValue") or 0))
print(f"Got {len(products)} ready-to-ship products")

fields = ["searchKeyword", "title", "priceText", "moq", "moqUnit", "minOrderValue", "soldCount",
          "dispatchDays", "productRating", "supplierName", "supplierCountryCode", "supplierYears",
          "supplierOrderCount", "supplierGmvText", "supplierRating", "url"]
with open("alibaba_wholesale.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
    w.writeheader()
    w.writerows(products)

for p in products[:5]:
    print(f"{p.get('priceText')}  MOQ {p.get('moq')}  sold {p.get('soldCount')}  "
          f"{p.get('dispatchDays')}d  {p.get('supplierName')}  {p['title'][:50]}")
print("Saved alibaba_wholesale.csv")
