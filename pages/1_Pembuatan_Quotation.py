# -*- coding: utf-8 -*-
"""
pages/1_Pembuatan_Quotation.py — Halaman Pembuatan Quotation
Flow: Input Admin → Cari Barang → Atur Qty & Diskon → Tambah ke Keranjang → Export PDF
"""

import streamlit as st
from datetime import datetime, date
from database import init_db, get_all_barang, get_barang_by_id, get_all_kategori
from pdf_generator import generate_pdf, format_rupiah, format_rupiah_with_prefix

# ============================================================
# KONFIGURASI HALAMAN
# ============================================================
st.set_page_config(
    page_title="Pembuatan Quotation — Sistem Quotation",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inisialisasi database
if "db_initialized" not in st.session_state:
    init_db()
    st.session_state.db_initialized = True

# Inisialisasi keranjang
if "cart" not in st.session_state:
    st.session_state.cart = []

if "admin_data" not in st.session_state:
    st.session_state.admin_data = {}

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
        background: linear-gradient(135deg, #003366 0%, #0a5c9e 60%, #0078d4 100%);
        padding: 22px 28px;
        border-radius: 14px;
        color: white;
        margin-bottom: 20px;
        box-shadow: 0 6px 24px rgba(0, 51, 102, 0.2);
    }
    .page-header h2 { margin: 0; font-weight: 700; font-size: 22px; }
    .page-header p { margin: 4px 0 0 0; opacity: 0.8; font-size: 13px; }

    .section-title {
        font-size: 16px;
        font-weight: 600;
        color: #003366;
        border-bottom: 2px solid #0078d4;
        padding-bottom: 6px;
        margin-bottom: 16px;
    }

    .detail-card {
        background: #f7f9fc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 16px;
        margin-bottom: 12px;
    }

    .cart-category-header {
        background: linear-gradient(90deg, #003366, #0a5c9e);
        color: white;
        padding: 8px 16px;
        border-radius: 8px 8px 0 0;
        font-weight: 600;
        font-size: 14px;
        margin-top: 12px;
    }

    .cart-total-bar {
        background: linear-gradient(135deg, #003366 0%, #0078d4 100%);
        color: white;
        padding: 16px 24px;
        border-radius: 12px;
        margin-top: 16px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 4px 16px rgba(0, 51, 102, 0.2);
    }

    .cart-total-bar .total-label {
        font-size: 16px;
        font-weight: 500;
    }

    .cart-total-bar .total-value {
        font-size: 24px;
        font-weight: 700;
    }

    .calc-preview {
        background: #edf5ff;
        border: 1px solid #b8d4f0;
        border-radius: 10px;
        padding: 16px;
        margin: 12px 0;
    }

    .calc-preview .calc-line {
        display: flex;
        justify-content: space-between;
        padding: 3px 0;
        font-size: 14px;
    }

    .calc-preview .calc-line.total {
        border-top: 2px solid #003366;
        margin-top: 6px;
        padding-top: 8px;
        font-weight: 700;
        font-size: 16px;
        color: #003366;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# SIDEBAR — Form Data Administrasi
# ============================================================
with st.sidebar:
    st.markdown("## 📝 Pembuatan Quotation")
    st.markdown("---")
    st.markdown("### 📋 Data Administrasi")
    st.markdown("<small style='color: #8899aa;'>Isi data administrasi untuk header surat quotation.</small>", unsafe_allow_html=True)
    
    letter_number = st.text_input(
        "📌 Letter Number (Ref)",
        value=st.session_state.admin_data.get("letter_number", ""),
        placeholder="Contoh: DID/NSD/55/V/2023",
        key="admin_letter"
    )
    
    quote_date = st.date_input(
        "📅 Date",
        value=st.session_state.admin_data.get("date", date.today()),
        key="admin_date"
    )
    
    company_name = st.text_input(
        "🏢 Company Name",
        value=st.session_state.admin_data.get("company_name", ""),
        placeholder="Contoh: PT Dunia Baru Aircon",
        key="admin_company"
    )
    
    attendance = st.text_input(
        "👤 Attendance (Attn)",
        value=st.session_state.admin_data.get("attendance", ""),
        placeholder="Nama kontak",
        key="admin_attn"
    )
    
    project_name = st.text_input(
        "🏗️ Project Name",
        value=st.session_state.admin_data.get("project_name", ""),
        placeholder="Contoh: Mitra 10 Tasikmalaya",
        key="admin_project"
    )
    
    st.markdown("---")
    st.markdown("### 👨‍💼 Sales Information")
    
    sales_name = st.text_input(
        "Sales Name",
        value=st.session_state.admin_data.get("sales_name", ""),
        placeholder="Nama sales",
        key="admin_sales"
    )
    
    sales_position = st.text_input(
        "Sales Position",
        value=st.session_state.admin_data.get("sales_position", ""),
        placeholder="Contoh: Manager",
        key="admin_position"
    )
    
    # Simpan data administrasi ke session state
    st.session_state.admin_data = {
        "letter_number": letter_number,
        "date": quote_date,
        "company_name": company_name,
        "attendance": attendance,
        "project_name": project_name,
        "sales_name": sales_name,
        "sales_position": sales_position,
    }

# ============================================================
# MAIN CONTENT — Pencarian & Input Barang
# ============================================================

# Page Header
st.markdown("""
<div class="page-header">
    <h2>📝 Pembuatan Quotation</h2>
    <p>Pilih barang, atur diskon, dan buat quotation profesional dalam hitungan menit.</p>
</div>
""", unsafe_allow_html=True)

# ============================================================
# SECTION 1: PENCARIAN & TAMBAH BARANG
# ============================================================
st.markdown('<div class="section-title">🔍 Pencarian & Tambah Barang</div>', unsafe_allow_html=True)

# Ambil semua barang dari database
all_barang = get_all_barang()

if not all_barang:
    st.warning("⚠️ Database kosong! Silakan tambah barang di halaman **Kelola Database** terlebih dahulu.")
    st.stop()

# Buat opsi dropdown: "[Model] — Deskripsi (Kategori)"
barang_options = {
    f"[{b['model']}] — {b['deskripsi']} ({b['kategori']})": b
    for b in all_barang
}

col_search, col_spacer = st.columns([3, 1])

with col_search:
    selected_label = st.selectbox(
        "Cari barang berdasarkan Model atau Deskripsi:",
        options=["— Pilih Barang —"] + list(barang_options.keys()),
        index=0,
        key="search_barang",
        help="Ketik untuk mencari barang berdasarkan model atau deskripsi"
    )

# Jika barang dipilih, tampilkan detail & form input
if selected_label and selected_label != "— Pilih Barang —":
    selected_barang = barang_options[selected_label]
    
    # Detail Barang
    st.markdown('<div class="detail-card">', unsafe_allow_html=True)
    
    detail_col1, detail_col2, detail_col3, detail_col4 = st.columns(4)
    with detail_col1:
        st.markdown(f"**📂 Kategori:** {selected_barang['kategori']}")
    with detail_col2:
        st.markdown(f"**🏷️ Model:** {selected_barang['model']}")
    with detail_col3:
        st.markdown(f"**💰 Pricelist:** Rp {format_rupiah(selected_barang['pricelist'])}")
    with detail_col4:
        st.markdown(f"**📏 Ukuran/M/Kg:** {selected_barang['ukuran']}")
    
    st.markdown(f"**📝 Deskripsi:** {selected_barang['deskripsi']}")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Form Input Qty & Discount
    st.markdown("#### ⚙️ Konfigurasi Order")
    
    inp_col1, inp_col2, inp_col3, inp_col4 = st.columns(4)
    
    with inp_col1:
        kebutuhan = st.number_input(
            "📏 Kebutuhan (/M/Kg)",
            min_value=0.0,
            value=0.0,
            step=1.0,
            key="inp_kebutuhan",
            help="Kebutuhan dalam satuan meter/kilogram"
        )
    
    with inp_col2:
        qty = st.number_input(
            "📦 Qty (Kuantitas)",
            min_value=0,
            value=0,
            step=1,
            key="inp_qty",
            help="Jumlah unit yang dibutuhkan"
        )
    
    with inp_col3:
        std_discount_check = st.checkbox(
            "✅ Standar Discount 15%",
            value=True,
            key="inp_std_disc",
            help="Diskon standar 15% dari pricelist"
        )
    
    with inp_col4:
        add_discount = st.number_input(
            "➕ Additional Discount (%)",
            min_value=0.0,
            max_value=100.0,
            value=0.0,
            step=1.0,
            key="inp_add_disc",
            help="Diskon tambahan dalam persen"
        )
    
    # Kalkulasi Harga
    std_disc_value = 0.15 if std_discount_check else 0.0
    add_disc_value = add_discount / 100.0
    pricelist = selected_barang["pricelist"]
    
    net_price = pricelist * (1 - std_disc_value) * (1 - add_disc_value)
    total_amount = net_price * qty
    
    # Preview Kalkulasi
    st.markdown(f"""
    <div class="calc-preview">
        <div class="calc-line">
            <span>Pricelist</span>
            <span>Rp {format_rupiah(pricelist)}</span>
        </div>
        <div class="calc-line">
            <span>Standar Discount</span>
            <span>{f'{std_disc_value*100:.0f}%' if std_disc_value > 0 else '0%'}</span>
        </div>
        <div class="calc-line">
            <span>Additional Discount</span>
            <span>{f'{add_disc_value*100:.0f}%' if add_disc_value > 0 else '0%'}</span>
        </div>
        <div class="calc-line">
            <span>Net Price</span>
            <span>Rp {format_rupiah(net_price)}</span>
        </div>
        <div class="calc-line">
            <span>Qty</span>
            <span>{qty}</span>
        </div>
        <div class="calc-line total">
            <span>💰 Total Amount</span>
            <span>Rp {format_rupiah(total_amount)}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Tombol Tambah ke Keranjang
    if st.button("🛒 Tambah ke Keranjang", type="primary", use_container_width=True, key="btn_add_cart"):
        if qty <= 0:
            st.error("❌ Qty harus lebih dari 0!")
        else:
            cart_item = {
                "id": selected_barang["id"],
                "kategori": selected_barang["kategori"],
                "model": selected_barang["model"],
                "deskripsi": selected_barang["deskripsi"],
                "pricelist": pricelist,
                "ukuran": selected_barang["ukuran"],
                "kebutuhan": kebutuhan,
                "qty": qty,
                "std_discount": std_disc_value,
                "add_discount": add_disc_value,
                "net_price": net_price,
                "total_amount": total_amount,
            }
            st.session_state.cart.append(cart_item)
            st.success(f"✅ **{selected_barang['model']}** berhasil ditambahkan ke keranjang! (Total: Rp {format_rupiah(total_amount)})")
            st.rerun()

# ============================================================
# SECTION 2: KERANJANG BELANJA
# ============================================================
st.markdown("---")
st.markdown('<div class="section-title">🛒 Keranjang Quotation</div>', unsafe_allow_html=True)

if not st.session_state.cart:
    st.info("🛒 Keranjang masih kosong. Pilih barang dan tambahkan ke keranjang.")
else:
    # Group by Kategori
    grouped_cart = {}
    for idx, item in enumerate(st.session_state.cart):
        kat = item.get("kategori", "Lainnya")
        if kat not in grouped_cart:
            grouped_cart[kat] = []
        grouped_cart[kat].append((idx, item))
    
    # Urutan kategori standar
    kategori_order = ["Refrigerant", "Pipe", "Insulation", "Fitting", "Protective", "Tools", "Filter"]
    ordered_categories = [k for k in kategori_order if k in grouped_cart] + \
                        [k for k in grouped_cart.keys() if k not in kategori_order]
    
    grand_total = 0
    
    for kat in ordered_categories:
        items = grouped_cart[kat]
        kat_total = sum(item["total_amount"] for _, item in items)
        grand_total += kat_total
        
        # Header Kategori
        st.markdown(f'<div class="cart-category-header">📂 {kat} — Subtotal: Rp {format_rupiah(kat_total)}</div>', unsafe_allow_html=True)
        
        # Tabel items dalam kategori
        for idx, item in items:
            col_info, col_price, col_action = st.columns([5, 3, 1])
            
            with col_info:
                st.markdown(
                    f"**{item['model']}** — {item['deskripsi'][:60]}{'...' if len(item['deskripsi']) > 60 else ''}"
                )
            
            with col_price:
                disc_info = f"Disc: {item['std_discount']*100:.0f}%"
                if item['add_discount'] > 0:
                    disc_info += f" + {item['add_discount']*100:.0f}%"
                st.markdown(
                    f"Net: Rp {format_rupiah(item['net_price'])} × {item['qty']} = **Rp {format_rupiah(item['total_amount'])}** ({disc_info})"
                )
            
            with col_action:
                if st.button("🗑️", key=f"del_{idx}", help=f"Hapus {item['model']}"):
                    st.session_state.cart.pop(idx)
                    st.rerun()
    
    # Grand Total Bar
    st.markdown(f"""
    <div class="cart-total-bar">
        <span class="total-label">🏷️ Grand Total Quotation</span>
        <span class="total-value">Rp {format_rupiah(grand_total)}</span>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br/>", unsafe_allow_html=True)
    
    # ============================================================
    # SECTION 3: EXPORT PDF
    # ============================================================
    st.markdown('<div class="section-title">📄 Export Quotation ke PDF</div>', unsafe_allow_html=True)
    
    # Validasi data administrasi
    admin = st.session_state.admin_data
    missing_fields = []
    if not admin.get("letter_number"):
        missing_fields.append("Letter Number (Ref)")
    if not admin.get("company_name"):
        missing_fields.append("Company Name")
    if not admin.get("attendance"):
        missing_fields.append("Attendance (Attn)")
    if not admin.get("project_name"):
        missing_fields.append("Project Name")
    if not admin.get("sales_name"):
        missing_fields.append("Sales Name")
    if not admin.get("sales_position"):
        missing_fields.append("Sales Position")
    
    if missing_fields:
        st.warning(f"⚠️ Lengkapi data administrasi di sidebar sebelum export: **{', '.join(missing_fields)}**")
    
    export_col1, export_col2 = st.columns(2)
    
    with export_col1:
        if st.button("📄 Generate PDF", type="primary", use_container_width=True, key="btn_generate_pdf"):
            if missing_fields:
                st.error(f"❌ Data administrasi belum lengkap! Isi: {', '.join(missing_fields)}")
            elif not st.session_state.cart:
                st.error("❌ Keranjang masih kosong!")
            else:
                try:
                    with st.spinner("⏳ Generating PDF..."):
                        pdf_bytes = generate_pdf(
                            st.session_state.admin_data,
                            st.session_state.cart
                        )
                        st.session_state.pdf_bytes = pdf_bytes
                        st.session_state.pdf_filename = f"Quotation_{admin['letter_number'].replace('/', '-')}_{datetime.now().strftime('%Y%m%d')}.pdf"
                    st.success("✅ PDF berhasil di-generate!")
                except Exception as e:
                    st.error(f"❌ Error saat generate PDF: {e}")
    
    with export_col2:
        if "pdf_bytes" in st.session_state and st.session_state.pdf_bytes:
            st.download_button(
                label="⬇️ Download PDF",
                data=st.session_state.pdf_bytes,
                file_name=st.session_state.get("pdf_filename", "quotation.pdf"),
                mime="application/pdf",
                type="secondary",
                use_container_width=True,
                key="btn_download_pdf"
            )
    
    # Tombol Clear Cart
    st.markdown("---")
    if st.button("🗑️ Kosongkan Keranjang", key="btn_clear_cart"):
        st.session_state.cart = []
        if "pdf_bytes" in st.session_state:
            del st.session_state.pdf_bytes
        st.rerun()
