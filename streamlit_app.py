# -*- coding: utf-8 -*-
"""
streamlit_app.py — Entry Point Aplikasi Sistem Quotation
Aplikasi multipage Streamlit untuk otomatisasi Purchase Order / Quotation.
"""

import streamlit as st
from database import init_db, get_barang_count

# ============================================================
# KONFIGURASI HALAMAN
# ============================================================
st.set_page_config(
    page_title="Sistem Quotation — PT Daikin",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# INISIALISASI DATABASE (Hanya sekali saat pertama kali)
# ============================================================
if "db_initialized" not in st.session_state:
    init_db()
    st.session_state.db_initialized = True

# ============================================================
# INISIALISASI SESSION STATE UNTUK KERANJANG
# ============================================================
if "cart" not in st.session_state:
    st.session_state.cart = []

if "admin_data" not in st.session_state:
    st.session_state.admin_data = {}

# ============================================================
# CUSTOM CSS — Styling Premium untuk Aplikasi
# ============================================================
st.markdown("""
<style>
    /* ===== GLOBAL FONT & BACKGROUND ===== */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .stApp {
        font-family: 'Inter', sans-serif;
    }
    
    /* ===== SIDEBAR STYLING ===== */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0a1628 0%, #0f2748 50%, #122d54 100%);
    }
    
    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3,
    section[data-testid="stSidebar"] label {
        color: #e0e7ee !important;
    }

    section[data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,0.15);
    }
    
    /* ===== HEADER HERO ===== */
    .hero-header {
        background: linear-gradient(135deg, #003366 0%, #0a5c9e 50%, #0078d4 100%);
        padding: 28px 32px;
        border-radius: 16px;
        color: white;
        margin-bottom: 24px;
        box-shadow: 0 8px 32px rgba(0, 51, 102, 0.25);
        position: relative;
        overflow: hidden;
    }
    
    .hero-header::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -20%;
        width: 300px;
        height: 300px;
        background: radial-gradient(circle, rgba(255,255,255,0.08) 0%, transparent 70%);
        border-radius: 50%;
    }

    .hero-header h1 {
        font-size: 26px;
        font-weight: 700;
        margin: 0 0 4px 0;
        letter-spacing: -0.5px;
    }

    .hero-header p {
        font-size: 14px;
        opacity: 0.85;
        margin: 0;
        font-weight: 300;
    }

    /* ===== METRIC CARDS ===== */
    .metric-container {
        display: flex;
        gap: 16px;
        margin-bottom: 24px;
    }

    .metric-card {
        background: white;
        border: 1px solid #e8edf2;
        border-radius: 12px;
        padding: 20px 24px;
        flex: 1;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }

    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 16px rgba(0,0,0,0.08);
    }

    .metric-card .metric-value {
        font-size: 28px;
        font-weight: 700;
        color: #003366;
        line-height: 1;
    }

    .metric-card .metric-label {
        font-size: 12px;
        color: #6b7b8d;
        margin-top: 4px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    .metric-card .metric-icon {
        font-size: 20px;
        margin-bottom: 8px;
    }

    /* ===== NAVIGATION CARDS ===== */
    .nav-card {
        background: white;
        border: 1px solid #e8edf2;
        border-radius: 14px;
        padding: 28px;
        text-align: center;
        transition: all 0.3s ease;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    }

    .nav-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 24px rgba(0,51,102,0.12);
        border-color: #0078d4;
    }

    .nav-card .nav-icon {
        font-size: 42px;
        margin-bottom: 12px;
    }

    .nav-card .nav-title {
        font-size: 18px;
        font-weight: 600;
        color: #1a2a3a;
        margin-bottom: 6px;
    }

    .nav-card .nav-desc {
        font-size: 13px;
        color: #6b7b8d;
        line-height: 1.5;
    }
    
    /* ===== FOOTER ===== */
    .app-footer {
        text-align: center;
        padding: 20px 0;
        margin-top: 40px;
        border-top: 1px solid #e8edf2;
        color: #9aa5b4;
        font-size: 12px;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# SIDEBAR — Branding & Info
# ============================================================
with st.sidebar:
    st.markdown("## 📋 Sistem Quotation")
    st.markdown("**PT Daikin Airconditioning Indonesia**")
    st.markdown("---")
    
    # Info Database
    total_barang = get_barang_count()
    cart_count = len(st.session_state.cart)
    
    st.markdown(f"🗄️ Database: **{total_barang}** produk")
    st.markdown(f"🛒 Keranjang: **{cart_count}** item")
    st.markdown("---")
    st.markdown(
        "<small style='color: #8899aa;'>Gunakan menu navigasi di atas ↑<br/>"
        "untuk berpindah halaman.</small>",
        unsafe_allow_html=True
    )

# ============================================================
# HALAMAN UTAMA — Dashboard / Landing Page
# ============================================================

# Hero Header
st.markdown("""
<div class="hero-header">
    <h1>📋 Sistem Otomatisasi Quotation</h1>
    <p>PT Daikin Airconditioning Indonesia — Purchase Order & Quotation Management System</p>
</div>
""", unsafe_allow_html=True)

# Metric Cards
total_barang = get_barang_count()
cart_count = len(st.session_state.cart)
grand_total = sum(item.get("total_amount", 0) for item in st.session_state.cart)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-icon">🗄️</div>
        <div class="metric-value">{total_barang}</div>
        <div class="metric-label">Total Produk Database</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-icon">🛒</div>
        <div class="metric-value">{cart_count}</div>
        <div class="metric-label">Item di Keranjang</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    grand_total_formatted = f"Rp {grand_total:,.0f}".replace(",", ".") if grand_total > 0 else "Rp 0"
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-icon">💰</div>
        <div class="metric-value" style="font-size: 22px;">{grand_total_formatted}</div>
        <div class="metric-label">Grand Total Keranjang</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br/>", unsafe_allow_html=True)

# Navigation Cards
st.markdown("### 🧭 Menu Navigasi")
col_a, col_b = st.columns(2)

with col_a:
    st.markdown("""
    <div class="nav-card">
        <div class="nav-icon">📝</div>
        <div class="nav-title">Pembuatan Quotation</div>
        <div class="nav-desc">Buat quotation baru, pilih barang dari database, atur diskon, dan export ke PDF profesional.</div>
    </div>
    """, unsafe_allow_html=True)
    st.page_link("pages/1_Pembuatan_Quotation.py", label="➜ Buka Pembuatan Quotation", use_container_width=True)

with col_b:
    st.markdown("""
    <div class="nav-card">
        <div class="nav-icon">🗃️</div>
        <div class="nav-title">Kelola Database</div>
        <div class="nav-desc">Tambah, edit, atau hapus data barang. Lihat seluruh katalog produk Daikin Accessories.</div>
    </div>
    """, unsafe_allow_html=True)
    st.page_link("pages/2_Kelola_Database.py", label="➜ Buka Kelola Database", use_container_width=True)

# Footer
st.markdown("""
<div class="app-footer">
    © 2025 PT Daikin Airconditioning Indonesia — Quotation Automation System v1.0
</div>
""", unsafe_allow_html=True)
