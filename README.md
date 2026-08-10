# E-Commerce Sales Dashboard 📊

Dashboard analisis data E-Commerce menggunakan Olist E-Commerce Dataset.

## Setup Environment - Anaconda

```bash
conda create --name ecommerce-dashboard python=3.10
conda activate ecommerce-dashboard
pip install -r requirements.txt
```

## Setup Environment - Shell/Terminal

```bash
python -m venv venv
```

Aktifkan environment:

**Windows**

```bash
venv\Scripts\activate
```

**macOS/Linux**

```bash
source venv/bin/activate
```

## Install Library

```bash
pip install -r requirements.txt
```

## Run Streamlit App

```bash
streamlit run dashboard/dashboard.py
```

## Project Structure

```text
submission/
├── dashboard/
│   └── dashboard.py
├── data/
│   ├── customers_dataset.csv
│   ├── orders_dataset.csv
│   ├── order_items_dataset.csv
│   ├── order_payments_dataset.csv
│   ├── products_dataset.csv
│   └── product_category_name_translation.csv
├── requirements.txt
└── README.md
```