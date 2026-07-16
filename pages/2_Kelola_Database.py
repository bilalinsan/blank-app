# -*- coding: utf-8 -*-
"""
pages/2_Kelola_Database.py — Halaman Kelola Database Barang
Fitur CRUD: Tampilkan semua barang, tambah baru, edit, dan hapus.
"""

import streamlit as st
import pandas as pd
from database import (
    init_db, get_all_barang, get_barang_by_id,
    add_barang, update_barang, delete_barang,
    get_all_kategori, get_barang_count
)

# ============================================================
# KONFIGURASI HALAMAN
# ============================================================
st.set_page_config(
    page_title="Kelola Database — Sistem Quotation",
    page_icon="🗃️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inisialisasi database
if "db_initialized" not in st.session_state:
    init_db()
    st.session_state.db_initialized = True

# ============================================================
# CUSTOM CSS
# ============================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .stApp { font-family: 'Inter', sans-serif; }
    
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

    .page-header {
        background: linear-gradient(135deg, #1a4731 0%, #1b6b44 50%, #22915e 100%);
        padding: 22px 28px;
        border-radius: 14px;
        color: white;
        margin-bottom: 20px;
        box-shadow: 0 6px 24px rgba(26, 71, 49, 0.25);
    }
    .page-header h2 { margin: 0; font-weight: 700; font-size: 22px; }
    .page-header p { margin: 4px 0 0 0; opacity: 0.8; font-size: 13px; }

    .section-title {
        font-size: 16px;
        font-weight: 600;
        color: #1a4731;
        border-bottom: 2px solid #22915e;
        padding-bottom: 6px;
        margin-bottom: 16px;
    }

    .stat-badge {
        display: inline-block;
        background: #e8f5e9;
        color: #1b6b44;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 13px;
        font-weight: 600;
    }

    .form-card {
        background: #f7faf8;
        border: 1px solid #d4e8da;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 16px;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# SIDEBAR
# ============================================================
with st.sidebar:
    st.markdown("## 🗃️ Kelola Database")
    st.markdown("**Manajemen Data Barang**")
    st.markdown("---")
    
    total = get_barang_count()
    st.markdown(f"🗄️ Total Barang: **{total}** item")
    
    # Daftar kategori
    kategori_list = get_all_kategori()
    if kategori_list:
        st.markdown("---")
        st.markdown("### 📂 Kategori")
        for kat in kategori_list:
            st.markdown(f"• {kat}")

# ============================================================
# MAIN CONTENT
# ============================================================

# Page Header
st.markdown("""
<div class="page-header">
    <h2>🗃️ Kelola Database Barang</h2>
    <p>Tambah, edit, atau hapus data barang. Kelola seluruh katalog produk Daikin Accessories.</p>
</div>
""", unsafe_allow_html=True)

# ============================================================
# SECTION 1: TAMPILKAN DATA BARANG
# ============================================================
st.markdown('<div class="section-title">📊 Data Barang</div>', unsafe_allow_html=True)

all_barang = get_all_barang()

if all_barang:
    # Konversi ke DataFrame untuk ditampilkan
    df = pd.DataFrame(all_barang)
    df = df.rename(columns={
        "id": "ID",
        "kategori": "Kategori",
        "model": "Model",
        "deskripsi": "Deskripsi",
        "pricelist": "Pricelist (Rp)",
        "ukuran": "Ukuran/M/Kg"
    })
    
    # Filter opsional
    filter_col1, filter_col2 = st.columns([1, 3])
    with filter_col1:
        kategori_filter = st.selectbox(
            "Filter Kategori:",
            ["Semua"] + get_all_kategori(),
            key="filter_kat"
        )
    with filter_col2:
        search_filter = st.text_input(
            "🔍 Cari Model/Deskripsi:",
            placeholder="Ketik untuk mencari...",
            key="filter_search"
        )
    
    df_filtered = df.copy()
    if kategori_filter != "Semua":
        df_filtered = df_filtered[df_filtered["Kategori"] == kategori_filter]
    if search_filter:
        mask = (
            df_filtered["Model"].str.contains(search_filter, case=False, na=False) |
            df_filtered["Deskripsi"].str.contains(search_filter, case=False, na=False)
        )
        df_filtered = df_filtered[mask]
    
    st.markdown(f'<span class="stat-badge">Menampilkan {len(df_filtered)} dari {len(df)} barang</span>', unsafe_allow_html=True)
    st.dataframe(
        df_filtered,
        use_container_width=True,
        height=400,
        hide_index=True,
        column_config={
            "ID": st.column_config.NumberColumn("ID", width="small"),
            "Pricelist (Rp)": st.column_config.NumberColumn("Pricelist (Rp)", format="Rp %,.0f"),
        }
    )
else:
    st.info("📭 Database kosong. Tambahkan barang baru menggunakan form di bawah, atau pastikan file Template.xlsx tersedia saat inisialisasi.")

# ============================================================
# SECTION 2: TAMBAH BARANG BARU
# ============================================================
st.markdown("---")
st.markdown('<div class="section-title">➕ Tambah Barang Baru</div>', unsafe_allow_html=True)

with st.form("form_tambah_barang", clear_on_submit=True):
    st.markdown('<div class="form-card">', unsafe_allow_html=True)
    
    add_col1, add_col2 = st.columns(2)
    
    with add_col1:
        new_kategori = st.text_input(
            "📂 Kategori *",
            placeholder="Contoh: Refrigerant, Pipe, Tools",
            key="new_kategori"
        )
        new_model = st.text_input(
            "🏷️ Model *",
            placeholder="Contoh: R410201",
            key="new_model"
        )
        new_deskripsi = st.text_input(
            "📝 Deskripsi *",
            placeholder="Contoh: Daikin Refrigerant R410A",
            key="new_deskripsi"
        )
    
    with add_col2:
        new_pricelist = st.number_input(
            "💰 Pricelist (Rp) *",
            min_value=0.0,
            value=0.0,
            step=1000.0,
            key="new_pricelist"
        )
        new_ukuran = st.text_input(
            "📏 Ukuran/M/Kg",
            value="1",
            placeholder="Contoh: 10, 30, 1.8",
            key="new_ukuran"
        )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    submitted_add = st.form_submit_button("✅ Tambah Barang", type="primary", use_container_width=True)
    
    if submitted_add:
        if not new_kategori or not new_model or not new_deskripsi or new_pricelist <= 0:
            st.error("❌ Semua field bertanda * wajib diisi dan Pricelist harus > 0!")
        else:
            new_id = add_barang(new_kategori.strip(), new_model.strip(), new_deskripsi.strip(), new_pricelist, new_ukuran.strip())
            st.success(f"✅ Barang **{new_model}** berhasil ditambahkan dengan ID {new_id}!")
            st.rerun()

# ============================================================
# SECTION 3: EDIT BARANG
# ============================================================
st.markdown("---")
st.markdown('<div class="section-title">✏️ Edit Barang</div>', unsafe_allow_html=True)

if all_barang:
    # Pilih barang yang akan diedit
    edit_options = {f"ID {b['id']}: [{b['model']}] {b['deskripsi'][:50]}": b['id'] for b in all_barang}
    
    selected_edit = st.selectbox(
        "Pilih barang yang akan diedit:",
        ["— Pilih Barang —"] + list(edit_options.keys()),
        key="edit_select"
    )
    
    if selected_edit and selected_edit != "— Pilih Barang —":
        edit_id = edit_options[selected_edit]
        edit_barang = get_barang_by_id(edit_id)
        
        if edit_barang:
            with st.form("form_edit_barang"):
                st.markdown('<div class="form-card">', unsafe_allow_html=True)
                
                edit_col1, edit_col2 = st.columns(2)
                
                with edit_col1:
                    edit_kategori = st.text_input("📂 Kategori", value=edit_barang["kategori"], key="edit_kategori")
                    edit_model = st.text_input("🏷️ Model", value=edit_barang["model"], key="edit_model")
                    edit_deskripsi = st.text_input("📝 Deskripsi", value=edit_barang["deskripsi"], key="edit_deskripsi")
                
                with edit_col2:
                    edit_pricelist = st.number_input("💰 Pricelist (Rp)", value=float(edit_barang["pricelist"]), step=1000.0, key="edit_pricelist")
                    edit_ukuran = st.text_input("📏 Ukuran/M/Kg", value=str(edit_barang["ukuran"]), key="edit_ukuran")
                
                st.markdown('</div>', unsafe_allow_html=True)
                
                submitted_edit = st.form_submit_button("💾 Simpan Perubahan", type="primary", use_container_width=True)
                
                if submitted_edit:
                    success = update_barang(
                        edit_id,
                        edit_kategori.strip(),
                        edit_model.strip(),
                        edit_deskripsi.strip(),
                        edit_pricelist,
                        edit_ukuran.strip()
                    )
                    if success:
                        st.success(f"✅ Barang ID {edit_id} berhasil diupdate!")
                        st.rerun()
                    else:
                        st.error("❌ Gagal mengupdate barang.")
else:
    st.info("Tidak ada barang untuk diedit.")

# ============================================================
# SECTION 4: HAPUS BARANG
# ============================================================
st.markdown("---")
st.markdown('<div class="section-title">🗑️ Hapus Barang</div>', unsafe_allow_html=True)

if all_barang:
    del_options = {f"ID {b['id']}: [{b['model']}] {b['deskripsi'][:50]}": b['id'] for b in all_barang}
    
    selected_del = st.selectbox(
        "Pilih barang yang akan dihapus:",
        ["— Pilih Barang —"] + list(del_options.keys()),
        key="del_select"
    )
    
    if selected_del and selected_del != "— Pilih Barang —":
        del_id = del_options[selected_del]
        del_barang = get_barang_by_id(del_id)
        
        if del_barang:
            st.warning(
                f"⚠️ Anda akan menghapus: **{del_barang['model']}** — {del_barang['deskripsi']} "
                f"(Pricelist: Rp {del_barang['pricelist']:,.0f})"
            )
            
            col_del1, col_del2 = st.columns(2)
            with col_del1:
                if st.button("🗑️ Konfirmasi Hapus", type="primary", use_container_width=True, key="btn_confirm_del"):
                    success = delete_barang(del_id)
                    if success:
                        st.success(f"✅ Barang ID {del_id} berhasil dihapus!")
                        st.rerun()
                    else:
                        st.error("❌ Gagal menghapus barang.")
else:
    st.info("Tidak ada barang untuk dihapus.")
