# -*- coding: utf-8 -*-
"""
pdf_generator.py — Modul Generator PDF untuk Quotation
Menggunakan xhtml2pdf untuk mengkonversi HTML template menjadi file PDF.
Template meniru layout Cover Letter & Form Quotation dari Template.xlsx.
"""

import io
from datetime import datetime


def format_rupiah(value):
    """Format angka ke format Rupiah (tanpa simbol Rp)."""
    if value is None or value == 0:
        return "-"
    try:
        # Format dengan separator ribuan titik dan desimal koma
        return f"{value:,.0f}".replace(",", ".")
    except (ValueError, TypeError):
        return str(value)


def format_rupiah_with_prefix(value):
    """Format angka ke format Rupiah dengan prefix Rp."""
    if value is None or value == 0:
        return "Rp -"
    try:
        return f"Rp {value:,.0f}".replace(",", ".")
    except (ValueError, TypeError):
        return f"Rp {value}"


def format_percent(value):
    """Format nilai desimal ke persentase."""
    if value is None or value == 0:
        return "0%"
    try:
        return f"{value * 100:.0f}%"
    except (ValueError, TypeError):
        return str(value)


def generate_cover_html(admin_data, cart_items):
    """
    Generate HTML untuk halaman Cover Letter.
    Meniru layout sheet 'Cover & Form' baris 1-62 dari Template.xlsx.
    """
    # Hitung total per kategori
    kategori_totals = {}
    for item in cart_items:
        kat = item.get("kategori", "Lainnya")
        total = item.get("total_amount", 0)
        kategori_totals[kat] = kategori_totals.get(kat, 0) + total
    
    grand_total = sum(kategori_totals.values())
    
    # Urutan kategori standar
    kategori_order = ["Refrigerant", "Pipe", "Insulation", "Fitting", "Protective", "Tools", "Filter"]
    
    # Buat baris ringkasan per kategori
    summary_rows = ""
    for kat in kategori_order:
        total = kategori_totals.get(kat, 0)
        if total > 0 or kat in kategori_totals:
            summary_rows += f"""
            <tr>
                <td style="padding: 4px 12px; font-size: 10pt;">{kat}</td>
                <td style="padding: 4px 12px; font-size: 10pt; text-align: right;">{format_rupiah_with_prefix(total)}</td>
            </tr>"""
    
    # Tambahkan kategori lain yang tidak ada di urutan standar
    for kat, total in kategori_totals.items():
        if kat not in kategori_order:
            summary_rows += f"""
            <tr>
                <td style="padding: 4px 12px; font-size: 10pt;">{kat}</td>
                <td style="padding: 4px 12px; font-size: 10pt; text-align: right;">{format_rupiah_with_prefix(total)}</td>
            </tr>"""

    # Format tanggal
    date_str = admin_data.get("date", "")
    if isinstance(date_str, datetime):
        date_formatted = date_str.strftime("%d %B %Y")
    else:
        date_formatted = str(date_str)

    return f"""
    <div class="page cover-page">
        <!-- Header Logo Area -->
        <div class="header-bar">
            <table class="header-table">
                <tr>
                    <td class="header-left">
                        <div class="company-name-header">PT DAIKIN AIRCONDITIONING INDONESIA</div>
                        <div class="company-subtitle">Authorized Daikin Accessories Distributor</div>
                    </td>
                    <td class="header-right">
                        <div class="company-tagline">Quality &amp; Innovation</div>
                    </td>
                </tr>
            </table>
        </div>

        <div class="cover-content">
            <!-- Ref & Date -->
            <table class="ref-table">
                <tr>
                    <td style="width: 50%;"><strong>Ref: {admin_data.get('letter_number', '')}</strong></td>
                    <td style="width: 50%; text-align: right;">Jakarta, {date_formatted}</td>
                </tr>
            </table>

            <!-- Company & Attn -->
            <div class="recipient-block">
                <p class="recipient-company">{admin_data.get('company_name', '')}</p>
                <p>Attn: {admin_data.get('attendance', '')}</p>
                <br/>
                <p>Project Name: {admin_data.get('project_name', '')}</p>
            </div>

            <!-- Body Letter -->
            <div class="letter-body">
                <p>Dear Sir / Madam,</p>
                <p style="text-indent: 30px;">
                    Responding your inquiry about Daikin Accessories Materials for your project, 
                    enclosed with this letter is the quotation for Daikin Accessories Materials as follows:
                </p>
            </div>

            <!-- Ringkasan Kategori -->
            <table class="summary-table">
                <thead>
                    <tr>
                        <th style="text-align: left; padding: 6px 12px;">Category</th>
                        <th style="text-align: right; padding: 6px 12px;">Amount</th>
                    </tr>
                </thead>
                <tbody>
                    {summary_rows}
                </tbody>
                <tfoot>
                    <tr class="grand-total-row">
                        <td style="padding: 6px 12px; font-weight: bold;">Total</td>
                        <td style="padding: 6px 12px; text-align: right; font-weight: bold;">{format_rupiah_with_prefix(grand_total)}</td>
                    </tr>
                </tfoot>
            </table>

            <!-- Terms & Conditions -->
            <div class="terms-section">
                <p><strong>Term and Condition:</strong></p>
                <ol class="terms-list">
                    <li>Price above EXCLUDE VAT.</li>
                    <li>Price stated in this quotation is based on exchange rate of 16,600 IDR/USD.</li>
                    <li>The above price is excluding unloading, hoisting, &amp; other labor and as for delivery.</li>
                    <li>If total price more or equal than 15 Mio IDR Exc PPN, LOCO on truck.</li>
                    <li>If total price less than 15 Mio IDR Exc PPN, pick up at warehouse.</li>
                    <li>The above price is valid until 1 month (30 days) from quotation date as above.</li>
                </ol>
                <p><strong>Payment Term:</strong></p>
                <p style="margin-left: 15px;">20% Down Payment; 80% Follow Dealer's Term of Payment</p>
                <p><strong>Time Delivery:</strong></p>
                <p style="margin-left: 15px;">If Ready Stock, H+1 / H+2 Days Office Hours in Receive PO Before 2PM</p>
            </div>

            <!-- Closing -->
            <div class="closing-section">
                <p>More detailed information such as technical specification documents regarding this quotation 
                are enclosed with this letter. We trust that the offer is the best from us and looking forward 
                to your kind reply.</p>
                <br/>
                <p>Your faithfully,</p>
                <p><strong>PT Daikin Airconditioning Indonesia</strong></p>
                <br/><br/><br/>
                <p class="sales-name"><strong>{admin_data.get('sales_name', '')}</strong></p>
                <p class="sales-position">{admin_data.get('sales_position', '')}</p>
            </div>
        </div>
    </div>
    """


def generate_form_html(admin_data, cart_items):
    """
    Generate HTML untuk halaman Form Quotation (detail tabel barang).
    Meniru layout sheet 'Form' dari Template.xlsx.
    Tabel dikelompokkan berdasarkan kategori barang.
    """
    # Format tanggal
    date_str = admin_data.get("date", "")
    if isinstance(date_str, datetime):
        date_formatted = date_str.strftime("%d.%m.%Y")
    else:
        date_formatted = str(date_str)

    # Group items by kategori
    grouped = {}
    for item in cart_items:
        kat = item.get("kategori", "Lainnya")
        if kat not in grouped:
            grouped[kat] = []
        grouped[kat].append(item)
    
    # Urutan kategori standar
    kategori_order = ["Refrigerant", "Pipe", "Insulation", "Fitting", "Protective", "Tools", "Filter"]
    
    # Buat baris tabel
    table_rows = ""
    grand_total = 0
    item_no = 0
    
    for kat in kategori_order + [k for k in grouped.keys() if k not in kategori_order]:
        if kat not in grouped:
            continue
        
        items = grouped[kat]
        kategori_total = sum(item.get("total_amount", 0) for item in items)
        grand_total += kategori_total
        
        # Sub-header kategori
        table_rows += f"""
        <tr class="kategori-header">
            <td colspan="6" style="font-weight: bold; background-color: #e8edf3; padding: 6px 8px; font-size: 9pt;">
                {kat}
            </td>
            <td style="background-color: #e8edf3; font-size: 7pt; text-align: center; padding: 2px;">Pricelist</td>
            <td style="background-color: #e8edf3; font-size: 7pt; text-align: center; padding: 2px;">Std Disc</td>
            <td style="background-color: #e8edf3; font-size: 7pt; text-align: center; padding: 2px;">Add Disc</td>
        </tr>"""
        
        for item in items:
            item_no += 1
            net_price = item.get("net_price", 0)
            kebutuhan = item.get("kebutuhan", 0)
            qty = item.get("qty", 0)
            total_amount = item.get("total_amount", 0)
            pricelist = item.get("pricelist", 0)
            std_disc = item.get("std_discount", 0)
            add_disc = item.get("add_discount", 0)
            
            table_rows += f"""
            <tr class="item-row">
                <td class="col-model">{item.get('model', '')}</td>
                <td class="col-desc">{item.get('deskripsi', '')}</td>
                <td class="col-price">{format_rupiah(net_price)}</td>
                <td class="col-keb">{kebutuhan if kebutuhan else '-'}</td>
                <td class="col-qty">{qty}</td>
                <td class="col-total">{format_rupiah(total_amount)}</td>
                <td class="col-info">{format_rupiah(pricelist)}</td>
                <td class="col-info">{format_percent(std_disc)}</td>
                <td class="col-info">{format_percent(add_disc)}</td>
            </tr>"""
        
        # Sub-total per kategori
        table_rows += f"""
        <tr class="subtotal-row">
            <td colspan="5" style="text-align: right; font-weight: bold; padding: 4px 8px; font-size: 9pt;">Total</td>
            <td class="col-total" style="font-weight: bold; border-top: 1px solid #999;">{format_rupiah(kategori_total)}</td>
            <td colspan="3"></td>
        </tr>"""

    return f"""
    <div class="page form-page">
        <!-- Header -->
        <div class="header-bar">
            <table class="header-table">
                <tr>
                    <td class="header-left">
                        <div class="company-name-header">PT DAIKIN AIRCONDITIONING INDONESIA</div>
                        <div class="company-subtitle">Authorized Daikin Accessories Distributor</div>
                    </td>
                    <td class="header-right">
                        <div class="company-tagline">Quality &amp; Innovation</div>
                    </td>
                </tr>
            </table>
        </div>

        <!-- Attachment Header -->
        <div class="attachment-header">
            <p><strong>Attachment from Letter Number {admin_data.get('letter_number', '')}</strong></p>
        </div>

        <!-- Form Info -->
        <table class="form-info-table">
            <tr>
                <td style="width: 50%;">
                    <table class="info-detail">
                        <tr><td class="info-label">Nama Project</td><td>: {admin_data.get('project_name', '')}</td></tr>
                        <tr><td class="info-label">To</td><td>: {admin_data.get('company_name', '')}</td></tr>
                        <tr><td class="info-label">Up</td><td>: {admin_data.get('attendance', '')}</td></tr>
                    </table>
                </td>
                <td style="width: 50%;">
                    <table class="info-detail">
                        <tr><td class="info-label">No. Quotation</td><td>: {admin_data.get('letter_number', '')}</td></tr>
                        <tr><td class="info-label">Date</td><td>: {date_formatted}</td></tr>
                    </table>
                </td>
            </tr>
        </table>

        <!-- Tabel Barang -->
        <table class="items-table">
            <thead>
                <tr>
                    <th class="th-model">Model</th>
                    <th class="th-desc">Description</th>
                    <th class="th-price">Unit Price<br/>(Rp)</th>
                    <th class="th-keb">Kebutuhan<br/>(/M/Kg)</th>
                    <th class="th-qty">Qty</th>
                    <th class="th-total">Total Amount<br/>(Rp)</th>
                    <th class="th-info">Pricelist</th>
                    <th class="th-info">Std Disc</th>
                    <th class="th-info">Add Disc</th>
                </tr>
            </thead>
            <tbody>
                {table_rows}
            </tbody>
            <tfoot>
                <tr class="grand-total-table-row">
                    <td colspan="5" style="text-align: right; font-weight: bold; padding: 8px;">Grand Total</td>
                    <td style="text-align: right; font-weight: bold; padding: 8px; font-size: 10pt;">{format_rupiah(grand_total)}</td>
                    <td colspan="3"></td>
                </tr>
            </tfoot>
        </table>

        <!-- Footer Info -->
        <div class="footer-info">
            <table class="footer-detail">
                <tr><td class="footer-label">Person in Charge</td><td>: {admin_data.get('sales_name', '')}</td></tr>
                <tr><td class="footer-label">Price</td><td>: *Nett and Loco Onsite</td></tr>
                <tr><td class="footer-label">Payment Term</td><td>: 100% Follow Dealer's Term of Payment</td></tr>
            </table>
        </div>
    </div>
    """


def get_full_html(admin_data, cart_items):
    """
    Gabungkan CSS + Cover Letter + Form Quotation menjadi HTML lengkap.
    """
    cover_html = generate_cover_html(admin_data, cart_items)
    form_html = generate_form_html(admin_data, cart_items)
    
    return f"""<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8"/>
    <title>Quotation - {admin_data.get('letter_number', 'Draft')}</title>
    <style>
        /* ============================================ */
        /* GLOBAL STYLES & PAGE SETUP                   */
        /* ============================================ */
        @page {{
            size: A4 portrait;
            margin: 15mm 12mm 15mm 12mm;
        }}

        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: Arial, Helvetica, sans-serif;
            font-size: 9.5pt;
            color: #1a1a1a;
            line-height: 1.4;
        }}

        .page {{
            page-break-after: always;
        }}

        .page:last-child {{
            page-break-after: avoid;
        }}

        /* ============================================ */
        /* HEADER BAR                                   */
        /* ============================================ */
        .header-bar {{
            border-bottom: 3px solid #003366;
            padding-bottom: 8px;
            margin-bottom: 20px;
        }}

        .header-table {{
            width: 100%;
            border-collapse: collapse;
        }}

        .header-left {{
            text-align: left;
            vertical-align: bottom;
        }}

        .header-right {{
            text-align: right;
            vertical-align: bottom;
        }}

        .company-name-header {{
            font-size: 14pt;
            font-weight: bold;
            color: #003366;
            letter-spacing: 0.5px;
        }}

        .company-subtitle {{
            font-size: 8pt;
            color: #666;
            margin-top: 2px;
        }}

        .company-tagline {{
            font-size: 8pt;
            color: #003366;
            font-style: italic;
        }}

        /* ============================================ */
        /* COVER PAGE STYLES                            */
        /* ============================================ */
        .cover-content {{
            padding: 0 10px;
        }}

        .ref-table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 15px;
            font-size: 10pt;
        }}

        .recipient-block {{
            margin-bottom: 15px;
            font-size: 10pt;
        }}

        .recipient-company {{
            font-weight: bold;
            font-size: 11pt;
        }}

        .letter-body {{
            margin-bottom: 20px;
            font-size: 10pt;
            text-align: justify;
        }}

        .letter-body p {{
            margin-bottom: 8px;
        }}

        /* Tabel Ringkasan Cover */
        .summary-table {{
            width: 70%;
            margin: 0 auto 20px auto;
            border-collapse: collapse;
            border: 1px solid #003366;
        }}

        .summary-table thead th {{
            background-color: #003366;
            color: #fff;
            font-size: 9pt;
            font-weight: bold;
        }}

        .summary-table tbody td {{
            border-bottom: 1px solid #ddd;
        }}

        .summary-table .grand-total-row td {{
            border-top: 2px solid #003366;
            background-color: #f0f4f8;
            font-size: 10pt;
        }}

        /* Terms & Conditions */
        .terms-section {{
            margin-bottom: 20px;
            font-size: 9pt;
        }}

        .terms-section p {{
            margin-bottom: 4px;
        }}

        .terms-list {{
            margin-left: 25px;
            margin-bottom: 10px;
        }}

        .terms-list li {{
            margin-bottom: 2px;
        }}

        /* Closing */
        .closing-section {{
            margin-top: 15px;
            font-size: 9.5pt;
        }}

        .closing-section p {{
            margin-bottom: 3px;
        }}

        .sales-name {{
            text-decoration: underline;
        }}

        /* ============================================ */
        /* FORM QUOTATION PAGE STYLES                   */
        /* ============================================ */
        .attachment-header {{
            text-align: center;
            margin-bottom: 15px;
            font-size: 11pt;
            color: #003366;
        }}

        .form-info-table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 15px;
        }}

        .info-detail {{
            border-collapse: collapse;
            font-size: 9pt;
        }}

        .info-label {{
            font-weight: bold;
            width: 100px;
            padding: 2px 0;
        }}

        /* Tabel Barang Utama */
        .items-table {{
            width: 100%;
            border-collapse: collapse;
            border: 1px solid #003366;
            font-size: 8pt;
        }}

        .items-table thead tr {{
            background-color: #003366;
            color: #fff;
        }}

        .items-table thead th {{
            padding: 6px 4px;
            text-align: center;
            font-weight: bold;
            font-size: 8pt;
            border: 1px solid #003366;
        }}

        .th-model {{ width: 10%; }}
        .th-desc {{ width: 28%; text-align: left; }}
        .th-price {{ width: 10%; }}
        .th-keb {{ width: 8%; }}
        .th-qty {{ width: 6%; }}
        .th-total {{ width: 12%; }}
        .th-info {{ width: 8%; font-size: 7pt; }}

        /* Baris Item */
        .item-row td {{
            padding: 3px 5px;
            border-bottom: 1px solid #e0e0e0;
            vertical-align: top;
        }}

        .item-row:nth-child(even) {{
            background-color: #fafbfc;
        }}

        .col-model {{ font-size: 8pt; font-weight: 500; }}
        .col-desc {{ font-size: 7.5pt; text-align: left; }}
        .col-price {{ text-align: right; font-size: 8pt; }}
        .col-keb {{ text-align: center; font-size: 8pt; }}
        .col-qty {{ text-align: center; font-size: 8pt; }}
        .col-total {{ text-align: right; font-size: 8pt; font-weight: 500; }}
        .col-info {{ text-align: center; font-size: 7pt; color: #666; }}

        /* Sub-header Kategori */
        .kategori-header td {{
            border-top: 2px solid #003366;
        }}

        /* Subtotal Row */
        .subtotal-row td {{
            background-color: #f5f7fa;
            border-bottom: 1px solid #ccc;
        }}

        /* Grand Total */
        .grand-total-table-row td {{
            background-color: #003366;
            color: #fff;
            border: 1px solid #003366;
            font-size: 10pt;
        }}

        /* Footer */
        .footer-info {{
            margin-top: 20px;
            font-size: 9pt;
        }}

        .footer-detail {{
            border-collapse: collapse;
        }}

        .footer-label {{
            font-weight: bold;
            width: 120px;
            padding: 3px 0;
        }}
    </style>
</head>
<body>
    {cover_html}
    {form_html}
</body>
</html>"""


def generate_pdf(admin_data, cart_items):
    """
    Generate file PDF dari data administrasi dan keranjang belanja.
    Mengembalikan bytes PDF yang siap di-download.
    """
    from xhtml2pdf import pisa
    
    html_content = get_full_html(admin_data, cart_items)
    
    # Konversi HTML ke PDF
    pdf_buffer = io.BytesIO()
    pisa_status = pisa.CreatePDF(
        src=html_content,
        dest=pdf_buffer,
        encoding="utf-8"
    )
    
    if pisa_status.err:
        raise Exception(f"Error saat generate PDF: {pisa_status.err}")
    
    pdf_buffer.seek(0)
    return pdf_buffer.getvalue()
