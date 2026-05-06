import streamlit as st
import pandas as pd
import sqlite3
import os
from gemini_ai import get_ai_insights

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(page_title="Big Data Dashboard", layout="wide")

# -----------------------------
# TITLE
# -----------------------------
st.title("📊 E-Commerce Big Data Analytics Platform with AI-Based Insights")

# -----------------------------
# SIDEBAR NAVIGATION
# -----------------------------
st.sidebar.title("📊 Navigation")
page = st.sidebar.radio("Go to", ["Home", "Visualization", "Clustering", "AI Insights"])

# -----------------------------
# LOAD DATA
# -----------------------------
df = pd.read_csv("data/raw/data.csv", encoding='latin1')

df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'], errors='coerce')
df['Hour'] = df['InvoiceDate'].dt.hour

# -----------------------------
# FILTERS
# -----------------------------
st.sidebar.header("🔧 Filters")

min_hour, max_hour = int(df['Hour'].min()), int(df['Hour'].max())
hour_range = st.sidebar.slider("Hour Range", min_hour, max_hour, (min_hour, max_hour))

price_range = st.sidebar.slider(
    "Unit Price Range",
    float(df['UnitPrice'].min()),
    float(df['UnitPrice'].max()),
    (float(df['UnitPrice'].min()), float(df['UnitPrice'].max()))
)

qty_range = st.sidebar.slider(
    "Quantity Range",
    int(df['Quantity'].min()),
    int(df['Quantity'].max()),
    (int(df['Quantity'].min()), int(df['Quantity'].max()))
)

filtered_df = df[
    (df['Hour'].between(*hour_range)) &
    (df['UnitPrice'].between(*price_range)) &
    (df['Quantity'].between(*qty_range))
]

# =====================================================
# 🏠 HOME PAGE (NEW)
# =====================================================
# =====================================================
# 🏠 HOME PAGE
# =====================================================
if page == "Home":

    st.header("📌 Dataset Overview")

    # Shape
    st.subheader("📊 Dataset Shape")
    st.write(f"Rows: {df.shape[0]}")
    st.write(f"Columns: {df.shape[1]}")

    # Head
    st.subheader("📋 Sample Data (First 5 Rows)")
    st.dataframe(df.head(5))

    # Workflow
    st.subheader("🔄 Project Workflow")

    st.write(
        "1. Data preprocessing using PySpark\n"
        "2. Visualization to understand patterns\n"
        "3. Feature extraction and scaling\n"
        "4. Clustering using KMeans\n"
        "5. SQL queries for insights\n"
        "6. AI-based insight generation\n"
        "7. Dashboard visualization"
    )
# =====================================================
# 📊 VISUALIZATION TAB
# =====================================================
elif page == "Visualization":

    st.title("📊 Data Visualization")

    graph_path = "outputs/graphs"

    st.subheader("📊 EDA Dashboard")
    st.image(os.path.join(graph_path, "eda_dashboard.png"), use_container_width=True)


# =====================================================
# 🔍 CLUSTERING TAB
# =====================================================
elif page == "Clustering":

    st.title("🔍 Customer Segmentation (Clustering)")

    graph_path = "outputs/graphs"

    st.subheader("📊 Cluster Visualization Dashboard")

    st.image(
        os.path.join(graph_path, "all_cluster_plots.png"),
        caption="Cluster Analysis",
        use_container_width=True
    )


# =====================================================
# 🤖 AI INSIGHTS TAB
# =====================================================
elif page == "AI Insights":

    st.title("🤖 AI Business Insights")

    conn = sqlite3.connect("data/database.db")

    avg_price = pd.read_sql(
        "SELECT Hour, AVG(UnitPrice) as avg_price FROM transactions GROUP BY Hour",
        conn
    )

    conn.close()

    if st.button("Generate AI Insights"):

        cluster_counts = filtered_df['Cluster'].value_counts()
        cluster_text = "\n".join([
            f"- Cluster {i}: {count} transactions"
            for i, count in cluster_counts.items()
        ])

        avg_price_text = "\n".join([
            f"- Hour {int(row['Hour'])}: {round(row['avg_price'], 2)}"
            for _, row in avg_price.iterrows()
        ])

        peak_hours = avg_price.sort_values(by="avg_price", ascending=False).head(3)
        peak_hours_text = "\n".join([
            f"- Hour {int(row['Hour'])}"
            for _, row in peak_hours.iterrows()
        ])

        prompt = f"""
You are a business analytics assistant.

Analyze the following retail data and generate SHORT insights.

Cluster Distribution:
{cluster_text}

Average Price per Hour:
{avg_price_text}

Peak Shopping Hours:
{peak_hours_text}

IMPORTANT:
- Keep each point VERY SHORT (1 line)
- No paragraphs
- Simple language
"""

        with st.spinner("Generating insights..."):
            insights = get_ai_insights(prompt)

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("📈 Trend")
            st.line_chart(avg_price.set_index("Hour"))

        with col2:
            st.subheader("🤖 Insights")
            st.markdown(insights)

# -----------------------------
# FOOTER
# -----------------------------
st.markdown("---")
st.markdown("✅ Built using Streamlit | Big Data Analytics Project")