import os
from urllib.parse import quote_plus

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine

APP_DIR = os.path.dirname(os.path.abspath(__file__))
# Deteksi path .env di folder ini atau folder root parent
env_path = os.path.join(APP_DIR, ".env")
if not os.path.exists(env_path):
    env_path = os.path.join(os.path.dirname(APP_DIR), ".env")
load_dotenv(env_path, override=True)


# =========================================================
# KONFIGURASI HALAMAN
# =========================================================
st.set_page_config(
    page_title="DataCo Smart Supply Chain Web Dashboard",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown(
    """
    <style>
        .stApp {
            background:
                radial-gradient(circle at top left, rgba(148, 163, 184, 0.16), transparent 30%),
                radial-gradient(circle at top right, rgba(96, 165, 250, 0.16), transparent 24%),
                linear-gradient(180deg, #0b1120 0%, #111827 52%, #0a0f1d 100%);
            color: #f8fafc;
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #080e1e 0%, #0d1525 60%, #0f172a 100%);
            border-right: 1px solid rgba(96, 165, 250, 0.08);
            padding-top: 0 !important;
        }
        [data-testid="stSidebar"] * {
            color: #e2e8f0;
        }
        /* Sidebar nav radio override */
        [data-testid="stSidebar"] [data-testid="stRadio"] > div {
            background: transparent !important;
            border-radius: 0;
        }
        [data-testid="stSidebar"] [data-testid="stRadio"] label {
            background: transparent !important;
            border-radius: 10px !important;
            padding: 0.45rem 0.75rem !important;
            margin-bottom: 0.15rem !important;
            transition: background 0.2s ease;
        }
        [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
            background: rgba(96, 165, 250, 0.09) !important;
        }
        [data-testid="stSidebar"] [data-testid="stRadio"] [aria-checked="true"] + div {
            color: #60a5fa !important;
        }
        /* Sidebar header brand block */
        .sidebar-brand {
            background: linear-gradient(135deg, rgba(30, 41, 59, 0.7), rgba(15, 23, 42, 0.8));
            border: 1px solid rgba(96, 165, 250, 0.1);
            border-radius: 16px;
            padding: 1.1rem 1rem 0.9rem 1rem;
            margin-bottom: 0.5rem;
            text-align: center;
        }
        .sidebar-logo {
            font-size: 2.2rem;
            margin-bottom: 0.3rem;
            line-height: 1;
        }
        .sidebar-brand-name {
            font-size: 1.25rem;
            font-weight: 800;
            color: #f8fafc;
            letter-spacing: -0.02em;
            margin-bottom: 0.1rem;
        }
        .sidebar-brand-sub {
            font-size: 0.78rem;
            color: #64748b;
            letter-spacing: 0.03em;
        }
        /* Nav section label */
        .sidebar-section-label {
            font-size: 0.7rem;
            font-weight: 700;
            color: #475569;
            text-transform: uppercase;
            letter-spacing: 0.14em;
            padding: 0.5rem 0.25rem 0.3rem 0.25rem;
        }
        /* DB status badge */
        .sidebar-db-badge {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            background: rgba(16, 185, 129, 0.07);
            border: 1px solid rgba(16, 185, 129, 0.18);
            border-radius: 10px;
            padding: 0.5rem 0.75rem;
            margin-top: 0.5rem;
            font-size: 0.78rem;
            color: #6ee7b7;
        }
        .sidebar-db-dot {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: #10b981;
            animation: pulse 1.5s infinite;
            flex-shrink: 0;
        }
        /* Filter divider */
        .sidebar-divider {
            display: flex;
            align-items: center;
            gap: 0.6rem;
            margin: 1rem 0 0.6rem 0;
        }
        .sidebar-divider-line {
            flex: 1;
            height: 1px;
            background: rgba(148, 163, 184, 0.1);
        }
        .sidebar-divider-label {
            font-size: 0.7rem;
            font-weight: 700;
            color: #475569;
            text-transform: uppercase;
            letter-spacing: 0.14em;
            white-space: nowrap;
        }
        .hero-title {
            font-size: 3rem;
            line-height: 1.05;
            font-weight: 800;
            letter-spacing: -0.03em;
            margin-bottom: 0.25rem;
            color: #f8fafc;
        }
        .hero-subtitle {
            font-size: 1rem;
            color: #cbd5e1;
            max-width: 980px;
            margin-bottom: 0.7rem;
        }
        .hero-panel {
            background: linear-gradient(135deg, rgba(30, 41, 59, 0.94), rgba(15, 23, 42, 0.9));
            border: 1px solid rgba(148, 163, 184, 0.2);
            border-radius: 28px;
            padding: 1.15rem 1.2rem;
            box-shadow: 0 26px 60px rgba(2, 6, 23, 0.34);
            margin-bottom: 0.9rem;
        }
        .hero-topline {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
        }
        .hero-left {
            flex: 1;
        }
        .hero-chip {
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            padding: 0.45rem 0.75rem;
            border-radius: 999px;
            background: rgba(59, 130, 246, 0.14);
            color: #bfdbfe;
            font-size: 0.82rem;
            border: 1px solid rgba(96, 165, 250, 0.18);
        }
        .hero-stat {
            min-width: 175px;
            padding: 0.8rem 0.95rem;
            border-radius: 18px;
            background: rgba(15, 23, 42, 0.86);
            border: 1px solid rgba(148, 163, 184, 0.18);
            text-align: left;
        }
        .hero-stat label {
            display: block;
            color: #94a3b8;
            font-size: 0.8rem;
            margin-bottom: 0.1rem;
        }
        .hero-stat strong {
            display: block;
            color: #f8fafc;
            font-size: 2rem;
            line-height: 1;
            font-weight: 800;
        }
        .hero-stat span {
            display: block;
            color: #94a3b8;
            font-size: 0.76rem;
            margin-top: 0.2rem;
        }
        .section-card {
            background: rgba(15, 23, 42, 0.78);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 22px;
            padding: 1rem 1rem 0.85rem 1rem;
            box-shadow: 0 18px 40px rgba(0, 0, 0, 0.22);
        }
        .metric-note {
            color: #94a3b8;
            font-size: 0.85rem;
            margin-top: -0.2rem;
        }
        div[data-testid="stMetric"] {
            background: linear-gradient(180deg, rgba(30, 41, 59, 0.94), rgba(15, 23, 42, 0.96));
            border: 1px solid rgba(148, 163, 184, 0.16);
            padding: 0.95rem 1rem;
            border-radius: 18px;
            box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.03);
        }
        div[data-testid="stMetric"] label {
            color: #cbd5e1 !important;
        }
        div[data-testid="stMetric"] [data-testid="stMetricValue"] {
            color: #ffffff;
        }
        div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
            color: #93c5fd;
        }
        hr {
            border-color: rgba(148, 163, 184, 0.18);
        }
        .stSelectbox > div > div, .stRadio > div, .stSlider > div {
            background: rgba(15, 23, 42, 0.85);
            border-radius: 14px;
        }
        .small-card {
            background: linear-gradient(180deg, rgba(30, 41, 59, 0.85), rgba(15, 23, 42, 0.92));
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 18px;
            padding: 1rem;
        }
        .chart-frame {
            background: linear-gradient(180deg, rgba(30, 41, 59, 0.78), rgba(15, 23, 42, 0.88));
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 22px;
            padding: 1rem 1rem 0.3rem 1rem;
            box-shadow: 0 16px 36px rgba(0, 0, 0, 0.18);
        }
        .section-label {
            color: #dbeafe;
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.18em;
            margin-bottom: 0.35rem;
        }
        .control-grid {
            display: grid;
            grid-template-columns: 2fr 1fr 1fr;
            gap: 0.75rem;
            align-items: end;
        }
        .hint-text {
            color: #94a3b8;
            font-size: 0.82rem;
            margin-top: 0.2rem;
        }
        .member-card {
            background: linear-gradient(135deg, rgba(30, 41, 59, 0.7), rgba(15, 23, 42, 0.8));
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 20px;
            padding: 1.8rem;
            text-align: center;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.25);
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            height: 100%;
        }
        .member-card:hover {
            transform: translateY(-5px);
            border-color: rgba(96, 165, 250, 0.4);
            box-shadow: 0 15px 35px rgba(59, 130, 246, 0.15);
        }
        .member-avatar {
            font-size: 2.8rem;
            margin-bottom: 0.8rem;
        }
        .member-name {
            font-size: 1.4rem;
            font-weight: 700;
            color: #f8fafc;
            margin-bottom: 0.3rem;
        }
        .member-role {
            font-size: 0.9rem;
            font-weight: 600;
            color: #60a5fa;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 0.7rem;
        }
        .member-desc {
            font-size: 0.85rem;
            color: #cbd5e1;
            line-height: 1.5;
        }
        .kpi-card {
            background: linear-gradient(135deg, rgba(30, 41, 59, 0.7), rgba(15, 23, 42, 0.85));
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 18px;
            padding: 1.25rem;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            height: 100%;
            margin-bottom: 1rem;
        }
        .kpi-card:hover {
            transform: translateY(-4px);
            border-color: rgba(96, 165, 250, 0.35);
            box-shadow: 0 15px 30px rgba(59, 130, 246, 0.12);
        }
        .kpi-header {
            display: flex;
            align-items: center;
            gap: 0.6rem;
            margin-bottom: 0.6rem;
        }
        .kpi-icon {
            font-size: 1.35rem;
            padding: 0.35rem;
            border-radius: 10px;
            line-height: 1;
        }
        .kpi-title {
            font-size: 0.82rem;
            color: #94a3b8;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        .kpi-value {
            font-size: 1.85rem;
            font-weight: 800;
            color: #f8fafc;
            line-height: 1.25;
            letter-spacing: -0.01em;
        }
        .kpi-trend-positive {
            color: #34d399;
            font-size: 0.76rem;
            margin-top: 0.35rem;
            font-weight: 500;
        }
        .kpi-trend-negative {
            font-size: 0.76rem;
            margin-top: 0.35rem;
            font-weight: 500;
        }
        .status-pulse {
            display: inline-block;
            color: #10b981;
            animation: pulse 1.5s infinite;
            font-size: 0.85em;
        }
        @keyframes pulse {
            0% { opacity: 0.4; }
            50% { opacity: 1; }
            100% { opacity: 0.4; }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Read DB name early for sidebar badge (full config block is below)
_sidebar_db_name = os.getenv("DB_NAME", "dataco_db")

# Sidebar premium header
st.sidebar.markdown(
    f"""
    <div class="sidebar-brand">
        <div class="sidebar-brand-name">DataCo BI</div>
        <div class="sidebar-brand-sub">Smart Supply Chain Dashboard</div>
    </div>
    <div class="sidebar-db-badge">
        <div class="sidebar-db-dot"></div>
        <span>MySQL &nbsp;•&nbsp; <b style="color: #34d399;">{_sidebar_db_name}</b> &nbsp;● Live</span>
    </div>
    <div class="sidebar-section-label" style="margin-top: 1.2rem;">Navigation</div>
    """,
    unsafe_allow_html=True,
)

nav_icons = {
    "Dashboard": "",
    "Data Browser": "",
    "ETL Control": "",
    "Settings": "",
    "About": "",
}
nav_labels = [f"{icon}  {name}" for name, icon in nav_icons.items()]
nav_keys = list(nav_icons.keys())

nav_label_choice = st.sidebar.radio(
    "",
    nav_labels,
    index=0,
    label_visibility="collapsed",
)
nav_choice = nav_keys[nav_labels.index(nav_label_choice)]


# =========================================================
# KONFIGURASI DATABASE
# =========================================================
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "dataco_db")
DB_TABLE = os.getenv("DB_TABLE", "cleaned_data_subset_final")
CSV_FILE = os.getenv("CSV_FILE", "DataCoSupplyChainDataset.csv")


CONNECTION_CANDIDATES = [
    {
        "user": DB_USER,
        "password": DB_PASSWORD,
        "database": DB_NAME,
        "table": DB_TABLE,
        "label": f"{DB_USER}@{DB_HOST}:{DB_PORT}/{DB_NAME}.{DB_TABLE}",
    },
    {
        "user": "root",
        "password": "",
        "database": DB_NAME,
        "table": DB_TABLE,
        "label": f"root@{DB_HOST}:{DB_PORT}/{DB_NAME}.{DB_TABLE}",
    },
    {
        "user": "root",
        "password": "dataco_pass_123",
        "database": DB_NAME,
        "table": DB_TABLE,
        "label": f"root@{DB_HOST}:{DB_PORT}/{DB_NAME}.{DB_TABLE}",
    },
    {
        "user": "dataco_user",
        "password": "dataco_pass_123",
        "database": DB_NAME,
        "table": DB_TABLE,
        "label": f"dataco_user@{DB_HOST}:{DB_PORT}/{DB_NAME}.{DB_TABLE}",
    },
]


def build_connection_string() -> str:
    """Menyusun SQLAlchemy engine string untuk MySQL lokal."""

    return (
        f"mysql+mysqlconnector://{DB_USER}:{quote_plus(DB_PASSWORD)}"
        f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )


def resolve_column(df: pd.DataFrame, *candidates: str) -> str | None:
    """Mencari nama kolom yang cocok tanpa bergantung pada kapitalisasi."""

    lookup = {column.lower(): column for column in df.columns}
    for candidate in candidates:
        column = lookup.get(candidate.lower())
        if column is not None:
            return column
    return None


# AMBIL DATA DARI MYSQL
@st.cache_data(ttl=600)
def load_data() -> tuple[pd.DataFrame, str]:
    """Mengambil data transaksi langsung dari tabel fakta di MySQL."""

    last_error: Exception | None = None

    for candidate in CONNECTION_CANDIDATES:
        connection_string = (
            f"mysql+mysqlconnector://{candidate['user']}:{quote_plus(candidate['password'])}"
            f"@{DB_HOST}:{DB_PORT}/{candidate['database']}"
        )
        try:
            engine = create_engine(connection_string)
            query = f"SELECT * FROM {candidate['table']}"
            data_frame = pd.read_sql(query, con=engine)

            if all(str(column).upper().startswith("COL") for column in data_frame.columns):
                header_row = [str(value).strip() for value in data_frame.iloc[0].tolist()]
                data_frame = data_frame.iloc[1:].reset_index(drop=True)
                data_frame.columns = header_row

            return data_frame, candidate["label"]
        except Exception as error:
            last_error = error

    assert last_error is not None
    raise last_error


try:
    df, connection_label = load_data()
except Exception as error:
    st.error("Gagal terhubung atau membaca data dari database MySQL.")
    st.error(str(error))
    st.info(
        f"Periksa kembali apakah MySQL lokal sudah aktif, database `{DB_NAME}` dan tabel `{DB_TABLE}` sudah tersedia, serta password koneksi sudah benar."
    )
    st.stop()

if df.empty:
    st.warning(f"Data pada tabel `{DB_TABLE}` masih kosong.")
    st.stop()


# PERSIAPAN KOLOM UTAMA
market_col = resolve_column(df, "Market")
sales_col = resolve_column(df, "Sales", "Sales per customer")
benefit_col = resolve_column(df, "Benefit per order")
late_risk_col = resolve_column(df, "Late_delivery_risk")
product_col = resolve_column(df, "Product Name")
category_col = resolve_column(df, "Category Name")

required_columns = {
    "Market": market_col,
    "Sales": sales_col,
    "Benefit per order": benefit_col,
    "Late_delivery_risk": late_risk_col,
    "Product Name": product_col,
    "Category Name": category_col,
}

missing_columns = [label for label, column in required_columns.items() if column is None]
if missing_columns:
    st.error(
        "Kolom yang dibutuhkan dashboard tidak ditemukan di tabel: " + ", ".join(missing_columns)
    )
    st.stop()

df[sales_col] = pd.to_numeric(df[sales_col], errors="coerce").fillna(0)
df[benefit_col] = pd.to_numeric(df[benefit_col], errors="coerce").fillna(0)
df[late_risk_col] = pd.to_numeric(df[late_risk_col], errors="coerce").fillna(0)


# FILTER SIDEBAR
st.sidebar.markdown(
    """
    <div class="sidebar-divider">
        <div class="sidebar-divider-line"></div>
        <span class="sidebar-divider-label">Filters</span>
        <div class="sidebar-divider-line"></div>
    </div>
    """,
    unsafe_allow_html=True,
)

market_options = ["All"] + sorted(df[market_col].dropna().astype(str).unique().tolist())
selected_market = st.sidebar.selectbox("Market", market_options)

filtered_df = df.copy()
if selected_market != "All":
    filtered_df = filtered_df[filtered_df[market_col].astype(str) == selected_market]

if filtered_df.empty:
    st.warning("Tidak ada data yang sesuai dengan filter Market yang dipilih.")
    st.stop()

# Inisialisasi default values untuk variabel yang digunakan di berbagai menu
search_term = ""
selected_category = "All"
sort_mode = "Penjualan tertinggi"

if nav_choice == "Dashboard":
    st.markdown(
        f"""
        <div class="hero-panel">
            <div class="hero-topline">
                <div class="hero-left">
                    <div class="hero-title">DataCo Smart Supply Chain Web Dashboard</div>
                    <div class="hero-subtitle">Dashboard interaktif untuk memantau penjualan, keuntungan, risiko keterlambatan, dan komposisi produk secara real-time dari MySQL lokal.</div>
                    <div class="hero-chip">● Live data dari MySQL lokal</div>
                </div>
                <div class="hero-stat">
                    <label>Total data aktif</label>
                    <strong>{len(df):,}</strong>
                    <span>{connection_label}</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="filter-panel">', unsafe_allow_html=True)
    filter_col1, filter_col2, filter_col3 = st.columns([2.4, 1, 1])
    with filter_col1:
        search_term = st.text_input(
            "Cari produk, kategori, atau market",
            placeholder="Ketik nama produk atau kategori...",
        )
    with filter_col2:
        category_options = ["All"] + sorted(df[category_col].dropna().astype(str).unique().tolist())
        selected_category = st.selectbox("Category", category_options)
    with filter_col3:
        sort_mode = st.selectbox(
            "Sort Chart",
            ["Penjualan tertinggi", "Penjualan terendah"],
        )
    st.markdown('</div>', unsafe_allow_html=True)

    if search_term:
        search_mask = (
            filtered_df[product_col].astype(str).str.contains(search_term, case=False, na=False)
            | filtered_df[category_col].astype(str).str.contains(search_term, case=False, na=False)
            | filtered_df[market_col].astype(str).str.contains(search_term, case=False, na=False)
        )
        filtered_df = filtered_df[search_mask]

    if selected_category != "All":
        filtered_df = filtered_df[filtered_df[category_col].astype(str) == selected_category]

    if filtered_df.empty:
        st.warning("Tidak ada data yang sesuai dengan kombinasi filter dan pencarian.")
        st.stop()


def render_dashboard() -> None:
    """Menampilkan area utama dashboard seperti contoh project referensi."""

    st.markdown('<div class="section-label">Overview</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-card">', unsafe_allow_html=True)

    total_sales = filtered_df[sales_col].sum()
    total_benefit = filtered_df[benefit_col].sum()
    total_transactions = len(filtered_df)
    late_risk_ratio = filtered_df[late_risk_col].mean() * 100 if len(filtered_df) else 0

    kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
    with kpi_col1:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-header">
                    <span class="kpi-icon" style="background: rgba(96, 165, 250, 0.15); color: #60a5fa;"></span>
                    <span class="kpi-title">Total Penjualan</span>
                </div>
                <div class="kpi-value">${total_sales:,.2f}</div>
                <div class="kpi-trend-positive">● Aktif Dipantau</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with kpi_col2:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-header">
                    <span class="kpi-icon" style="background: rgba(52, 211, 153, 0.15); color: #34d399;"></span>
                    <span class="kpi-title">Total Keuntungan</span>
                </div>
                <div class="kpi-value">${total_benefit:,.2f}</div>
                <div class="kpi-trend-positive">● Margin Positif</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with kpi_col3:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-header">
                    <span class="kpi-icon" style="background: rgba(251, 191, 36, 0.15); color: #fbbf24;"></span>
                    <span class="kpi-title">Total Transaksi</span>
                </div>
                <div class="kpi-value">{total_transactions:,}</div>
                <div class="kpi-trend-positive">● Volume Aktif</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with kpi_col4:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-header">
                    <span class="kpi-icon" style="background: rgba(248, 113, 113, 0.15); color: #f87171;"></span>
                    <span class="kpi-title">Risiko Terlambat</span>
                </div>
                <div class="kpi-value">{late_risk_ratio:.2f}%</div>
                <div class="kpi-trend-negative" style="color: {'#f87171' if late_risk_ratio > 50 else '#34d399'};">● Tingkat Risiko</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        '<p class="metric-note" style="margin-top: 0.5rem;">Semua angka di atas otomatis mengikuti filter, pencarian, dan pilihan kategori.</p>',
        unsafe_allow_html=True,
    )
    st.divider()

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown('<div class="chart-frame">', unsafe_allow_html=True)
        st.subheader("Top 10 Komoditas Produk Berdasarkan Penjualan")

        top_products = (
            filtered_df.groupby(product_col, as_index=False)[sales_col]
            .sum()
            .sort_values(sales_col, ascending=(sort_mode == "Penjualan terendah"))
        )

        if sort_mode == "Penjualan tertinggi":
            top_products = top_products.tail(10)
        else:
            top_products = top_products.head(10)

        fig_top_products = px.bar(
            top_products,
            x=sales_col,
            y=product_col,
            orientation="h",
            text=sales_col,
            color=sales_col,
            color_continuous_scale="Blues",
        )
        fig_top_products.update_layout(
            xaxis_title="Total Sales",
            yaxis_title="Product Name",
            coloraxis_showscale=False,
            height=520,
            margin=dict(l=20, r=20, t=30, b=20),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e5e7eb"),
            xaxis=dict(gridcolor="rgba(148, 163, 184, 0.14)"),
            yaxis=dict(gridcolor="rgba(148, 163, 184, 0.08)"),
        )
        fig_top_products.update_traces(texttemplate="$%{text:,.2f}", textposition="outside")
        st.plotly_chart(fig_top_products, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with chart_col2:
        st.markdown('<div class="chart-frame">', unsafe_allow_html=True)
        st.subheader("Distribusi Penjualan Lintas Kategori Produk")

        category_sales = (
            filtered_df.groupby(category_col, as_index=False)[sales_col]
            .sum()
            .sort_values(sales_col, ascending=False)
        )

        fig_category = px.pie(
            category_sales,
            names=category_col,
            values=sales_col,
            hole=0.45,
            color_discrete_sequence=px.colors.qualitative.Set3,
        )
        fig_category.update_traces(textposition="inside", textinfo="percent+label")
        fig_category.update_layout(
            height=520,
            margin=dict(l=20, r=20, t=30, b=20),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e5e7eb"),
            legend=dict(font=dict(color="#e5e7eb")),
        )
        st.plotly_chart(fig_category, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)


def render_data_browser() -> None:
    """Menampilkan data mentah agar struktur app terasa seperti project referensi."""

    st.markdown(
        """
        <div style="margin-bottom: 1.5rem;">
            <h2 style="font-weight: 700; color: #f8fafc; margin-bottom: 0.25rem;">Data Browser</h2>
            <p style="color: #94a3b8; font-size: 0.95rem;">Telusuri data transaksi mentah yang telah melewati tahap pembersihan (ETL). Gunakan panel filter di sidebar untuk menyaring data berdasarkan Market.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    
    st.markdown('<div class="chart-frame" style="padding: 1.5rem;">', unsafe_allow_html=True)
    st.dataframe(filtered_df.head(500), use_container_width=True, height=500)
    st.markdown('<p style="font-size: 0.8rem; color: #64748b; margin-top: 0.5rem; margin-bottom: 0;">Menampilkan hingga 500 baris data aktif setelah penyaringan.</p>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)


def render_etl_control() -> None:
    """Menampilkan panel informasi proses ETL dan koneksi data."""

    st.markdown(
        """
        <div style="margin-bottom: 1.5rem;">
            <h2 style="font-weight: 700; color: #f8fafc; margin-bottom: 0.25rem;">ETL Control Panel</h2>
            <p style="color: #94a3b8; font-size: 0.95rem;">Kelola dan pantau proses pemindahan data (Extract, Transform, Load) dari file CSV ke database MySQL.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Status database
    st.markdown(
        f"""
        <div class="chart-frame" style="padding: 1.5rem; margin-bottom: 1.5rem;">
            <h4 style="color: #f8fafc; margin-bottom: 1rem; font-weight: 700; display: flex; align-items: center; gap: 0.5rem; margin-top: 0;">
                <span>Status Sinkronisasi Data</span>
            </h4>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem;">
                <div style="background: rgba(15, 23, 42, 0.6); padding: 1rem; border-radius: 12px; border: 1px solid rgba(148, 163, 184, 0.1);">
                    <span style="font-size: 0.8rem; color: #94a3b8; display: block; margin-bottom: 0.25rem;">Koneksi Database</span>
                    <strong style="color: #34d399; display: flex; align-items: center; gap: 0.4rem; font-size: 0.95rem;">
                        <span class="status-pulse">●</span> TERHUBUNG
                    </strong>
                </div>
                <div style="background: rgba(15, 23, 42, 0.6); padding: 1rem; border-radius: 12px; border: 1px solid rgba(148, 163, 184, 0.1);">
                    <span style="font-size: 0.8rem; color: #94a3b8; display: block; margin-bottom: 0.25rem;">Database Tujuan</span>
                    <strong style="color: #60a5fa; font-size: 0.95rem;">{DB_NAME}</strong>
                </div>
                <div style="background: rgba(15, 23, 42, 0.6); padding: 1rem; border-radius: 12px; border: 1px solid rgba(148, 163, 184, 0.1);">
                    <span style="font-size: 0.8rem; color: #94a3b8; display: block; margin-bottom: 0.25rem;">Tabel Fakta Aktif</span>
                    <strong style="color: #60a5fa; font-size: 0.95rem;">{DB_TABLE}</strong>
                </div>
                <div style="background: rgba(15, 23, 42, 0.6); padding: 1rem; border-radius: 12px; border: 1px solid rgba(148, 163, 184, 0.1);">
                    <span style="font-size: 0.8rem; color: #94a3b8; display: block; margin-bottom: 0.25rem;">Sumber File CSV</span>
                    <strong style="color: #e2e8f0; font-size: 0.85rem; word-break: break-all;">{CSV_FILE}</strong>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    left, right = st.columns(2)
    with left:
        st.markdown(
            """
            <div class="member-card" style="text-align: left; padding: 1.5rem;">
                <h4 style="color: #60a5fa; margin-top: 0; margin-bottom: 0.75rem; font-weight: 700; display: flex; align-items: center; gap: 0.5rem;">
                    <span>Alur ETL</span>
                </h4>
                <p style="color: #cbd5e1; font-size: 0.9rem; line-height: 1.6; margin-bottom: 0.75rem;">
                    Proses ETL (Extract, Transform, Load) membersihkan data mentah dari <code>{CSV_FILE}</code>, merapikan tipe data kolom (seperti tanggal dan ID), menangani nilai kosong secara aman, dan mengunggahnya secara efisien ke tabel <code>{DB_TABLE}</code> di database MySQL.
                </p>
                <div style="background: rgba(15, 23, 42, 0.4); padding: 0.75rem; border-radius: 10px; border-left: 3px solid #3b82f6; font-size: 0.8rem; color: #94a3b8;">
                    <strong>Info Eksekusi:</strong> Jika Anda memperbarui data mentah di file CSV, Anda perlu menjalankan skrip ETL kembali via terminal:
                    <br><code style="color: #bfdbfe; background: transparent; padding: 0;">python ETL/etl_to_mysql.py</code>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            """
            <div class="member-card" style="text-align: left; padding: 1.5rem;">
                <h4 style="color: #60a5fa; margin-top: 0; margin-bottom: 0.75rem; font-weight: 700; display: flex; align-items: center; gap: 0.5rem;">
                    <span>Pengaturan Cache & Refresh</span>
                </h4>
                <p style="color: #cbd5e1; font-size: 0.9rem; line-height: 1.6; margin-bottom: 0.75rem;">
                    Untuk menjaga kecepatan load dashboard, data dibaca menggunakan mekanisme caching <code>@st.cache_data</code> dengan masa aktif (TTL) selama 10 menit (600 detik).
                </p>
                <p style="color: #cbd5e1; font-size: 0.9rem; line-height: 1.6;">
                    Jika Anda baru saja menjalankan skrip ETL dan ingin melihat data baru, cukup klik tombol <b>"Clear cache"</b> di menu pengaturan kanan atas browser atau muat ulang (reload) halaman dashboard ini.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_settings() -> None:
    """Menampilkan pengaturan dan informasi koneksi."""

    st.markdown(
        """
        <div style="margin-bottom: 1.5rem;">
            <h2 style="font-weight: 700; color: #f8fafc; margin-bottom: 0.25rem;">Settings</h2>
            <p style="color: #94a3b8; font-size: 0.95rem;">Informasi konfigurasi sistem, database, dan preferensi penyaringan aktif.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="chart-frame" style="padding: 1.8rem; max-width: 800px;">
            <h4 style="color: #f8fafc; margin-top: 0; margin-bottom: 1.25rem; font-weight: 700; border-bottom: 1px solid rgba(148, 163, 184, 0.12); padding-bottom: 0.5rem;">
                Konfigurasi Koneksi Database
            </h4>
            <div style="display: grid; grid-template-columns: 180px 1fr; gap: 0.8rem; font-size: 0.95rem; line-height: 1.5;">
                <div style="color: #94a3b8; font-weight: 600;">Database Host:</div>
                <div style="color: #e2e8f0; font-family: monospace; background: rgba(15, 23, 42, 0.4); padding: 0.1rem 0.5rem; border-radius: 6px; width: fit-content;">{DB_HOST}</div>

                <div style="color: #94a3b8; font-weight: 600;">Port:</div>
                <div style="color: #e2e8f0; font-family: monospace; background: rgba(15, 23, 42, 0.4); padding: 0.1rem 0.5rem; border-radius: 6px; width: fit-content;">{DB_PORT}</div>

                <div style="color: #94a3b8; font-weight: 600;">Nama Database:</div>
                <div style="color: #60a5fa; font-weight: 700;">{DB_NAME}</div>

                <div style="color: #94a3b8; font-weight: 600;">Tabel Utama:</div>
                <div style="color: #60a5fa; font-weight: 700;">{DB_TABLE}</div>

                <div style="color: #94a3b8; font-weight: 600;">User Database:</div>
                <div style="color: #e2e8f0; font-family: monospace; background: rgba(15, 23, 42, 0.4); padding: 0.1rem 0.5rem; border-radius: 6px; width: fit-content;">{DB_USER}</div>

                <div style="color: #94a3b8; font-weight: 600;">Koneksi Aktif:</div>
                <div style="color: #34d399; font-weight: 700; display: flex; align-items: center; gap: 0.4rem;">
                    <span class="status-pulse">●</span> {connection_label}
                </div>
            </div>
            
            <h4 style="color: #f8fafc; margin-top: 2rem; margin-bottom: 1.25rem; font-weight: 700; border-bottom: 1px solid rgba(148, 163, 184, 0.12); padding-bottom: 0.5rem;">
                Filter Global yang Diterapkan
            </h4>
            <div style="display: grid; grid-template-columns: 180px 1fr; gap: 0.8rem; font-size: 0.95rem;">
                <div style="color: #94a3b8; font-weight: 600;">Filter Market:</div>
                <div style="color: #3b82f6; font-weight: 700; background: rgba(59, 130, 246, 0.15); padding: 0.15rem 0.6rem; border-radius: 20px; width: fit-content; border: 1px solid rgba(96, 165, 250, 0.2);">{selected_market}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_about() -> None:
    """Menampilkan ringkasan singkat aplikasi."""

    st.markdown(
        """
        <div style="text-align: center; margin-top: 1rem; margin-bottom: 2rem;">
            <h1 style="font-weight: 800; font-size: 2.8rem; color: #f8fafc; margin-bottom: 0.5rem; letter-spacing: -0.02em;">
                DataCo Smart Supply Chain Web Dashboard
            </h1>
            <p style="color: #cbd5e1; font-size: 1.15rem; max-width: 800px; margin: 0 auto; line-height: 1.6;">
                Sistem ini dirancang untuk menyediakan visualisasi dan analisis data secara terintegrasi dan real-time dari basis data MySQL lokal ke dashboard operasional. Solusi ini ditujukan untuk memantau performa rantai pasok (supply chain) secara cerdas guna mendukung pengambilan keputusan strategis yang cepat, akurat, dan berbasis data.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<h3 style='color: #f8fafc; font-weight: 700; margin-top: 2rem; margin-bottom: 1rem;'>Anggota Kelompok</h3>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            """
            <div class="member-card">
                <div class="member-avatar">👤</div>
                <div class="member-name">Farhan Arva Amanta</div>
                <div class="member-role">2311523038</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            """
            <div class="member-card">
                <div class="member-avatar">👤</div>
                <div class="member-name">Muhammad Nabel Ghani</div>
                <div class="member-role">2311523010</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<h3 style='color: #f8fafc; font-weight: 700; margin-top: 2.5rem; margin-bottom: 1rem;'>Fitur Utama Dashboard</h3>", unsafe_allow_html=True)
    
    with st.expander("Integrasi MySQL Lokal"):
        st.markdown(
            """
            Menghubungkan dashboard secara langsung dengan basis data **MySQL lokal** menggunakan library `SQLAlchemy` dan `mysql-connector-python`. 
            Data ditarik secara dinamis dari tabel fakta rantai pasok (`cleaned_data_subset_final`) untuk memastikan informasi yang ditampilkan selalu sinkron dengan kondisi database terbaru.
            """
        )
        
    with st.expander("ETL (Extract, Transform, Load) Control"):
        st.markdown(
            """
            Proses ETL diimplementasikan untuk membersihkan data mentah, menangani nilai kosong (null values), memformat tipe data kolom secara konsisten, dan melakukan loading ke MySQL. 
            Dashboard menyediakan kontrol untuk memantau status ETL dan memberikan petunjuk penyelesaian masalah jika koneksi database mengalami kendala.
            """
        )
        
    with st.expander("Visualisasi Interaktif & Analitik"):
        st.markdown(
            """
            Visualisasi data dibangun menggunakan **Plotly Express** untuk menyajikan grafik interaktif seperti diagram batang horizontal (Top 10 Komoditas Produk) dan diagram lingkaran donat (Distribusi Penjualan Lintas Kategori). 
            Pengguna dapat menyaring data berdasarkan Market, melakukan pencarian dinamis, serta mengurutkan tampilan grafik secara real-time.
            """
        )

    st.markdown(
        """
        <div style="text-align: center; margin-top: 3.5rem; padding-top: 1.5rem; border-top: 1px solid rgba(148, 163, 184, 0.12); font-size: 0.85rem; color: #64748b;">
            <p style="margin-bottom: 0.3rem;">Tugas Besar Mata Kuliah Inteligensi Bisnis</p>
            <div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


if nav_choice == "Dashboard":
    render_dashboard()
elif nav_choice == "Data Browser":
    render_data_browser()
elif nav_choice == "ETL Control":
    render_etl_control()
elif nav_choice == "Settings":
    render_settings()
else:
        
    render_about()
