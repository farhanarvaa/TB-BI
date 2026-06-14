import os
from urllib.parse import quote_plus

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()

# ==============================
# CONFIG
# ==============================
CSV_FILE = os.getenv("CSV_FILE", "DataCoSupplyChainDataset.csv")
if not os.path.isabs(CSV_FILE):
    # Cek di current working directory, jika tidak ada cek di parent folder dari script
    if not os.path.exists(CSV_FILE):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        parent_dir = os.path.dirname(script_dir)
        possible_path = os.path.join(parent_dir, CSV_FILE)
        if os.path.exists(possible_path):
            CSV_FILE = possible_path

TABLE_NAME = os.getenv("DB_TABLE", "fact_supply_chain")

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "password_mysql_anda")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "dataco_db")

CONNECTION_STRING = (
    f"mysql+pymysql://{DB_USER}:{quote_plus(DB_PASSWORD)}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
)


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("/", "_", regex=False)
        .str.replace("-", "_", regex=False)
    )
    return df


def transform_data(df: pd.DataFrame) -> pd.DataFrame:
    # Handle missing zip code tanpa menghapus baris.
    if "Order Zipcode" in df.columns:
        df["Order Zipcode"] = df["Order Zipcode"].fillna("Unknown")

    # Drop kolom gambar jika tersedia.
    drop_candidates = [
        "Product Image",
        "Image",
        "Image URL",
        "Product Image URL",
        "Thumbnail",
        "Picture",
    ]
    to_drop = [col for col in drop_candidates if col in df.columns]
    if to_drop:
        df = df.drop(columns=to_drop)

    # Konversi seluruh kolom yang mengandung kata date menjadi datetime.
    for col in df.columns:
        if "date" in col.lower():
            df[col] = pd.to_datetime(df[col], errors="coerce")

    # Rapikan nama kolom di akhir transform.
    df = normalize_columns(df)

    # Pastikan kolom order_zipcode tetap bertipe string setelah rename.
    if "order_zipcode" in df.columns:
        df["order_zipcode"] = df["order_zipcode"].astype(str)

    return df


def main() -> None:
    print(f"Membaca file CSV: {CSV_FILE}")
    df = pd.read_csv(CSV_FILE)
    print(f"Jumlah baris awal: {len(df):,}")

    df_clean = transform_data(df)
    print(f"Jumlah baris setelah transform: {len(df_clean):,}")

    engine = create_engine(CONNECTION_STRING)
    df_clean.to_sql(
        name=TABLE_NAME,
        con=engine,
        if_exists="replace",
        index=False,
        chunksize=1000,
        method="multi",
    )

    print(f"Load selesai. Tabel '{TABLE_NAME}' berhasil dibuat/ditimpa di MySQL.")


if __name__ == "__main__":
    main()
