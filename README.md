# Reselling Scanner UK (starter MVP)

A local Python/Streamlit dashboard for comparing retailer purchase prices with eBay sold comparables and ranking estimated net profit.

## Included
- `app.py` — dashboard and profit calculator
- `data/retailer_products_template.csv` — retailer product import template
- `data/ebay_sold_comps_template.csv` — sold-comps import template
- `requirements.txt` — Python dependencies

## Important data-access limitation
This MVP is deliberately import-first. It does not scrape Argos, B&Q, Screwfix, The Range, Amazon or eBay.

- eBay's public Browse API is for active listings. eBay Developer Support says it does not provide sold listings through Browse; Marketplace Insights sold-data access is restricted.
- eBay's User Agreement restricts automated scraping/data extraction without prior express permission.
- Retailer website terms may also restrict automated extraction. Use approved APIs/feeds, licensed data providers, retailer permission, or manual exports/data entry where allowed.
- For sold comparables, use eBay Seller Hub Product Research / Terapeak and only export or reuse data in ways permitted by eBay's terms. If a suitable licensed sold-data provider is connected later, its API can replace the manual CSV.

## Quick start (Windows / Mac)
1. Install Python 3.11 or newer from https://www.python.org/downloads/
2. Extract this ZIP to a folder.
3. Open Terminal (Mac) or Command Prompt / PowerShell (Windows) in that folder.
4. Run:
   ```bash
   python -m venv .venv
   ```
5. Activate it:
   - Windows PowerShell: `.venv\\Scripts\\Activate.ps1`
   - Mac/Linux: `source .venv/bin/activate`
6. Install packages:
   ```bash
   pip install -r requirements.txt
   ```
7. Start the dashboard:
   ```bash
   streamlit run app.py
   ```
8. It opens in your browser. Upload both CSV templates after filling them.

## CSV format

### Retailer products
Required columns: `retailer`, `product_name`, `match_key`, `buy_price`

Optional: `sku`, `url`, `stock_status`, `category`, `condition`

Use a stable `match_key` for the exact same product across files, preferably GTIN/EAN or manufacturer model number. Avoid matching only on vague product names.

### eBay sold comparables
Required: `match_key`, `sold_price`

Optional: `sold_title`, `sold_date`, `condition`, `shipping_charged`, `source_url`

Enter one sold transaction per row. Use exact model, condition and pack size. A median from at least 3 comparable sales is required by default.

## Profit model
Estimated net profit = median sold item price - buy price - estimated eBay percentage fee - fixed fee - postage - packaging.

The default fee percentage and fixed fee are placeholders and editable in the sidebar. Set them to your actual category/account fees. The model does not include VAT, income/corporation tax, returns, damaged stock, storage, travel, or buyer-paid shipping adjustments. Adjust postage and packaging for each product class before making a purchase decision.

## Planned next integrations
1. Licensed/approved retailer feeds or product-price data source for Argos, B&Q, Screwfix, The Range, Amazon and other retailers.
2. Approved sold-comps data source for eBay; alternatively manual Product Research exports.
3. GTIN/EAN matching and duplicate detection.
4. Scheduled refresh, deal alerts and inventory tracking.
5. Cloud deployment after the data sources and credentials are chosen.

## Security
Never paste API keys or passwords into chat or commit them to source control. Store future credentials in environment variables or Streamlit secrets.
