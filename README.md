# Alibaba Wholesale Scraper in Python: Ready to Ship products, MOQ, price tiers and supplier orders to JSON/CSV

A short tutorial for pulling **Alibaba.com Ready to Ship (wholesale) products** into Python or Node.js with the [Alibaba Wholesale Scraper](https://apify.com/rel8ble/alibaba-wholesale-scraper) on Apify: in-stock items with a fixed price, **price tiers, MOQ, minimum order value, units sold, dispatch days, promotions**, and the supplier's **completed orders, sales band, transaction level, country, years and rating**. It works as an unofficial **Alibaba wholesale API** for resellers, dropshippers and sourcing teams.

> Disclosure: I built this actor; it's a paid tool on Apify (**$0.80 per 1,000 products**, no start fee). The code in this repo is MIT-licensed.

## How it works

The actor reads Alibaba's public wholesale pages (`alibaba.com/wholesale/<keyword>.html`) over plain HTTP. No headless browser, no cookies, no Alibaba account. Up to 100 pages (about 4,000 products) per keyword; the prefilled 100-product run finishes in about 9 seconds on Apify.

## Quick start (Python)

```bash
pip install "apify-client>=3"
export APIFY_TOKEN=<YOUR_APIFY_TOKEN>   # Windows: set APIFY_TOKEN=...
```

```python
import os
from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])

run = client.actor("rel8ble/alibaba-wholesale-scraper").call(run_input={
    "keywords": ["phone case", "dog leash"],
    "maxResultsPerSearch": 40,
    "maxMoq": 50,
    "maxMinOrderValue": 200,
    "maxDispatchDays": 7,
})

for p in client.dataset(run.default_dataset_id).iterate_items():
    print(p["priceText"], p["moqText"], p.get("soldCount"), p["supplierName"], p.get("supplierOrderCount"))
```

[`example.py`](example.py) is the runnable version: low-MOQ, fast-dispatch products from suppliers with 100+ orders, sorted by units sold, saved to `alibaba_wholesale.csv`.

## Quick start (Node.js)

```js
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: process.env.APIFY_TOKEN });
const run = await client.actor('rel8ble/alibaba-wholesale-scraper').call({
    keywords: ['yoga mat'], minSoldCount: 50, minSupplierOrders: 500, uniqueSuppliers: true,
});
const { items } = await client.dataset(run.defaultDatasetId).listItems();
console.log(items.length, 'suppliers');
```

[`example.js`](example.js) writes a one-row-per-supplier shortlist to `alibaba_wholesale_suppliers.csv` (`npm install`, then `APIFY_TOKEN=... node example.js`).

## Plain HTTP (curl)

One call runs the actor and returns the rows. Use `format=csv` for a spreadsheet:

```bash
curl -X POST "https://api.apify.com/v2/acts/rel8ble~alibaba-wholesale-scraper/run-sync-get-dataset-items?format=csv" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"keywords":["coffee mug"],"maxResultsPerSearch":40,"onPromotionOnly":true}' \
  -o alibaba_wholesale.csv
```

It also runs with no code from the [Store page](https://apify.com/rel8ble/alibaba-wholesale-scraper), on an Apify schedule, from Make, Zapier or n8n, and from Claude, ChatGPT or Cursor through the Apify MCP server (https://mcp.apify.com).

## Input

| Field | Default | What it does |
|---|---|---|
| `keywords` | `["led strip light", "yoga mat"]` | Product keywords or `alibaba.com/wholesale/...` URLs |
| `maxResultsPerSearch` | 50 | Products per keyword, 0-4000 (0 = all) |
| `maxResults` | 0 | Stop after this many rows in total |
| `supplierCountries` | all | ISO codes or names: `CN`, `VN`, `India` |
| `maxMoq`, `minPrice`, `maxPrice`, `maxMinOrderValue` | - | Price and MOQ filters (USD) |
| `maxDispatchDays`, `minSoldCount`, `minSupplierOrders`, `minRating`, `minSupplierYears` | - | Quality filters |
| `verifiedOnly`, `tradeAssuranceOnly`, `easyReturnOnly`, `onPromotionOnly`, `excludeAds` | `false` | Badge and deal filters |
| `uniqueSuppliers` | `false` | One row per supplier (a supplier shortlist) |
| `dedupeAcrossSearches` | `true` | Never save the same product twice in a run |

Example inputs:

```json
{ "keywords": ["yoga mat"], "minSoldCount": 100, "minSupplierOrders": 500, "minRating": 4.5, "uniqueSuppliers": true }
```

```json
{ "keywords": ["led strip light", "bluetooth speaker"], "onPromotionOnly": true, "maxResultsPerSearch": 200 }
```

## Output sample (real rows, trimmed)

| keyword | title | price | MOQ | min order | sold | dispatch | supplier | supplier orders | sales band |
|---|---|---|---|---|---|---|---|---|---|
| led strip light | USB Smart LED Strip Light for Tv & Gaming RGB... | US $3.43-$4.29 | 2 pieces | $8.58 | 155 | 8 d | Ningbo How-Lighting Co., Ltd. | 2671 | $5,000,000+ |
| led strip light | Led Cob Strip 960leds CRI90 3000lm/m High Bri... | US $5.10-$5.77 | 5 meters | $28.85 | 645 | 15 d | Adled Light Limited | 460 | $350,000+ |
| yoga mat | Wholesale Custom Print logo Curve Arch Oval S... | US $13.90 | 1 piece | $13.9 | 577 | 14 d | Hunan Sanmo Sports Goods Co., Ltd. | 1266 | $600,000+ |
| yoga mat | Custom Eco-Friendly Thick Arch Pill Shape Yog... | US $11.80 | 1 piece | $11.8 | 93 | 5 d | Yiwu Huiyu E-Commerce Firm | 2765 | $1,400,000+ |

[`sample.json`](sample.json) has three full rows (trimmed to 25 of the 70 fields). Main fields:

- **Product**: `productId`, `title`, `url`, `image`, `categoryId`, `productCertifications`, `isAd`
- **Price and MOQ**: `priceMin`, `priceMax`, `priceText`, `priceTiers` (quantity breaks), `promotionPriceMin`, `promotionEndsAt`, `lowestPriceIn180Days`, `moq`, `moqUnit`, `minOrderValue`
- **Ready-to-ship signals**: `soldCount`, `dispatchDays`, `productRating`, `easyReturn`
- **Supplier**: `supplierName`, `supplierCountryCode`, `supplierYears`, `supplierOrderCount`, `supplierGmvText`, `supplierTransactionLevel`, `verifiedSupplier`, `tradeAssurance`, `supplierRating`, `responseRate`, `supplierProductsUrl`

## Use cases

- **Resellers and dropshippers**: in-stock products with a low MOQ, a small first order and a short dispatch time.
- **Proven products**: sort by `soldCount` and `productRating` to see what buyers already order.
- **Supplier vetting**: rank suppliers by completed orders and sales band, not just badges.
- **Deal and price monitoring**: schedule the same keywords and compare `priceMin`, `promotionPriceMin` and `soldCount` between runs.

## Price

**$0.80 per 1,000 products**, pay per result, no start fee. Filtered-out rows, duplicates and failed requests are not charged. Apify's free plan includes $5 of monthly credit (about 6,000 products).

## Limits

- About 4,000 products per keyword (Alibaba's 100-page cap). Use narrower keywords for more.
- Listing-level data: full specs and SKUs need the [Alibaba Product Details Scraper](https://apify.com/rel8ble/alibaba-product-details-scraper).
- Not every field is on every row (units sold on ~75%, product rating on ~40%, promotions on ~16% in the demo run).
- No emails or phone numbers: company-level data plus Alibaba's own profile and contact-form links.

## More scrapers

Other sourcing and e-commerce scrapers by the same author, each with a Python example repo:

- [Alibaba Product Search Scraper](https://apify.com/rel8ble/alibaba-product-search-scraper) ([examples](https://github.com/Rel8ble/alibaba-product-scraper-python))
- [Alibaba Product Details Scraper](https://apify.com/rel8ble/alibaba-product-details-scraper) ([examples](https://github.com/Rel8ble/alibaba-product-details-scraper-python))
- [Alibaba Supplier Store Scraper](https://apify.com/rel8ble/alibaba-supplier-store-scraper) ([examples](https://github.com/Rel8ble/alibaba-supplier-store-scraper-python))
- [Alibaba Supplier Search Scraper](https://apify.com/rel8ble/alibaba-supplier-search-scraper) ([examples](https://github.com/Rel8ble/alibaba-supplier-search-scraper-python))
- [Alibaba Top Ranking Scraper](https://apify.com/rel8ble/alibaba-top-ranking-scraper) ([examples](https://github.com/Rel8ble/alibaba-top-ranking-scraper-python))
- [DHgate Scraper](https://apify.com/rel8ble/dhgate-scraper) ([examples](https://github.com/Rel8ble/dhgate-scraper-python))
- [ImportYeti Scraper](https://apify.com/rel8ble/importyeti-scraper) ([examples](https://github.com/Rel8ble/importyeti-scraper-python))

All 160+ scrapers: [apify.com/rel8ble](https://apify.com/rel8ble) and the [rel8ble catalog](https://github.com/Rel8ble/rel8ble-scrapers-mcp).

## Links

- Actor on the Apify Store: https://apify.com/rel8ble/alibaba-wholesale-scraper
- Apify Python client docs: https://docs.apify.com/api/client/python

## License

MIT
