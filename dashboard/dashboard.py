import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

# ======================================================
# Page Configuration
# ======================================================
st.set_page_config(
    page_title="E-Commerce Sales Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 E-Commerce Sales Dashboard")
st.markdown(
    "Analysis of product sales, payment methods, and customer behavior using the Olist E-Commerce Dataset."
)


# ======================================================
# Load Data
# ======================================================
@st.cache_data
def load_data():

    BASE_DIR = os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )

    DATA_DIR = os.path.join(BASE_DIR, "data")

    customers_df = pd.read_csv(
        os.path.join(DATA_DIR, "customers_dataset.csv")
    )

    orders_df = pd.read_csv(
        os.path.join(DATA_DIR, "orders_dataset.csv")
    )

    order_items_df = pd.read_csv(
        os.path.join(DATA_DIR, "order_items_dataset.csv")
    )

    order_payments_df = pd.read_csv(
        os.path.join(DATA_DIR, "order_payments_dataset.csv")
    )

    products_df = pd.read_csv(
        os.path.join(DATA_DIR, "products_dataset.csv")
    )

    product_category_df = pd.read_csv(
        os.path.join(DATA_DIR, "product_category_name_translation.csv")
    )

    return (
        customers_df,
        orders_df,
        order_items_df,
        order_payments_df,
        products_df,
        product_category_df
    )


(
    customers_df,
    orders_df,
    order_items_df,
    order_payments_df,
    products_df,
    product_category_df
) = load_data()


# ======================================================
# Data Preparation
# ======================================================
orders_df["order_purchase_timestamp"] = pd.to_datetime(
    orders_df["order_purchase_timestamp"]
)

product_sales_df = (
    order_items_df
    .merge(
        products_df,
        on="product_id",
        how="left"
    )
    .merge(
        product_category_df,
        on="product_category_name",
        how="left"
    )
)


# membuat filter & sidebar
# edit data
orders_df["year"] = orders_df["order_purchase_timestamp"].dt.year

# ======================================================
# Sidebar Filter
# ======================================================

st.sidebar.header("📅 Filter")

year_options = ["All"] + sorted(orders_df["year"].unique().tolist())

selected_year = st.sidebar.selectbox(
    "Select Year",
    year_options
)

if selected_year == "All":
    filtered_orders = orders_df.copy()
else:
    filtered_orders = orders_df[
        orders_df["year"] == selected_year
    ]


filtered_order_ids = filtered_orders["order_id"]

filtered_order_items = order_items_df[
    order_items_df["order_id"].isin(filtered_order_ids)
]

filtered_payments = order_payments_df[
    order_payments_df["order_id"].isin(filtered_order_ids)
]

filtered_product_sales = (
    filtered_order_items
    .merge(
        products_df,
        on="product_id",
        how="left"
    )
    .merge(
        product_category_df,
        on="product_category_name",
        how="left"
    )
)

# st.sidebar.markdown("---")
# st.sidebar.write("### Debug")

# st.sidebar.write(
#     "Filtered Orders:",
#     filtered_orders["order_id"].nunique()
# )



# ======================================================
# KPI
# ======================================================
total_orders = filtered_orders["order_id"].nunique()

filtered_customer_ids = filtered_orders["customer_id"].unique()

total_customers = (
    customers_df[
        customers_df["customer_id"].isin(filtered_customer_ids)
    ]["customer_unique_id"].nunique()
)

total_revenue = filtered_payments["payment_value"].sum()

st.markdown("---")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Orders",
        f"{total_orders:,}"
    )

with col2:
    st.metric(
        "Total Customers",
        f"{total_customers:,}"
    )

with col3:
    st.metric(
        "Total Revenue (BRL)",
        f"R$ {total_revenue:,.0f}"
    )


# ======================================================
# Business Question Analysis
# ======================================================

st.markdown("---")
st.header("📈 Business Question Analysis")

col1, col2 = st.columns(2)

# ======================================================
# Top Product Categories
# ======================================================
with col1:

    st.subheader("📦 Top 10 Product Categories")

    category_sales = (
        filtered_product_sales
        .groupby("product_category_name_english")
        .size()
        .sort_values(ascending=False)
        .head(10)
    )

    fig, ax = plt.subplots(figsize=(7,5))

    bars = ax.barh(
        category_sales.index[::-1],
        category_sales.values[::-1]
    )

    ax.set_xlabel("Number of Transactions")
    ax.set_ylabel("")
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    for bar in bars:
        width = bar.get_width()

        ax.text(
            width + category_sales.max() * 0.02,
            bar.get_y() + bar.get_height()/2,
            f"{int(width):,}",
            va="center",
            fontsize=9
        )

    fig.tight_layout()

    st.pyplot(fig, use_container_width=True)

# ======================================================
# Payment Method Distribution
# ======================================================
with col2:

    st.subheader("💳 Payment Method Distribution")

    payment_type = (
        filtered_payments["payment_type"]
        .value_counts()
    )

    fig, ax = plt.subplots(figsize=(7,5))

    bars = ax.barh(
        payment_type.index[::-1],
        payment_type.values[::-1]
    )

    ax.set_xlabel("Number of Transactions")
    ax.set_ylabel("")
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    for bar in bars:
        width = bar.get_width()

        ax.text(
            width + payment_type.max() * 0.02,
            bar.get_y() + bar.get_height()/2,
            f"{int(width):,}",
            va="center",
            fontsize=9
        )

    fig.tight_layout()

    st.pyplot(fig, use_container_width=True)



# ======================================================
# RFM Data Preparation
# ======================================================

rfm_df = filtered_orders[
    filtered_orders["order_status"] == "delivered"
].copy()

rfm_df = (
    rfm_df
    .merge(
        customers_df,
        on="customer_id",
        how="inner"
    )
    .merge(
        filtered_payments,
        on="order_id",
        how="inner"
    )
)

snapshot_date = (
    rfm_df["order_purchase_timestamp"].max() +
    pd.Timedelta(days=1)
)

rfm = (
    rfm_df
    .groupby("customer_unique_id")
    .agg({
        "order_purchase_timestamp": lambda x: (snapshot_date - x.max()).days,
        "order_id": "nunique",
        "payment_value": "sum"
    })
    .reset_index()
)

rfm.columns = [
    "customer_unique_id",
    "Recency",
    "Frequency",
    "Monetary"
]


# ======================================================
# RFM Analysis
# ======================================================

st.markdown("---")
st.header("👥 Customer RFM Analysis")

col1, col2, col3 = st.columns(3)

# ======================================================
# Recency
# ======================================================
with col1:

    st.subheader("Recency")

    fig, ax = plt.subplots(figsize=(4, 3.5))

    ax.hist(rfm["Recency"], bins=30)

    ax.axvline(
        rfm["Recency"].mean(),
        color="red",
        linestyle="--",
        linewidth=2,
        label=f"Mean = {rfm['Recency'].mean():.1f}"
    )

    ax.set_xlabel("Days")
    ax.set_ylabel("Customers")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.legend(fontsize=8)

    fig.tight_layout()

    st.pyplot(fig, use_container_width=True)


# ======================================================
# Frequency
# ======================================================
with col2:

    st.subheader("Frequency")

    frequency_count = (
        rfm["Frequency"]
        .value_counts()
        .sort_index()
    )

    # Hanya tampilkan hingga 5 transaksi agar grafik lebih mudah dibaca
    frequency_count = frequency_count[frequency_count.index <= 5]

    fig, ax = plt.subplots(figsize=(4, 3.5))

    bars = ax.bar(
        frequency_count.index.astype(str),
        frequency_count.values
    )

    ax.set_xlabel("Number of Transactions")
    ax.set_ylabel("Customers")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for bar in bars:

        height = bar.get_height()

        ax.text(
            bar.get_x() + bar.get_width()/2,
            height,
            f"{int(height):,}",
            ha="center",
            va="bottom",
            fontsize=7
        )

    fig.tight_layout()

    st.pyplot(fig, use_container_width=True)


# ======================================================
# Monetary
# ======================================================
with col3:

    st.subheader("Monetary")

    fig, ax = plt.subplots(figsize=(4, 3.5))

    ax.hist(rfm["Monetary"], bins=30)

    ax.axvline(
        rfm["Monetary"].mean(),
        color="red",
        linestyle="--",
        linewidth=2,
        label=f"Mean = {rfm['Monetary'].mean():.2f}"
    )

    ax.set_xscale("log")

    ax.set_xlabel("Total Spending (Log Scale)")
    ax.set_ylabel("Customers")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.legend(fontsize=8)

    fig.tight_layout()

    st.pyplot(fig, use_container_width=True)

# ======================================================
# Key Insights
# ======================================================

st.markdown("---")
st.header("💡 Key Insights")

st.markdown("""
- **Bed Bath Table** dan **Health Beauty** merupakan kategori produk dengan jumlah transaksi tertinggi.
- **Credit Card** menjadi metode pembayaran yang paling banyak digunakan pelanggan.
- Mayoritas pelanggan (**lebih dari 90%**) hanya melakukan **satu transaksi**, menunjukkan tingkat repeat purchase yang masih rendah.
- Distribusi **Monetary** menunjukkan sebagian besar pelanggan memiliki nilai pembelian relatif kecil, sementara hanya sedikit pelanggan dengan total belanja yang sangat tinggi.
- Setelah menerapkan filter tahun, pola transaksi dan perilaku pelanggan berubah sesuai periode yang dipilih, sehingga dashboard dapat digunakan untuk analisis per tahun.
""")