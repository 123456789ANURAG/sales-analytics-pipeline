"""
etl_pipeline.py
End-to-end ETL: Extract → Validate → Transform → Load (SQLite)
Run manually or schedule via scheduler.py
"""

import os
import sqlite3
import logging
import pandas as pd
from datetime import datetime

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("etl.log"),
    ],
)
log = logging.getLogger(__name__)

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
RAW_DIR      = os.path.join(BASE_DIR, "../data/raw")
PROCESSED_DIR= os.path.join(BASE_DIR, "../data/processed")
DB_PATH      = os.path.join(BASE_DIR, "../data/sales.db")


# ══════════════════════════════════════════════════════════════════════════════
# EXTRACT
# ══════════════════════════════════════════════════════════════════════════════
def extract(filename: str) -> pd.DataFrame:
    path = os.path.join(RAW_DIR, filename)
    log.info(f"Extracting {path}")
    df = pd.read_csv(path)
    log.info(f"  → {len(df):,} rows, {len(df.columns)} columns")
    return df


# ══════════════════════════════════════════════════════════════════════════════
# VALIDATE
# ══════════════════════════════════════════════════════════════════════════════
class ValidationReport:
    def __init__(self, table: str):
        self.table   = table
        self.issues  = []
        self.passed  = 0

    def flag(self, rule: str, n: int):
        if n > 0:
            self.issues.append({"rule": rule, "rows_affected": n})
            log.warning(f"  [FAIL] {rule}: {n} row(s)")
        else:
            self.passed += 1
            log.info(f"  [PASS] {rule}")

    def summary(self):
        total = self.passed + len(self.issues)
        log.info(f"  Validation: {self.passed}/{total} checks passed for {self.table}")
        return self.issues


def validate_orders(df: pd.DataFrame) -> ValidationReport:
    report = ValidationReport("orders")
    report.flag("Null order_id",    df["order_id"].isna().sum())
    report.flag("Null customer_id", df["customer_id"].isna().sum())
    report.flag("ship_date < order_date",
                (pd.to_datetime(df["ship_date"]) < pd.to_datetime(df["order_date"])).sum())
    report.flag("Duplicate order_id", df.duplicated("order_id").sum())
    report.summary()
    return report


def validate_order_items(df: pd.DataFrame) -> ValidationReport:
    report = ValidationReport("order_items")
    report.flag("Null order_id",   df["order_id"].isna().sum())
    report.flag("Null product_id", df["product_id"].isna().sum())
    report.flag("Negative quantity", (df["quantity"] <= 0).sum())
    report.flag("Discount > 1",   (df["discount"] > 1).sum())
    report.flag("Negative revenue", (df["revenue"] < 0).sum())
    report.summary()
    return report


def validate_customers(df: pd.DataFrame) -> ValidationReport:
    report = ValidationReport("customers")
    report.flag("Null customer_id", df["customer_id"].isna().sum())
    report.flag("Duplicate customer_id", df.duplicated("customer_id").sum())
    report.summary()
    return report


# ══════════════════════════════════════════════════════════════════════════════
# TRANSFORM
# ══════════════════════════════════════════════════════════════════════════════
def transform_orders(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["ship_date"]  = pd.to_datetime(df["ship_date"])
    df["days_to_ship"] = (df["ship_date"] - df["order_date"]).dt.days
    df["order_year"]   = df["order_date"].dt.year
    df["order_month"]  = df["order_date"].dt.month
    df["order_quarter"]= df["order_date"].dt.quarter
    log.info("  Derived: days_to_ship, year/month/quarter columns")
    return df


def transform_order_items(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # Remove bad rows (negative qty)
    bad = df["quantity"] <= 0
    if bad.sum():
        log.warning(f"  Dropping {bad.sum()} rows with non-positive quantity")
        df = df[~bad]
    df["profit_margin"] = (df["profit"] / df["revenue"].replace(0, pd.NA)).round(4)
    df["revenue"]  = df["revenue"].round(2)
    df["profit"]   = df["profit"].round(2)
    return df


def build_fact_sales(orders, items, customers, products):
    customers_slim = customers.drop(columns=["region"], errors="ignore")
    fact = (
        items
        .merge(orders,         on="order_id",    how="left")
        .merge(customers_slim, on="customer_id", how="left")
        .merge(products,       on="product_id",  how="left")
    )
    fact["load_timestamp"] = datetime.now().isoformat()
    log.info(f"  Fact table rows: {len(fact):,}")
    return fact


# ══════════════════════════════════════════════════════════════════════════════
# LOAD
# ══════════════════════════════════════════════════════════════════════════════
def load_to_sqlite(df: pd.DataFrame, table: str, db_path: str,
                   if_exists: str = "replace"):
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    df.to_sql(table, conn, if_exists=if_exists, index=False)
    conn.close()
    log.info(f"  Loaded {len(df):,} rows → {table} ({db_path})")


def save_processed_csv(df: pd.DataFrame, filename: str):
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    path = os.path.join(PROCESSED_DIR, filename)
    df.to_csv(path, index=False)
    log.info(f"  Saved processed CSV → {path}")


# ══════════════════════════════════════════════════════════════════════════════
# ORCHESTRATOR
# ══════════════════════════════════════════════════════════════════════════════
def run_pipeline():
    log.info("=" * 60)
    log.info("SALES ETL PIPELINE STARTED")
    log.info("=" * 60)

    # ── Extract ────────────────────────────────────────────────
    orders_raw    = extract("orders.csv")
    items_raw     = extract("order_items.csv")
    customers_raw = extract("customers.csv")
    products_raw  = extract("products.csv")

    # ── Validate ───────────────────────────────────────────────
    log.info("\n── Validation ─────────────────────────────────────────")
    validate_orders(orders_raw)
    validate_order_items(items_raw)
    validate_customers(customers_raw)

    # ── Transform ──────────────────────────────────────────────
    log.info("\n── Transformation ─────────────────────────────────────")
    orders_clean  = transform_orders(orders_raw)
    items_clean   = transform_order_items(items_raw)
    customers_clean = customers_raw.copy()
    products_clean  = products_raw.copy()

    fact_sales = build_fact_sales(
        orders_clean, items_clean, customers_clean, products_clean
    )

    # ── Save processed CSVs ────────────────────────────────────
    save_processed_csv(orders_clean,    "orders_clean.csv")
    save_processed_csv(items_clean,     "order_items_clean.csv")
    save_processed_csv(customers_clean, "customers_clean.csv")
    save_processed_csv(products_clean,  "products_clean.csv")
    save_processed_csv(fact_sales,      "fact_sales.csv")

    # ── Load to SQLite ─────────────────────────────────────────
    log.info("\n── Load ────────────────────────────────────────────────")
    load_to_sqlite(orders_clean,    "dim_orders",    DB_PATH)
    load_to_sqlite(items_clean,     "dim_order_items", DB_PATH)
    load_to_sqlite(customers_clean, "dim_customers", DB_PATH)
    load_to_sqlite(products_clean,  "dim_products",  DB_PATH)
    load_to_sqlite(fact_sales,      "fact_sales",    DB_PATH)

    log.info("\n✅  Pipeline completed successfully!")
    log.info("=" * 60)


if __name__ == "__main__":
    run_pipeline()
