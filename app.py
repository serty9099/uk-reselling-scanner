import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path

st.set_page_config(page_title="Reselling Scanner UK", page_icon="📦", layout="wide")
st.title("📦 Reselling Scanner UK")
st.caption("Retailer sourcing + eBay sold-comps + estimated net-profit ranking")

DEFAULTS = {
    "ebay_fee_pct": 13.6,
    "payment_fixed_fee": 0.30,
    "postage_cost": 4.50,
    "packaging_cost": 0.50,
    "min_profit": 10.00,
    "min_sales": 3,
}

with st.sidebar:
    st.header("Profit assumptions")
    st.caption("These are editable estimates, not a quote of your actual eBay fees.")
    fee_pct = st.number_input("eBay selling fee (%)", min_value=0.0, max_value=30.0, value=DEFAULTS["ebay_fee_pct"], step=0.1)
    fixed_fee = st.number_input("Fixed fee per sale (£)", min_value=0.0, value=DEFAULTS["payment_fixed_fee"], step=0.05)
    postage = st.number_input("Your postage cost (£)", min_value=0.0, value=DEFAULTS["postage_cost"], step=0.25)
    packaging = st.number_input("Packaging cost (£)", min_value=0.0, value=DEFAULTS["packaging_cost"], step=0.10)
    min_profit = st.number_input("Minimum net profit (£)", min_value=0.0, value=DEFAULTS["min_profit"], step=1.0)
    min_sales = st.number_input("Minimum sold comps", min_value=1, value=DEFAULTS["min_sales"], step=1)

st.markdown("""
**How to use:** upload a retailer product CSV and an eBay sold-comparables CSV.
The app joins them using `match_key`, calculates estimated net profit, and ranks the strongest opportunities.
""")

with st.expander("1. Download the CSV templates"):
    st.write("Use the templates in the downloaded project folder. Keep `match_key` identical for the same product in both files.")
    st.code("retailer_products.csv: retailer,product_name,match_key,sku,url,buy_price,stock_status,category,condition\n"
            "ebay_sold_comps.csv: match_key,sold_title,sold_price,sold_date,condition,shipping_charged,source_url")
    st.info("For sold prices, use eBay Seller Hub Product Research / Terapeak and export or enter the results you are permitted to use. The public eBay Browse API returns active listings, not historical sold listings.")

left, right = st.columns(2)
with left:
    retailer_file = st.file_uploader("Retailer product prices (CSV)", type=["csv"], key="retail")
with right:
    sold_file = st.file_uploader("eBay sold comparables (CSV)", type=["csv"], key="sold")

def read_csv(upload, required, label):
    if upload is None:
        return None
    try:
        df = pd.read_csv(upload)
    except Exception as e:
        st.error(f"Could not read {label}: {e}")
        return None
    missing = [c for c in required if c not in df.columns]
    if missing:
        st.error(f"{label} is missing columns: {', '.join(missing)}")
        return None
    return df

retail_required = ["retailer", "product_name", "match_key", "buy_price"]
sold_required = ["match_key", "sold_price"]
retail = read_csv(retailer_file, retail_required, "Retailer CSV")
sold = read_csv(sold_file, sold_required, "eBay sold CSV")

if retail is not None and sold is not None:
    retail["buy_price"] = pd.to_numeric(retail["buy_price"], errors="coerce")
    sold["sold_price"] = pd.to_numeric(sold["sold_price"], errors="coerce")
    if "shipping_charged" not in sold.columns:
        sold["shipping_charged"] = 0.0
    sold["shipping_charged"] = pd.to_numeric(sold["shipping_charged"], errors="coerce").fillna(0)
    sold = sold.dropna(subset=["match_key", "sold_price"])
    retail = retail.dropna(subset=["match_key", "buy_price"])
    if "sold_date" in sold.columns:
        sold["sold_date"] = pd.to_datetime(sold["sold_date"], errors="coerce", dayfirst=True)

    stats = sold.groupby("match_key").agg(
        median_sold_price=("sold_price", "median"),
        average_sold_price=("sold_price", "mean"),
        sold_count=("sold_price", "count"),
        median_shipping_charged=("shipping_charged", "median"),
    ).reset_index()

    results = retail.merge(stats, on="match_key", how="left")
    results["sold_count"] = results["sold_count"].fillna(0).astype(int)
    results["median_sold_price"] = results["median_sold_price"].fillna(0)
    results["median_shipping_charged"] = results["median_shipping_charged"].fillna(0)
    # Conservative estimate: use median item sold price; shipping charged is excluded from revenue
    # because buyer-paid shipping is intended to offset postage rather than create profit.
    results["ebay_fee_est"] = results["median_sold_price"] * (fee_pct / 100) + fixed_fee
    results["net_profit_est"] = (
        results["median_sold_price"] - results["buy_price"] -
        results["ebay_fee_est"] - postage - packaging
    )
    results["roi_pct"] = np.where(results["buy_price"] > 0, results["net_profit_est"] / results["buy_price"] * 100, np.nan)
    results["meets_profit"] = results["net_profit_est"] >= min_profit
    results["enough_comps"] = results["sold_count"] >= min_sales
    results["qualified"] = results["meets_profit"] & results["enough_comps"]
    results = results.sort_values(["qualified", "net_profit_est", "sold_count"], ascending=[False, False, False])

    qualified = results[results["qualified"]]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Products analysed", f"{len(results):,}")
    c2.metric("Potential deals", f"{len(qualified):,}")
    c3.metric("Best estimated profit", f"£{results['net_profit_est'].max():,.2f}" if len(results) else "—")
    c4.metric("Median estimated profit", f"£{results['net_profit_est'].median():,.2f}" if len(results) else "—")

    st.subheader("Ranked opportunities")
    retailer_filter = ["All"] + sorted(results["retailer"].dropna().astype(str).unique().tolist()) if "retailer" in results else ["All"]
    selected = st.selectbox("Retailer filter", retailer_filter)
    view = results if selected == "All" else results[results["retailer"] == selected]
    show_cols = [c for c in [
        "retailer", "product_name", "buy_price", "median_sold_price", "sold_count",
        "ebay_fee_est", "net_profit_est", "roi_pct", "stock_status", "url", "qualified"
    ] if c in view.columns]
    st.dataframe(
        view[show_cols].style.format({
            "buy_price": "£{:.2f}", "median_sold_price": "£{:.2f}",
            "ebay_fee_est": "£{:.2f}", "net_profit_est": "£{:.2f}", "roi_pct": "{:.1f}%"
        }, na_rep="—"),
        use_container_width=True, hide_index=True
    )
    st.download_button("Download ranked results CSV", results.to_csv(index=False).encode("utf-8"), "ranked_reselling_opportunities.csv", "text/csv")

    st.subheader("Profit by retailer")
    if "retailer" in results.columns:
        chart = results.groupby("retailer")["net_profit_est"].max().sort_values(ascending=False)
        st.bar_chart(chart)
    st.subheader("Review before buying")
    st.warning("A product is only a lead, not a guaranteed sale. Check exact model/GTIN, condition, pack size, sold dates, seller competition, returns, collection/delivery, and category-specific fees before purchasing.")
    st.caption("This version does not automatically scrape retailer sites or eBay. It analyses permitted exports and CSV data you provide.")
elif retailer is not None or sold is not None:
    st.info("Upload both CSV files to generate the ranked dashboard.")
else:
    st.info("Upload the two CSV files to start. Example CSVs are included in the project ZIP.")
