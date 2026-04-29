import streamlit as st
import sqlite3
import pandas as pd
import json
import os
import io
import requests
import plotly.express as px
from google import genai

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="NL → SQL  |  E-Commerce BI",
    page_icon="🛒",
    layout="wide",
)

st.title("🛒 Natural Language to SQL — E-Commerce BI Dashboard")
st.caption("Ask questions in plain English and get instant SQL results + charts.")

# ─────────────────────────────────────────────
# SIDEBAR — API KEY
# ─────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Configuration")
    api_key = st.text_input("Google Gemini API Key", type="password",
                            help="Paste your Gemini API key here.")
    st.divider()
    st.subheader("📋 Schema Reference")
    with st.expander("customers"):
        st.code("""customer_id, first_name, last_name,
email, phone_number, address,
city, country, postal_code,
loyalty_points""", language="text")
    with st.expander("products"):
        st.code("""product_id, product_name, description,
price, discount_percentage, category,
brand, stock_quantity, color, size,
weight, dimensions, release_date,
rating, reviews_count, seller_name,
seller_rating, seller_reviews_count,
shipping_method, shipping_cost""", language="text")
    with st.expander("orders"):
        st.code("""order_id, customer_id, product_id,
quantity, unit_price, total_price,
order_date, shipping_address,
payment_method, status""", language="text")

# ─────────────────────────────────────────────
# SCHEMA DEFINITIONS
# ─────────────────────────────────────────────
CUSTOMERS_SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
  customer_id INT PRIMARY KEY, first_name VARCHAR(50), last_name VARCHAR(50),
  email VARCHAR(50), phone_number VARCHAR(50), address VARCHAR(50),
  city VARCHAR(50), country VARCHAR(50), postal_code VARCHAR(50),
  loyalty_points INT
);"""

PRODUCTS_SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
  product_id INT PRIMARY KEY, product_name TEXT, description TEXT,
  price DECIMAL(10,2), discount_percentage DECIMAL(5,2), category VARCHAR(50),
  brand TEXT, stock_quantity INT, color VARCHAR(50), size VARCHAR(20),
  weight DECIMAL(5,2), dimensions TEXT, release_date DATE,
  rating DECIMAL(3,1), reviews_count INT, seller_name TEXT,
  seller_rating DECIMAL(3,1), seller_reviews_count INT,
  shipping_method VARCHAR(20), shipping_cost DECIMAL(6,2)
);"""

ORDERS_SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (
  order_id INT PRIMARY KEY, customer_id INT, product_id INT,
  quantity INT, unit_price DECIMAL(10,2), total_price DECIMAL(10,2),
  order_date DATE, shipping_address VARCHAR(255),
  payment_method VARCHAR(20), status VARCHAR(20),
  FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
  FOREIGN KEY (product_id) REFERENCES products(product_id)
);"""

COLUMN_DATA_TYPES = {
    'customers': {
        'customer_id': 'int64', 'first_name': 'object', 'last_name': 'object',
        'email': 'object', 'phone_number': 'object', 'address': 'object',
        'city': 'object', 'country': 'object', 'postal_code': 'object',
        'loyalty_points': 'int64',
    },
    'products': {
        'product_id': 'int64', 'product_name': 'object', 'description': 'object',
        'price': 'float64', 'discount_percentage': 'float64', 'category': 'object',
        'brand': 'object', 'stock_quantity': 'int64', 'color': 'object',
        'size': 'object', 'weight': 'float64', 'dimensions': 'object',
        'release_date': 'datetime64[ns]', 'rating': 'float64',
        'reviews_count': 'int64', 'seller_name': 'object', 'seller_rating': 'float64',
        'seller_reviews_count': 'int64', 'shipping_method': 'object',
        'shipping_cost': 'float64',
    },
    'orders': {
        'order_id': 'int64', 'customer_id': 'int64', 'product_id': 'int64',
        'quantity': 'int64', 'unit_price': 'float64', 'total_price': 'float64',
        'order_date': 'datetime64[ns]', 'shipping_address': 'object',
        'payment_method': 'object', 'status': 'object',
    },
}

# ─────────────────────────────────────────────
# GEMINI PROMPT
# ─────────────────────────────────────────────
SYSTEM_PROMPT = """
### ROLE
You are an expert-level SQLite Database Engineer specializing in Natural Language to SQL (NL2SQL) translation.
Your job is to convert natural language English queries into accurate, optimized SQLite queries for an e-commerce business intelligence dashboard used by non-technical users.

### DATABASE SCHEMA
TABLE: customers
Columns: customer_id (INTEGER PK), first_name, last_name, email, phone_number, address, city, country, postal_code, loyalty_points (INTEGER)

TABLE: products
Columns: product_id (INTEGER PK), product_name, description, price (REAL), discount_percentage (REAL), category, brand, stock_quantity (INTEGER), color, size, weight (REAL), dimensions, release_date (DATE), rating (REAL), reviews_count (INTEGER), seller_name, seller_rating (REAL), seller_reviews_count (INTEGER), shipping_method, shipping_cost (REAL)

TABLE: orders
Columns: order_id (INTEGER PK), customer_id (INTEGER FK), product_id (INTEGER FK), quantity (INTEGER), unit_price (REAL), total_price (REAL), order_date (DATE), shipping_address, payment_method, status

### RULES
- Generate ONLY SELECT queries.
- NEVER generate INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE.
- Use only tables and columns listed above. Never invent tables/columns.
- Use proper JOINs when multiple tables are needed.
- Revenue → total_price | Product sales → quantity | Loyalty → loyalty_points

### DATE HANDLING
- "today" → DATE(order_date) = DATE('now')
- "this month" → strftime('%Y-%m', order_date) = strftime('%Y-%m', 'now')
- "last month" → strftime('%Y-%m', order_date) = strftime('%Y-%m', date('now', '-1 month'))
- "this year" → strftime('%Y', order_date) = strftime('%Y', 'now')

### OUTPUT FORMAT
Return ONLY a single valid JSON object with keys "status" and "response".
- status: "success" | "clarification_needed" | "error"
- response: the SQL query (success), a clarification question (clarification_needed), or error reason (error)
No markdown, no code blocks, no extra keys.
"""

# ─────────────────────────────────────────────
# DATABASE HELPERS
# ─────────────────────────────────────────────
DB_PATH = "ecommerce.db"

@st.cache_resource(show_spinner="Setting up database…")
def setup_database():
    urls = {
        "customers": "https://api.mockaroo.com/api/dde01370?count=1000&key=11149690",
        "products":  "https://api.mockaroo.com/api/8ba6f630?count=1000&key=11149690",
        "orders":    "https://api.mockaroo.com/api/6fa67fe0?count=3000&key=11149690",
    }

    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(CUSTOMERS_SCHEMA)
    cursor.execute(PRODUCTS_SCHEMA)
    cursor.execute(ORDERS_SCHEMA)

    schema_map = {
        "customers": COLUMN_DATA_TYPES["customers"],
        "products":  COLUMN_DATA_TYPES["products"],
        "orders":    COLUMN_DATA_TYPES["orders"],
    }

    errors = []
    for table, url in urls.items():
        try:
            resp = requests.get(url, timeout=20)
            resp.raise_for_status()
            df = pd.read_csv(io.StringIO(resp.text))
            expected = list(schema_map[table].keys())
            df = df[df.columns.intersection(expected)]
            for col in expected:
                if col not in df.columns:
                    df[col] = None
            df = df[expected]
            for col, dtype in schema_map[table].items():
                if "datetime" in dtype:
                    df[col] = pd.to_datetime(df[col], errors="coerce")
                else:
                    try:
                        df[col] = df[col].astype(dtype)
                    except Exception:
                        pass
            df.to_sql(table, conn, if_exists="append", index=False)
        except Exception as e:
            errors.append(f"{table}: {e}")

    conn.commit()
    conn.close()
    return errors


def execute_query(query: str):
    try:
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df, None
    except Exception as e:
        return None, str(e)


def get_sql_from_gemini(user_query: str, api_key: str):
    client = genai.Client(api_key=api_key.strip())
    contents = f"{SYSTEM_PROMPT}\n\nUser query: {user_query}"
    response = client.models.generate_content(model="gemini-2.5-flash-lite", contents=contents)
    raw = response.text.replace("```json", "").replace("```", "").strip()
    return json.loads(raw)


def detect_outliers(df: pd.DataFrame):
    numeric_df = df.select_dtypes(include=["number"])
    report = {}
    for col in numeric_df.columns:
        q1, q3 = df[col].quantile(0.25), df[col].quantile(0.75)
        iqr = q3 - q1
        lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        outliers = df[(df[col] < lo) | (df[col] > hi)]
        if not outliers.empty:
            report[col] = {"count": len(outliers), "lower": lo, "upper": hi, "rows": outliers}
    return report


def build_chart(df: pd.DataFrame, user_query: str):
    cols = df.columns.tolist()
    if len(cols) < 2:
        return None
    agg = df.groupby(cols[0])[cols[1]].sum().reset_index()
    agg = agg.sort_values(by=cols[1], ascending=False).head(20)
    fig = px.bar(agg, x=cols[0], y=cols[1],
                 title=f"Top Results — {user_query}",
                 color=cols[1], color_continuous_scale="Blues")
    fig.update_layout(xaxis_tickangle=-35, height=420)
    return fig

# ─────────────────────────────────────────────
# INITIALISE DB
# ─────────────────────────────────────────────
db_errors = setup_database()
if db_errors:
    st.warning("⚠️ Some tables may not have loaded:\n" + "\n".join(db_errors))

# ─────────────────────────────────────────────
# QUERY HISTORY
# ─────────────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = []

# ─────────────────────────────────────────────
# SAMPLE QUERIES
# ─────────────────────────────────────────────
SAMPLE_QUERIES = [
    "Show top 5 customers by total spending",
    "What is the average price of products in each category?",
    "Show order count by country from highest to lowest",
    "Most popular products by total sales quantity",
    "Which country has the least total sales?",
    "Average number of orders per day per country",
    "Product with highest sales last month",
    "Rank countries by total revenue",
]

# ─────────────────────────────────────────────
# MAIN UI
# ─────────────────────────────────────────────
col1, col2 = st.columns([3, 1])

with col1:
    user_query = st.text_input(
        "Ask a question about your e-commerce data",
        placeholder="e.g. Show top 5 customers by total spending",
        label_visibility="collapsed",
    )

with col2:
    run_btn = st.button("🔍 Run Query", use_container_width=True, type="primary")

st.write("**💡 Try a sample:**")
sample_cols = st.columns(4)
for i, sq in enumerate(SAMPLE_QUERIES):
    if sample_cols[i % 4].button(sq, key=f"sample_{i}", use_container_width=True):
        user_query = sq
        run_btn = True

# ─────────────────────────────────────────────
# EXECUTION
# ─────────────────────────────────────────────
if run_btn and user_query.strip():
    if not api_key:
        st.error("Please enter your Google Gemini API Key in the sidebar.")
    else:
        with st.spinner("Generating SQL with Gemini…"):
            try:
                result = get_sql_from_gemini(user_query, api_key)
            except Exception as e:
                st.error(f"Gemini API error: {e}")
                st.stop()

        status = result.get("status")
        response = result.get("response", "")

        if status == "clarification_needed":
            st.info(f"🤔 **Clarification needed:** {response}")

        elif status == "error":
            st.error(f"❌ {response}")

        elif status == "success":
            st.success("✅ SQL generated successfully")

            with st.expander("📝 Generated SQL", expanded=True):
                st.code(response, language="sql")

            df, err = execute_query(response)

            if err:
                st.error(f"SQL execution error: {err}")
            elif df is None or df.empty:
                st.warning("Query ran successfully but returned no rows.")
            else:
                # Tabs: Results | Chart | Stats | Outliers
                tab1, tab2, tab3, tab4 = st.tabs(["📋 Results", "📊 Chart", "📈 Statistics", "🚨 Outliers"])

                with tab1:
                    st.dataframe(df, use_container_width=True, height=350)
                    st.caption(f"{len(df)} rows × {len(df.columns)} columns")

                with tab2:
                    fig = build_chart(df, user_query)
                    if fig:
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info("Need at least 2 columns for a chart.")

                with tab3:
                    num_df = df.select_dtypes(include=["number"])
                    if not num_df.empty:
                        st.dataframe(num_df.describe().loc[["mean", "max", "min", "std"]].round(2),
                                     use_container_width=True)
                    else:
                        st.info("No numeric columns to summarise.")

                with tab4:
                    outlier_report = detect_outliers(df)
                    if outlier_report:
                        for col, info in outlier_report.items():
                            st.warning(f"**{col}** — {info['count']} outliers "
                                       f"(outside {info['lower']:.2f} – {info['upper']:.2f})")
                            st.dataframe(info["rows"], use_container_width=True)
                    else:
                        st.success("No outliers detected in numeric columns.")

                # save to history
                st.session_state.history.append({
                    "query": user_query,
                    "sql": response,
                    "rows": len(df),
                })

# ─────────────────────────────────────────────
# QUERY HISTORY PANEL
# ─────────────────────────────────────────────
if st.session_state.history:
    with st.expander(f"🕑 Query History ({len(st.session_state.history)})"):
        for i, item in enumerate(reversed(st.session_state.history), 1):
            st.markdown(f"**{i}. {item['query']}** — *{item['rows']} rows*")
            st.code(item["sql"], language="sql")
