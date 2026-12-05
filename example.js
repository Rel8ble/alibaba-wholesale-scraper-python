// Runnable Node.js example for the Alibaba Wholesale (Ready to Ship) Scraper on Apify:
// https://apify.com/rel8ble/alibaba-wholesale-scraper
// npm install && APIFY_TOKEN=<YOUR_APIFY_TOKEN> node example.js
import { ApifyClient } from 'apify-client';
import { writeFileSync } from 'node:fs';

const client = new ApifyClient({ token: process.env.APIFY_TOKEN });
const run = await client.actor('rel8ble/alibaba-wholesale-scraper').call({
    keywords: ['yoga mat'],
    maxResultsPerSearch: 100,
    minSoldCount: 50,
    minSupplierOrders: 500,
    uniqueSuppliers: true,
});
const { items } = await client.dataset(run.defaultDatasetId).listItems();

// One row per established supplier -> alibaba_wholesale_suppliers.csv, biggest order history first
const rows = items
    .map((p) => ({ supplier: p.supplierName, country: p.supplierCountryCode, orders: p.supplierOrderCount,
        salesBand: p.supplierGmvText, rating: p.supplierRating, price: p.priceText, moq: p.moqText,
        firstOrderUsd: p.minOrderValue, sold: p.soldCount, dispatchDays: p.dispatchDays, title: p.title, url: p.url }))
    .sort((a, b) => (b.orders ?? 0) - (a.orders ?? 0));

const esc = (v) => `"${String(v ?? '').replace(/"/g, '""')}"`;
const header = Object.keys(rows[0] ?? {});
writeFileSync('alibaba_wholesale_suppliers.csv', [header.join(','), ...rows.map((r) => header.map((h) => esc(r[h])).join(','))].join('\n'));
console.log(`${rows.length} suppliers -> alibaba_wholesale_suppliers.csv`);
