"""
ETL Pipeline — Olist E-Commerce Dataset
========================================
Lee los CSVs de Olist, los limpia, transforma
y los carga a MySQL con tipos de columna correctos e índices.

Configurado para:
    Host     : localhost
    Puerto   : 3306
    Usuario  : root
    Schema   : ecommerce_analytics
    CSV path : C:/Users/HP/Downloads/Proyecto1
"""

import os
import pandas as pd
import numpy as np
import mysql.connector
from sqlalchemy import create_engine, text
from datetime import datetime


# ──────────────────────────────────────────────
# CONFIGURACIÓN
# ──────────────────────────────────────────────
DB_CONFIG = {
    "host"    : "localhost",
    "port"    : 3306,
    "user"    : "root",
    "password": "Spqr753/",
    "schema"  : "ecommerce_analytics",
}

DATA_PATH = r"C:\Users\HP\Downloads\Proyecto1"

RAW_FILES = {
    "orders"     : "olist_orders_dataset.csv",
    "customers"  : "olist_customers_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "payments"   : "olist_order_payments_dataset.csv",
    "reviews"    : "olist_order_reviews_dataset.csv",
    "products"   : "olist_products_dataset.csv",
    "sellers"    : "olist_sellers_dataset.csv",
    "geo"        : "olist_geolocation_dataset.csv",
    "categories" : "product_category_name_translation.csv",
}


# ──────────────────────────────────────────────
# UTILIDADES
# ──────────────────────────────────────────────
def log(msg: str):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


def crear_schema_si_no_existe():
    conn = mysql.connector.connect(
        host     = DB_CONFIG["host"],
        port     = DB_CONFIG["port"],
        user     = DB_CONFIG["user"],
        password = DB_CONFIG["password"],
    )
    cursor = conn.cursor()
    cursor.execute(
        f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['schema']} "
        f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
    )
    conn.commit()
    cursor.close()
    conn.close()
    log(f"Schema '{DB_CONFIG['schema']}' listo.")


def get_engine():
    user     = DB_CONFIG["user"]
    password = DB_CONFIG["password"]
    host     = DB_CONFIG["host"]
    port     = DB_CONFIG["port"]
    schema   = DB_CONFIG["schema"]
    url = f"mysql+mysqlconnector://{user}:{password}@{host}:{port}/{schema}"
    return create_engine(url)


def load_csv(name: str) -> pd.DataFrame:
    full_path = os.path.join(DATA_PATH, RAW_FILES[name])
    df = pd.read_csv(full_path)
    log(f"  Cargado '{name}': {len(df):,} filas — {df.shape[1]} columnas")
    return df


# ──────────────────────────────────────────────
# CREAR TABLAS CON TIPOS CORRECTOS E ÍNDICES
# ──────────────────────────────────────────────
def crear_tablas_con_tipos(engine):
    """Elimina y recrea las tablas principales con VARCHAR e índices."""

    ddl = {
        "fact_orders": """
            CREATE TABLE fact_orders (
                order_id                      VARCHAR(50),
                customer_id                   VARCHAR(50),
                order_status                  VARCHAR(30),
                order_purchase_timestamp      VARCHAR(30),
                order_approved_at             VARCHAR(30),
                order_delivered_carrier_date  VARCHAR(30),
                order_delivered_customer_date VARCHAR(30),
                order_estimated_delivery_date VARCHAR(30),
                purchase_year                 INT,
                purchase_month                INT,
                purchase_dow                  VARCHAR(15),
                delivery_days_actual          DOUBLE,
                delivery_days_estimated       DOUBLE,
                delivered_on_time             TINYINT,
                total_items                   BIGINT,
                total_revenue                 DOUBLE,
                avg_price                     DOUBLE,
                total_freight                 DOUBLE,
                total_payment                 DOUBLE,
                payment_installments          BIGINT,
                payment_type                  VARCHAR(30),
                review_score                  DOUBLE,
                customer_state                VARCHAR(10),
                customer_city                 VARCHAR(100),
                main_category                 VARCHAR(100),
                INDEX idx_order_id   (order_id),
                INDEX idx_customer_id(customer_id),
                INDEX idx_status     (order_status)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """,
        "dim_customers": """
            CREATE TABLE dim_customers (
                customer_id              VARCHAR(50),
                customer_unique_id       VARCHAR(50),
                customer_zip_code_prefix BIGINT,
                customer_city            VARCHAR(100),
                customer_state           VARCHAR(10),
                INDEX idx_customer_id(customer_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """,
        "dim_products": """
            CREATE TABLE dim_products (
                product_id                 VARCHAR(50),
                product_name_lenght        DOUBLE,
                product_description_lenght DOUBLE,
                product_photos_qty         DOUBLE,
                product_weight_g           DOUBLE,
                product_length_cm          DOUBLE,
                product_height_cm          DOUBLE,
                product_width_cm           DOUBLE,
                category_en                VARCHAR(100),
                INDEX idx_product_id(product_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """,
        "dim_sellers": """
            CREATE TABLE dim_sellers (
                seller_id              VARCHAR(50),
                seller_zip_code_prefix BIGINT,
                seller_city            VARCHAR(100),
                seller_state           VARCHAR(10),
                INDEX idx_seller_id(seller_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """,
        "dim_geo": """
            CREATE TABLE dim_geo (
                geolocation_zip_code_prefix BIGINT,
                geolocation_lat             DOUBLE,
                geolocation_lng             DOUBLE,
                geolocation_city            VARCHAR(100),
                geolocation_state           VARCHAR(10)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """,
        "stg_order_items": """
            CREATE TABLE stg_order_items (
                order_id            VARCHAR(50),
                order_item_id       BIGINT,
                product_id          VARCHAR(50),
                seller_id           VARCHAR(50),
                shipping_limit_date VARCHAR(30),
                price               DOUBLE,
                freight_value       DOUBLE,
                revenue             DOUBLE,
                INDEX idx_order_id  (order_id),
                INDEX idx_seller_id (seller_id),
                INDEX idx_product_id(product_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """,
        "stg_reviews": """
            CREATE TABLE stg_reviews (
                review_id               VARCHAR(50),
                order_id                VARCHAR(50),
                review_score            BIGINT,
                review_comment_title    VARCHAR(200),
                review_comment_message  VARCHAR(500),
                review_creation_date    VARCHAR(30),
                review_answer_timestamp VARCHAR(30),
                INDEX idx_order_id(order_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """,
        "stg_payments": """
            CREATE TABLE stg_payments (
                order_id             VARCHAR(50),
                total_payment        DOUBLE,
                payment_installments BIGINT,
                payment_type         VARCHAR(30),
                INDEX idx_order_id(order_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """,
    }

    with engine.connect() as conn:
        for tabla, sql_create in ddl.items():
            conn.execute(text(f"DROP TABLE IF EXISTS {tabla};"))
            conn.execute(text(sql_create))
            conn.commit()
            log(f"  → Tabla '{tabla}' creada con tipos correctos e índices")


# ──────────────────────────────────────────────
# LIMPIEZA Y TRANSFORMACIÓN
# ──────────────────────────────────────────────
def clean_orders(df: pd.DataFrame) -> pd.DataFrame:
    date_cols = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for col in date_cols:
        df[col] = pd.to_datetime(df[col], errors="coerce")

    df = df.dropna(subset=["order_purchase_timestamp"])

    df["purchase_year"]  = df["order_purchase_timestamp"].dt.year
    df["purchase_month"] = df["order_purchase_timestamp"].dt.month
    df["purchase_dow"]   = df["order_purchase_timestamp"].dt.day_name()

    df["delivery_days_actual"] = (
        df["order_delivered_customer_date"] - df["order_purchase_timestamp"]
    ).dt.days

    df["delivery_days_estimated"] = (
        df["order_estimated_delivery_date"] - df["order_purchase_timestamp"]
    ).dt.days

    df["delivered_on_time"] = (
        df["delivery_days_actual"] <= df["delivery_days_estimated"]
    ).astype("Int64")

    for col in date_cols:
        df[col] = df[col].astype(str).replace("NaT", None)

    log(f"  → Orders limpias: {len(df):,} filas")
    return df


def clean_order_items(df: pd.DataFrame) -> pd.DataFrame:
    df = df[df["price"] > 0]
    df = df[df["freight_value"] >= 0]
    df["revenue"] = df["price"] + df["freight_value"]
    log(f"  → Order items limpios: {len(df):,} filas")
    return df


def clean_products(df: pd.DataFrame, categories: pd.DataFrame) -> pd.DataFrame:
    df = df.merge(categories, on="product_category_name", how="left")
    df["category_en"] = df["product_category_name_english"].fillna("unknown")
    df = df.drop(columns=["product_category_name", "product_category_name_english"])

    for col in ["product_weight_g", "product_length_cm",
                "product_height_cm", "product_width_cm"]:
        df[col] = df[col].fillna(df[col].median())

    log(f"  → Products limpios: {len(df):,} filas")
    return df


def clean_reviews(df: pd.DataFrame) -> pd.DataFrame:
    df = df.dropna(subset=["order_id"])
    df["review_creation_date"] = pd.to_datetime(df["review_creation_date"], errors="coerce")
    df = df.sort_values("review_creation_date").drop_duplicates(subset="order_id", keep="last")
    df["review_creation_date"] = df["review_creation_date"].astype(str).replace("NaT", None)
    df["review_comment_message"] = df["review_comment_message"].astype(str).str[:500]
    df["review_comment_title"]   = df["review_comment_title"].astype(str).str[:200]
    log(f"  → Reviews limpias: {len(df):,} filas")
    return df


def clean_payments(df: pd.DataFrame) -> pd.DataFrame:
    df = df.dropna(subset=["order_id"])
    agg = df.groupby("order_id").agg(
        total_payment        = ("payment_value", "sum"),
        payment_installments = ("payment_installments", "max"),
        payment_type         = ("payment_type", lambda x: x.mode()[0]),
    ).reset_index()
    log(f"  → Payments agregados: {len(agg):,} filas")
    return agg


def clean_geo(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates(subset="geolocation_zip_code_prefix", keep="first")
    log(f"  → Geolocalización deduplicada: {len(df):,} filas")
    return df


# ──────────────────────────────────────────────
# TABLA MAESTRA (FACT TABLE)
# ──────────────────────────────────────────────
def build_fact_table(orders, items, payments, reviews, customers, products) -> pd.DataFrame:
    items_agg = items.groupby("order_id").agg(
        total_items   = ("order_item_id", "count"),
        total_revenue = ("revenue", "sum"),
        avg_price     = ("price", "mean"),
        total_freight = ("freight_value", "sum"),
    ).reset_index()

    fact = orders.merge(items_agg, on="order_id", how="left")
    fact = fact.merge(payments,   on="order_id", how="left")
    fact = fact.merge(
        reviews[["order_id", "review_score"]],
        on="order_id", how="left"
    )
    fact = fact.merge(
        customers[["customer_id", "customer_state", "customer_city"]],
        on="customer_id", how="left"
    )

    # Agregar category_en desde products via order_items
    items_with_cat = items.merge(
        products[["product_id", "category_en"]],
        on="product_id", how="left"
    )
    # Categoría más frecuente por orden
    cat_per_order = items_with_cat.groupby("order_id")["category_en"].agg(
        lambda x: x.mode()[0] if len(x) > 0 else "unknown"
    ).reset_index()
    cat_per_order.columns = ["order_id", "main_category"]
    fact = fact.merge(cat_per_order, on="order_id", how="left")

    log(f"  → Fact table construida: {len(fact):,} filas")
    return fact

# ──────────────────────────────────────────────
# CARGA A MYSQL
# ──────────────────────────────────────────────
def cargar_tabla(df: pd.DataFrame, nombre: str, engine):
    df = df.where(pd.notnull(df), None)
    df.to_sql(
        name      = nombre,
        con       = engine,
        if_exists = "append",   # append porque la tabla ya fue creada con tipos correctos
        index     = False,
        chunksize = 1000,
    )
    log(f"  → Tabla '{nombre}' cargada: {len(df):,} filas")


# ──────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────
def run_etl():
    log("=" * 55)
    log("INICIANDO ETL PIPELINE — OLIST E-COMMERCE")
    log("=" * 55)

    # 0. Preparar base de datos
    log("\n🗄️  PREPARANDO BASE DE DATOS...")
    crear_schema_si_no_existe()
    engine = get_engine()

    # 1. EXTRACCIÓN
    log("\n📥 EXTRACCIÓN — Cargando CSVs...")
    raw = {name: load_csv(name) for name in RAW_FILES}

    # 2. TRANSFORMACIÓN
    log("\n🔧 TRANSFORMACIÓN — Limpiando y enriqueciendo...")
    orders    = clean_orders(raw["orders"])
    items     = clean_order_items(raw["order_items"])
    products  = clean_products(raw["products"], raw["categories"])
    reviews   = clean_reviews(raw["reviews"])
    payments  = clean_payments(raw["payments"])
    geo       = clean_geo(raw["geo"])
    customers = customers = raw["customers"].drop_duplicates(subset="customer_unique_id")
    sellers   = raw["sellers"].drop_duplicates(subset="seller_id")

    log("\n🔗 CONSTRUCCIÓN — Armando fact table...")
    fact = build_fact_table(orders, items, payments, reviews, customers, products)

    # 3. CREAR TABLAS CON TIPOS CORRECTOS E ÍNDICES
    log("\n🏗️  CREANDO ESQUEMA — Tipos VARCHAR e índices...")
    crear_tablas_con_tipos(engine)

    # 4. CARGA
    log("\n💾 CARGA — Escribiendo tablas en MySQL...")
    tablas = {
        "fact_orders"    : fact,
        "dim_customers"  : customers,
        "dim_products"   : products,
        "dim_sellers"    : sellers,
        "dim_geo"        : geo,
        "stg_order_items": items,
        "stg_reviews"    : reviews,
        "stg_payments"   : payments,
    }
    for nombre, df in tablas.items():
        cargar_tabla(df, nombre, engine)

    # 5. RESUMEN
    log("\n✅ ETL COMPLETADO EXITOSAMENTE")
    log(f"   Órdenes procesadas : {len(orders):,}")
    log(f"   Clientes únicos    : {customers['customer_id'].nunique():,}")
    log(f"   Productos únicos   : {products['product_id'].nunique():,}")
    log(f"   Schema             : {DB_CONFIG['schema']}")
    log(f"   Tablas creadas     : {len(tablas)}")
    log("=" * 55)


# ──────────────────────────────────────────────
# EJECUTAR
# ──────────────────────────────────────────────
run_etl()
