streamlit>=1.38.0
google-genai>=0.3.0
pandas>=2.2.0
plotly>=5.22.0
import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import json
import re
from datetime import datetime, timedelta
import random

# Optional Google Gemini SDK import with graceful fallback
try:
    from google import genai
    from google.genai import types
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

# ==============================================================================
# 1. PAGE CONFIG & ELEGANT CUSTOM THEME (MIDNIGHT NAVY, EMERALD & WARM GOLD)
# ==============================================================================
st.set_page_config(
    page_title="NEOM | B2B MSME Digital Ecosystem",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Main background */
    .stApp {
        background: linear-gradient(135deg, #0B1120 0%, #0F172A 60%, #111827 100%);
        color: #F8FAFC;
    }

    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #090E1A;
        border-right: 1px solid rgba(148, 163, 184, 0.12);
    }

    /* Hero Banner */
    .neom-hero {
        background: linear-gradient(120deg, rgba(16, 185, 129, 0.14) 0%, rgba(14, 165, 233, 0.10) 50%, rgba(245, 158, 11, 0.10) 100%);
        border: 1px solid rgba(16, 185, 129, 0.28);
        border-radius: 16px;
        padding: 22px 28px;
        margin-bottom: 22px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
    }
    .neom-badge {
        display: inline-block;
        background: rgba(16, 185, 129, 0.18);
        color: #34D399;
        border: 1px solid rgba(52, 211, 153, 0.35);
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.6px;
        text-transform: uppercase;
        margin-bottom: 8px;
    }
    .neom-title {
        font-size: 32px;
        font-weight: 800;
        background: linear-gradient(90deg, #FFFFFF 0%, #34D399 55%, #FBBF24 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
        line-height: 1.2;
    }
    .neom-subtitle {
        color: #94A3B8;
        font-size: 15px;
        margin-top: 6px;
    }

    /* KPI Metric Cards */
    .kpi-card {
        background: rgba(30, 41, 59, 0.55);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(148, 163, 184, 0.15);
        border-radius: 14px;
        padding: 18px 20px;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        border-color: rgba(52, 211, 153, 0.45);
    }
    .kpi-label {
        font-size: 12px;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        font-weight: 600;
    }
    .kpi-value {
        font-size: 26px;
        font-weight: 800;
        color: #F8FAFC;
        margin: 6px 0 4px 0;
    }
    .kpi-delta-pos {
        font-size: 12px;
        color: #34D399;
        font-weight: 600;
    }
    .kpi-delta-warn {
        font-size: 12px;
        color: #FBBF24;
        font-weight: 600;
    }

    /* Section Card */
    .glass-card {
        background: rgba(30, 41, 59, 0.45);
        border: 1px solid rgba(148, 163, 184, 0.14);
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 16px;
    }

    /* Buttons */
    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    div[data-testid="stButton"] > button[kind="primary"] {
        background: linear-gradient(90deg, #10B981 0%, #059669 100%);
        color: #FFFFFF;
        border: none;
        box-shadow: 0 4px 14px rgba(16, 185, 129, 0.35);
    }
    div[data-testid="stButton"] > button[kind="primary"]:hover {
        box-shadow: 0 6px 20px rgba(16, 185, 129, 0.55);
        transform: translateY(-1px);
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: rgba(15, 23, 42, 0.6);
        padding: 6px;
        border-radius: 12px;
        border: 1px solid rgba(148, 163, 184, 0.12);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 16px;
        color: #94A3B8;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: rgba(16, 185, 129, 0.2) !important;
        color: #34D399 !important;
    }
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# 2. SQLITE DATABASE ENGINE & SEED DATA (NELLORE MSME ECOSYSTEM)
# ==============================================================================
DB_FILE = "neom_b2b.db"

def get_connection():
    return sqlite3.connect(DB_FILE, check_same_thread=False)

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # Suppliers Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS suppliers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE,
        category TEXT,
        location TEXT,
        rating REAL,
        delivery_time TEXT,
        verified INTEGER,
        min_order INTEGER,
        contact TEXT
    )
    """)

    # Products / Distributor Catalog Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS supplier_catalog (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_name TEXT,
        brand TEXT,
        category TEXT,
        unit TEXT,
        supplier_name TEXT,
        unit_price REAL,
        mrp REAL,
        stock_available INTEGER
    )
    """)

    # Retailer Inventory Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS inventory (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_name TEXT UNIQUE,
        category TEXT,
        unit TEXT,
        current_stock REAL,
        reorder_level REAL,
        avg_cost_price REAL,
        last_updated TEXT
    )
    """)

    # B2B Orders Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id TEXT PRIMARY KEY,
        order_date TEXT,
        supplier_name TEXT,
        items_summary TEXT,
        total_amount REAL,
        platform_fee REAL,
        status TEXT,
        notes TEXT
    )
    """)

    # Accounting Ledger Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS ledger (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tx_date TEXT,
        tx_type TEXT,
        description TEXT,
        amount REAL,
        payment_mode TEXT
    )
    """)

    # Seed Suppliers if empty
    cur.execute("SELECT COUNT(*) FROM suppliers")
    if cur.fetchone()[0] == 0:
        suppliers_data = [
            ("Sri Balaji Wholesale Depot", "Grains & Pulses", "Stonehousepet, Nellore", 4.9, "Same Day (4 hrs)", 1, 1500, "+91 98480 11223"),
            ("Penna Agro & Oil Distributors", "Edible Oils & Spices", "Trunk Road, Nellore", 4.7, "Same Day (6 hrs)", 1, 2000, "+91 98480 44556"),
            ("Simhapuri FMCG Agency", "Packaged Foods & Beverages", "Magunta Layout, Nellore", 4.8, "Next Morning", 1, 1000, "+91 98480 77889"),
            ("Coastal Hygiene & Home Care", "Cleaning & Personal Care", "Vedayapalem, Nellore", 4.5, "24 Hours", 1, 1200, "+91 98480 99001"),
            ("Nellore Direct Rice Mills", "Rice & Staples", "Kovur Road, Nellore", 4.9, "Same Day (3 hrs)", 1, 2500, "+91 98480 33221")
        ]
        cur.executemany("""
        INSERT INTO suppliers (name, category, location, rating, delivery_time, verified, min_order, contact)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, suppliers_data)

    # Seed Catalog if empty
    cur.execute("SELECT COUNT(*) FROM supplier_catalog")
    if cur.fetchone()[0] == 0:
        catalog_data = [
            # Rice
            ("Sona Masoori Rice (25kg Bag)", "Nellore Gold", "Grains & Staples", "bag", "Nellore Direct Rice Mills", 1180.0, 1450.0, 120),
            ("Sona Masoori Rice (25kg Bag)", "Sri Chakra", "Grains & Staples", "bag", "Sri Balaji Wholesale Depot", 1220.0, 1450.0, 85),
            # Sunflower Oil
            ("Sunflower Oil (1L Pouch)", "Freedom", "Edible Oils", "litre", "Penna Agro & Oil Distributors", 114.0, 140.0, 400),
            ("Sunflower Oil (1L Pouch)", "Gold Drop", "Edible Oils", "litre", "Sri Balaji Wholesale Depot", 117.5, 140.0, 250),
            # Toor Dal
            ("Toor Dal Premium (1kg)", "Tata Sampann", "Pulses", "kg", "Sri Balaji Wholesale Depot", 142.0, 175.0, 300),
            ("Toor Dal Premium (1kg)", "FarmFresh", "Pulses", "kg", "Penna Agro & Oil Distributors", 136.0, 165.0, 210),
            # Sugar
            ("Refined White Sugar (1kg)", "Madhur", "Essentials", "kg", "Sri Balaji Wholesale Depot", 41.5, 52.0, 600),
            ("Refined White Sugar (1kg)", "Simhapuri Mills", "Essentials", "kg", "Nellore Direct Rice Mills", 40.0, 50.0, 500),
            # Tea Powder
            ("Red Label Tea (500g Pack)", "Brooke Bond", "Beverages", "pack", "Simhapuri FMCG Agency", 215.0, 260.0, 180),
            ("3 Roses Dust Tea (500g Pack)", "Brooke Bond", "Beverages", "pack", "Sri Balaji Wholesale Depot", 245.0, 290.0, 150),
            # Detergent
            ("Surf Excel Quick Wash (1kg)", "HUL", "Home Care", "kg", "Coastal Hygiene & Home Care", 178.0, 215.0, 220),
            ("Surf Excel Quick Wash (1kg)", "HUL", "Home Care", "kg", "Simhapuri FMCG Agency", 182.0, 215.0, 140),
            # Atta
            ("Aashirvaad Shudh Chakki Atta (5kg)", "ITC", "Grains & Staples", "pack", "Simhapuri FMCG Agency", 228.0, 275.0, 160),
            ("Aashirvaad Shudh Chakki Atta (5kg)", "ITC", "Grains & Staples", "pack", "Sri Balaji Wholesale Depot", 232.0, 275.0, 110),
            # Biscuits
            ("Parle-G Gold Biscuits (Carton 24p)", "Parle", "Snacks", "carton", "Simhapuri FMCG Agency", 210.0, 240.0, 95)
        ]
        cur.executemany("""
        INSERT INTO supplier_catalog (product_name, brand, category, unit, supplier_name, unit_price, mrp, stock_available)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, catalog_data)

    # Seed Retailer Inventory if empty
    cur.execute("SELECT COUNT(*) FROM inventory")
    if cur.fetchone()[0] == 0:
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        inv_data = [
            ("Sona Masoori Rice (25kg Bag)", "Grains & Staples", "bag", 4.0, 10.0, 1180.0, now_str),
            ("Sunflower Oil (1L Pouch)", "Edible Oils", "litre", 12.0, 25.0, 114.0, now_str),
            ("Toor Dal Premium (1kg)", "Pulses", "kg", 28.0, 15.0, 136.0, now_str),
            ("Refined White Sugar (1kg)", "Essentials", "kg", 8.0, 20.0, 40.0, now_str),
            ("Red Label Tea (500g Pack)", "Beverages", "pack", 19.0, 10.0, 215.0, now_str),
            ("Surf Excel Quick Wash (1kg)", "Home Care", "kg", 6.0, 12.0, 178.0, now_str),
            ("Aashirvaad Shudh Chakki Atta (5kg)", "Grains & Staples", "pack", 14.0, 10.0, 228.0, now_str)
        ]
        cur.executemany("""
        INSERT INTO inventory (product_name, category, unit, current_stock, reorder_level, avg_cost_price, last_updated)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, inv_data)

    # Seed Initial Orders if empty
    cur.execute("SELECT COUNT(*) FROM orders")
    if cur.fetchone()[0] == 0:
        d1 = (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d %H:%M")
        d2 = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d %H:%M")
        orders_data = [
            ("NEOM-8401", d1, "Nellore Direct Rice Mills", "10x Sona Masoori Rice (25kg Bag)", 11800.0, 10.0, "Delivered", "Verified digital invoice #INV-902"),
            ("NEOM-8402", d2, "Penna Agro & Oil Distributors", "30x Sunflower Oil (1L Pouch), 15x Toor Dal Premium (1kg)", 5460.0, 10.0, "In Transit", "Dispatched via Auto-Van AP26-TB-4412")
        ]
        cur.executemany("""
        INSERT INTO orders (order_id, order_date, supplier_name, items_summary, total_amount, platform_fee, status, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, orders_data)

    # Seed Accounting Ledger if empty
    cur.execute("SELECT COUNT(*) FROM ledger")
    if cur.fetchone()[0] == 0:
        ledger_data = [
            ((datetime.now() - timedelta(days=4)).strftime("%Y-%m-%d"), "Sales Revenue", "Daily Retail Counter POS & UPI Sales", 18450.0, "UPI / Cash"),
            ((datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d"), "Sales Revenue", "Daily Retail Counter POS & UPI Sales", 21200.0, "UPI / Cash"),
            ((datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d"), "B2B Purchase", "Order NEOM-8401 - Nellore Direct Rice Mills", 11810.0, "NEOM B2B UPI"),
            ((datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d"), "Sales Revenue", "Daily Retail Counter POS & UPI Sales", 19600.0, "UPI / Cash"),
            ((datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d"), "B2B Purchase", "Order NEOM-8402 - Penna Agro & Oil Distributors", 5470.0, "NEOM B2B UPI"),
            ((datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d"), "Sales Revenue", "Daily Retail Counter POS & UPI Sales", 23800.0, "UPI / Cash"),
            (datetime.now().strftime("%Y-%m-%d"), "Operating Expense", "Shop Electricity & Cold Storage Maintenance", 1450.0, "UPI")
        ]
        cur.executemany("""
        INSERT INTO ledger (tx_date, tx_type, description, amount, payment_mode)
        VALUES (?, ?, ?, ?, ?)
        """, ledger_data)

    conn.commit()
    conn.close()

init_db()

# ==============================================================================
# 3. AI SMART ORDERING ENGINE (GEMINI + DETERMINISTIC FALLBACK)
# ==============================================================================
def get_catalog_df():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM supplier_catalog", conn)
    conn.close()
    return df

def parse_order_with_ai(raw_text: str, api_key: str):
    """
    Uses Google Gemini 2.5 Flash to map messy natural-language kirana lists
    to structured catalog items. Falls back to an intelligent local parser if
    no API key is supplied so the hackathon demo never fails.
    """
    catalog_df = get_catalog_df()
    unique_products = catalog_df["product_name"].unique().tolist()

    if api_key and GEMINI_AVAILABLE:
        try:
            client = genai.Client(api_key=api_key)
            prompt = f"""
            You are the AI procurement engine for NEOM, an Indian B2B MSME platform in Nellore.
            Convert the retailer's raw unstructured text (which may contain typos, Hinglish, Telugu words like 'biyyam' for rice, 'pappu' for dal, 'nune' for oil, 'panchadara' for sugar, or shorthand) into a clean JSON list of matched catalog items.

            Available Catalog Product Names:
            {json.dumps(unique_products)}

            Retailer Input:
            "{raw_text}"

            Return ONLY a valid JSON array of objects with exact keys:
            - "matched_product": must be one of the exact strings from Available Catalog Product Names
            - "quantity": integer or float (default 1 if unspecified)
            - "raw_phrase": the snippet from user input
            - "confidence": string ("High" or "Medium")
            """
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.1
                )
            )
            parsed = json.loads(response.text)
            if isinstance(parsed, list) and len(parsed) > 0:
                return parsed, "Gemini 2.5 Flash AI"
        except Exception as e:
            st.warning(f"Gemini API notice ({str(e)[:80]}...). Switched seamlessly to Built-in Local NLP Engine.")

    # Smart Built-in NLP Fallback (handles English, Hinglish & Telugu keywords)
    keyword_map = {
        "rice": "Sona Masoori Rice (25kg Bag)",
        "sona": "Sona Masoori Rice (25kg Bag)",
        "biyyam": "Sona Masoori Rice (25kg Bag)",
        "chawal": "Sona Masoori Rice (25kg Bag)",
        "oil": "Sunflower Oil (1L Pouch)",
        "sunflower": "Sunflower Oil (1L Pouch)",
        "nune": "Sunflower Oil (1L Pouch)",
        "tel": "Sunflower Oil (1L Pouch)",
        "dal": "Toor Dal Premium (1kg)",
        "toor": "Toor Dal Premium (1kg)",
        "pappu": "Toor Dal Premium (1kg)",
        "sugar": "Refined White Sugar (1kg)",
        "cheeni": "Refined White Sugar (1kg)",
        "panchadara": "Refined White Sugar (1kg)",
        "tea": "Red Label Tea (500g Pack)",
        "chai": "Red Label Tea (500g Pack)",
        "3 roses": "3 Roses Dust Tea (500g Pack)",
        "surf": "Surf Excel Quick Wash (1kg)",
        "detergent": "Surf Excel Quick Wash (1kg)",
        "atta": "Aashirvaad Shudh Chakki Atta (5kg)",
        "wheat": "Aashirvaad Shudh Chakki Atta (5kg)",
        "biscuit": "Parle-G Gold Biscuits (Carton 24p)",
        "parle": "Parle-G Gold Biscuits (Carton 24p)"
    }

    results = []
    lines = re.split(r'[,\n;]+', raw_text.lower())
    for line in lines:
        line = line.strip()
        if not line:
            continue
        qty_match = re.search(r'(\d+(\.\d+)?)', line)
        qty = float(qty_match.group(1)) if qty_match else 1.0
        if qty.is_integer():
            qty = int(qty)

        matched = None
        for kw, prod in keyword_map.items():
            if kw in line:
                matched = prod
                break

        if matched:
            results.append({
                "matched_product": matched,
                "quantity": qty,
                "raw_phrase": line,
                "confidence": "High"
            })

    return results, "NEOM Built-in NLP Engine"

# ==============================================================================
# 4. SIDEBAR: STORE PROFILE, GEMINI KEY & REVENUE MODEL SIMULATOR
# ==============================================================================
with st.sidebar:
    st.markdown("### ⚡ NEOM B2B OS")
    st.caption("Phase 1 Pilot: **Nellore District, AP**")

    st.markdown("---")
    st.markdown("**🏪 Active MSME Profile**")
    store_name = st.text_input("Business Name", value="Sri Venkateswara Kirana & General Stores")
    store_loc = st.selectbox("Cluster Zone", ["Stonehousepet, Nellore", "Trunk Road, Nellore", "Magunta Layout, Nellore", "Kovur, Nellore"])

    st.markdown("---")
    st.markdown("**🤖 AI Engine Configuration**")
    gemini_key = st.text_input(
        "Google Gemini API Key (Optional)",
        type="password",
        placeholder="Paste AIza... key here",
        help="Get a free key at aistudio.google.com. If left blank, NEOM uses its built-in local NLP parser."
    )
    if gemini_key:
        st.success("Gemini 2.5 Flash Connected")
    else:
        st.info("Running in Hybrid Offline-Ready NLP Mode")

    st.markdown("---")
    st.markdown("**💰 NEOM Sustainability Model**")
    st.caption("Zero Onboarding Fee • ₹10 flat or 1% micro-fee per order")
    fee_mode = st.radio("Commission Mode", ["₹10 Flat Micro-Fee", "1% Transaction Commission"], index=0)

    st.markdown("---")
    st.caption("Built by **Syed Kahja Moin** • Prompt Wars Narayana! 2026")

# ==============================================================================
# 5. HERO HEADER & LIVE EXECUTIVE METRICS
# ==============================================================================
st.markdown(f"""
<div class="neom-hero">
    <div class="neom-badge">🚀 Live B2B MSME Digitalisation Ecosystem • {store_loc}</div>
    <h1 class="neom-title">NEOM – Unified Business Operating System</h1>
    <p class="neom-subtitle">
        Logged in as <strong>{store_name}</strong> &nbsp;|&nbsp; Replacing phone calls & handwritten parchi lists with AI-assisted ordering, live distributor price discovery, and automated stock sync.
    </p>
</div>
""", unsafe_allow_html=True)

# Fetch live metrics from SQLite
conn = get_connection()
inv_df = pd.read_sql_query("SELECT * FROM inventory", conn)
orders_df = pd.read_sql_query("SELECT * FROM orders ORDER BY order_date DESC", conn)
ledger_df = pd.read_sql_query("SELECT * FROM ledger", conn)
suppliers_df = pd.read_sql_query("SELECT * FROM suppliers", conn)
conn.close()

low_stock_df = inv_df[inv_df["current_stock"] <= inv_df["reorder_level"]]
total_sales = ledger_df[ledger_df["tx_type"] == "Sales Revenue"]["amount"].sum()
total_purchases = ledger_df[ledger_df["tx_type"] == "B2B Purchase"]["amount"].sum()
inv_valuation = (inv_df["current_stock"] * inv_df["avg_cost_price"]).sum()

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Stock Valuation</div>
        <div class="kpi-value">₹{inv_valuation:,.0f}</div>
        <div class="kpi-delta-pos">● {len(inv_df)} Active SKUs Synced</div>
    </div>
    """, unsafe_allow_html=True)
with col2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Low-Stock Alerts</div>
        <div class="kpi-value">{len(low_stock_df)} Items</div>
        <div class="kpi-delta-warn">▲ Needs Instant Restock</div>
    </div>
    """, unsafe_allow_html=True)
with col3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Weekly Retail Sales</div>
        <div class="kpi-value">₹{total_sales:,.0f}</div>
        <div class="kpi-delta-pos">↑ +14.2% vs Last Week</div>
    </div>
    """, unsafe_allow_html=True)
with col4:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Verified Distributors</div>
        <div class="kpi-value">{len(suppliers_df)} Local</div>
        <div class="kpi-delta-pos">● Avg Delivery: 4.5 Hrs</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")

# ==============================================================================
# 6. MAIN NAVIGATION TABS (ALL 6 CORE PILLARS FROM PITCH DECK)
# ==============================================================================
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🤖 AI Smart Ordering & Price Compare",
    "📦 Smart Inventory & Auto-Replenish",
    "🚚 Live Order Tracking & Disputes",
    "🏪 Verified Nellore Distributors",
    "📊 Digital Accounting & NEOM Impact"
])

# ------------------------------------------------------------------------------
# TAB 1: AI SMART ORDERING + SUPPLIER PRICE COMPARISON + ONE-CLICK CHECKOUT
# ------------------------------------------------------------------------------
with tab1:
    left_col, right_col = st.columns([1.15, 1.35], gap="large")

    with left_col:
        st.subheader("1. Enter Unstructured Requirement List")
        st.caption("Type naturally in English, Hinglish, or Telugu terms—just like a WhatsApp message or handwritten parchi.")

        sample_btn_col1, sample_btn_col2 = st.columns(2)
        if sample_btn_col1.button("📋 Load Kirana Sample List", use_container_width=True):
            st.session_state["raw_order_input"] = (
                "10 bags sona masoori rice,\n"
                "30 litre sunflower oil,\n"
                "25 kg toor dal,\n"
                "40 kg sugar,\n"
                "12 pack red label tea,\n"
                "15 kg surf excel"
            )
        if sample_btn_col2.button("🗣️ Load Multilingual Sample", use_container_width=True):
            st.session_state["raw_order_input"] = (
                "8 bags biyyam, 20 lit nune, 15 kg pappu, 25 kg panchadara, 10 pack atta"
            )

        raw_input = st.text_area(
            "Product List / Voice-to-Text Input",
            value=st.session_state.get(
                "raw_order_input",
                "8 bags sona masoori rice, 25 litre sunflower oil, 15 kg toor dal, 30 kg sugar"
            ),
            height=165,
            label_visibility="collapsed"
        )

        if st.button("✨ Process List with NEOM AI", type="primary", use_container_width=True):
            with st.spinner("AI extracting SKUs, quantities & comparing Nellore distributor rates..."):
                parsed_items, engine_used = parse_order_with_ai(raw_input, gemini_key)
                st.session_state["parsed_items"] = parsed_items
                st.session_state["engine_used"] = engine_used

    with right_col:
        st.subheader("2. Best-Price Distributor Comparison & Digital Cart")

        if "parsed_items" in st.session_state and st.session_state["parsed_items"]:
            st.success(f"Extracted **{len(st.session_state['parsed_items'])} structured items** via **{st.session_state['engine_used']}**")
            catalog_df = get_catalog_df()

            cart_rows = []
            total_savings = 0.0

            for idx, item in enumerate(st.session_state["parsed_items"]):
                prod_name = item["matched_product"]
                qty = item["quantity"]
                matches = catalog_df[catalog_df["product_name"] == prod_name].sort_values(by="unit_price")

                if not matches.empty:
                    best_offer = matches.iloc[0]
                    highest_price = matches["unit_price"].max()
                    saving_per_unit = max(0.0, highest_price - best_offer["unit_price"])
                    line_saving = saving_per_unit * qty
                    total_savings += line_saving

                    # Let user toggle distributor if multiple exist
                    supplier_options = [
                        f"{row['supplier_name']} — ₹{row['unit_price']:.0f}/{row['unit']} ({row['brand']})"
                        for _, row in matches.iterrows()
                    ]
                    selected_option = st.selectbox(
                        f"**{prod_name}** (Qty: {qty} {best_offer['unit']})",
                        options=supplier_options,
                        key=f"sup_select_{idx}"
                    )
                    chosen_supplier = selected_option.split(" — ")[0]
                    chosen_row = matches[matches["supplier_name"] == chosen_supplier].iloc[0]
                    subtotal = chosen_row["unit_price"] * qty

                    cart_rows.append({
                        "Product": prod_name,
                        "Brand": chosen_row["brand"],
                        "Supplier": chosen_supplier,
                        "Qty": qty,
                        "Unit Price (₹)": chosen_row["unit_price"],
                        "Subtotal (₹)": subtotal
                    })

            if cart_rows:
                cart_df = pd.DataFrame(cart_rows)
                st.dataframe(cart_df, use_container_width=True, hide_index=True)

                goods_total = cart_df["Subtotal (₹)"].sum()
                platform_fee = 10.0 if fee_mode == "₹10 Flat Micro-Fee" else round(goods_total * 0.01, 2)
                grand_total = goods_total + platform_fee

                m1, m2, m3 = st.columns(3)
                m1.metric("Goods Value", f"₹{goods_total:,.2f}")
                m2.metric("Price Compare Savings", f"₹{total_savings:,.2f}", delta="Best Rate Locked")
                m3.metric("Total Payable", f"₹{grand_total:,.2f}", delta=f"Incl. ₹{platform_fee:.0f} NEOM fee")

                if st.button("🚀 Place Digital B2B Order & Auto-Sync Stock", type="primary", use_container_width=True):
                    conn = get_connection()
                    cur = conn.cursor()
                    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
                    today_str = datetime.now().strftime("%Y-%m-%d")

                    # Group orders by supplier cleanly
                    for supplier, grp in cart_df.groupby("Supplier"):
                        oid = f"NEOM-{random.randint(8500, 9999)}"
                        sup_total = grp["Subtotal (₹)"].sum()
                        sup_fee = 10.0 if fee_mode == "₹10 Flat Micro-Fee" else round(sup_total * 0.01, 2)
                        summary = ", ".join([f"{int(r['Qty'])}x {r['Product']}" for _, r in grp.iterrows()])

                        cur.execute("""
                        INSERT INTO orders (order_id, order_date, supplier_name, items_summary, total_amount, platform_fee, status, notes)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """, (oid, now_str, supplier, summary, sup_total, sup_fee, "Confirmed", "AI Smart Order • Instant Digital PO"))

                        cur.execute("""
                        INSERT INTO ledger (tx_date, tx_type, description, amount, payment_mode)
                        VALUES (?, ?, ?, ?, ?)
                        """, (today_str, "B2B Purchase", f"Order {oid} - {supplier}", sup_total + sup_fee, "NEOM B2B UPI"))

                    # Auto-update Retailer Inventory
                    for _, r in cart_df.iterrows():
                        cur.execute("""
                        UPDATE inventory
                        SET current_stock = current_stock + ?, avg_cost_price = ?, last_updated = ?
                        WHERE product_name = ?
                        """, (r["Qty"], r["Unit Price (₹)"], now_str, r["Product"]))

                    conn.commit()
                    conn.close()
                    st.balloons()
                    st.success("✅ Digital PO sent to distributors, Inventory automatically incremented, and Accounting Ledger updated!")
                    del st.session_state["parsed_items"]
                    st.rerun()
        else:
            st.info("👈 Click **'Process List with NEOM AI'** on the left to convert raw text into live distributor price comparisons.")

# ------------------------------------------------------------------------------
# TAB 2: SMART INVENTORY & REPLENISHMENT ALERTS
# ------------------------------------------------------------------------------
with tab2:
    st.subheader("📦 Real-Time Store Inventory & Auto-Replenishment")

    if not low_stock_df.empty:
        st.warning(f"⚠️ **{len(low_stock_df)} items** have fallen below minimum safety threshold and require replenishment.")
        if st.button("⚡ One-Click Send All Low-Stock Items to AI Order Cart"):
            auto_lines = []
            for _, row in low_stock_df.iterrows():
                needed = int(max(10, (row["reorder_level"] * 2) - row["current_stock"]))
                auto_lines.append(f"{needed} {row['unit']} {row['product_name']}")
            st.session_state["raw_order_input"] = ",\n".join(auto_lines)
            st.success("Low-stock replenishment list loaded! Switch to Tab 1 and click 'Process List with NEOM AI'.")

    conn = get_connection()
    live_inv = pd.read_sql_query("SELECT * FROM inventory", conn)
    conn.close()

    live_inv["Status"] = live_inv.apply(
        lambda r: "🔴 Reorder Now" if r["current_stock"] <= r["reorder_level"] else "🟢 Healthy",
        axis=1
    )
    live_inv["Stock Value (₹)"] = live_inv["current_stock"] * live_inv["avg_cost_price"]

    st.dataframe(
        live_inv[["product_name", "category", "current_stock", "reorder_level", "unit", "avg_cost_price", "Stock Value (₹)", "Status", "last_updated"]],
        use_container_width=True,
        hide_index=True
    )

    st.markdown("#### Simulate Daily Retail Counter Sale (Auto-Deduct Stock & Record Revenue)")
    s_col1, s_col2, s_col3 = st.columns([2, 1, 1])
    sold_item = s_col1.selectbox("Select Sold SKU", live_inv["product_name"].tolist())
    sold_qty = s_col2.number_input("Quantity Sold", min_value=1, max_value=100, value=2)
    if s_col3.button("Record Retail Sale", use_container_width=True):
        conn = get_connection()
        cur = conn.cursor()
        row = live_inv[live_inv["product_name"] == sold_item].iloc[0]
        new_stock = max(0.0, row["current_stock"] - sold_qty)
        sale_value = round(sold_qty * row["avg_cost_price"] * 1.18, 2)  # 18% retail margin
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        today_str = datetime.now().strftime("%Y-%m-%d")

        cur.execute("UPDATE inventory SET current_stock = ?, last_updated = ? WHERE product_name = ?", (new_stock, now_str, sold_item))
        cur.execute("INSERT INTO ledger (tx_date, tx_type, description, amount, payment_mode) VALUES (?, ?, ?, ?, ?)",
                    (today_str, "Sales Revenue", f"Retail Sale: {sold_qty}x {sold_item}", sale_value, "Customer UPI"))
        conn.commit()
        conn.close()
        st.success(f"Recorded ₹{sale_value:,.2f} sale & deducted {sold_qty} {row['unit']} from inventory!")
        st.rerun()

# ------------------------------------------------------------------------------
# TAB 3: DIGITAL ORDER TRACKING & COMPLAINT RESOLUTION
# ------------------------------------------------------------------------------
with tab3:
    st.subheader("🚚 B2B Order Lifecycle & Supplier Communication")
    conn = get_connection()
    all_orders = pd.read_sql_query("SELECT * FROM orders ORDER BY order_date DESC", conn)
    conn.close()

    st.dataframe(all_orders, use_container_width=True, hide_index=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Update Live Delivery Status")
        target_oid = st.selectbox("Select Order ID", all_orders["order_id"].tolist())
        new_status = st.selectbox("New Status", ["Confirmed", "Packed by Distributor", "In Transit", "Delivered", "Issue Raised"])
        if st.button("Update Order Status", use_container_width=True):
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("UPDATE orders SET status = ? WHERE order_id = ?", (new_status, target_oid))
            conn.commit()
            conn.close()
            st.success(f"Order {target_oid} updated to {new_status}")
            st.rerun()

    with c2:
        st.markdown("#### Raise Supplier Ticket / Quality Dispute")
        disp_oid = st.selectbox("Order Reference", all_orders["order_id"].tolist(), key="disp_oid")
        issue_txt = st.text_input("Describe Issue", placeholder="e.g., 1 rice bag seal torn during unloading")
        if st.button("Log Digital Dispute Ticket", use_container_width=True):
            if issue_txt.strip():
                conn = get_connection()
                cur = conn.cursor()
                cur.execute("UPDATE orders SET status = 'Dispute Open', notes = ? WHERE order_id = ?", (f"Ticket: {issue_txt}", disp_oid))
                conn.commit()
                conn.close()
                st.warning(f"Dispute logged for {disp_oid}. Distributor notified immediately.")
                st.rerun()

# ------------------------------------------------------------------------------
# TAB 4: VERIFIED NELLORE SUPPLIERS & FULL CATALOG
# ------------------------------------------------------------------------------
with tab4:
    st.subheader("🏪 Verified Wholesalers & Distributors (Nellore Cluster)")
    st.dataframe(suppliers_df, use_container_width=True, hide_index=True)

    st.markdown("#### Transparent Multi-Brand Rate Card")
    cat_df = get_catalog_df()
    cat_df["Retailer Margin (%)"] = (((cat_df["mrp"] - cat_df["unit_price"]) / cat_df["mrp"]) * 100).round(1)
    st.dataframe(cat_df[["product_name", "brand", "supplier_name", "unit_price", "mrp", "Retailer Margin (%)", "stock_available"]], use_container_width=True, hide_index=True)

# ------------------------------------------------------------------------------
# TAB 5: DIGITAL ACCOUNTING, P&L ANALYTICS & SCALABILITY
# ------------------------------------------------------------------------------
with tab5:
    st.subheader("📊 Automated MSME Bookkeeping & Cashflow Analytics")

    conn = get_connection()
    led_df = pd.read_sql_query("SELECT * FROM ledger ORDER BY id DESC", conn)
    conn.close()

    sales_sum = led_df[led_df["tx_type"] == "Sales Revenue"]["amount"].sum()
    purch_sum = led_df[led_df["tx_type"] == "B2B Purchase"]["amount"].sum()
    exp_sum = led_df[led_df["tx_type"] == "Operating Expense"]["amount"].sum()
    net_cashflow = sales_sum - (purch_sum + exp_sum)

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Sales Inflow", f"₹{sales_sum:,.0f}")
    k2.metric("B2B Procurement Outflow", f"₹{purch_sum:,.0f}")
    k3.metric("Operating Expenses", f"₹{exp_sum:,.0f}")
    k4.metric("Net Operating Surplus", f"₹{net_cashflow:,.0f}")

    chart_col1, chart_col2 = st.columns([1.4, 1])
    with chart_col1:
        daily_summary = led_df.groupby(["tx_date", "tx_type"], as_index=False)["amount"].sum()
        fig = px.bar(
            daily_summary,
            x="tx_date",
            y="amount",
            color="tx_type",
            barmode="group",
            title="Daily Revenue vs B2B Procurement (₹ INR)",
            color_discrete_map={
                "Sales Revenue": "#10B981",
                "B2B Purchase": "#3B82F6",
                "Operating Expense": "#F59E0B"
            }
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#F8FAFC",
            xaxis_title="Date",
            yaxis_title="Amount (₹)"
        )
        st.plotly_chart(fig, use_container_width=True)

    with chart_col2:
        st.markdown("#### Phased Rollout & Revenue Projection")
        roadmap_df = pd.DataFrame({
            "Phase": ["Phase 1: Nellore Pilot", "Phase 2: Andhra Pradesh", "Phase 3: South India", "Phase 4: Pan-India MSME"],
            "Target MSMEs": ["500 Stores", "15,000 Stores", "1,20,000 Stores", "10,00,000+ Stores"],
            "Est. Monthly GMV": ["₹1.2 Cr", "₹36 Cr", "₹280 Cr", "₹2,400+ Cr"]
        })
        st.dataframe(roadmap_df, use_container_width=True, hide_index=True)

    st.markdown("#### Complete Digital Audit Ledger")
    st.dataframe(led_df, use_container_width=True, hide_index=True)
pip install -r requirements.txt
streamlit run app.py
