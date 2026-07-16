# -*- coding: utf-8 -*-
"""
database.py — Modul Database SQLite untuk Sistem Quotation
Mengelola koneksi database, inisialisasi tabel, import data dari Excel,
dan operasi CRUD untuk tabel barang.
"""

import sqlite3
import os

# Path database SQLite
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "produk.db")

# ============================================================
# KONEKSI & INISIALISASI DATABASE
# ============================================================

def get_connection():
    """Membuat koneksi ke database SQLite."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Agar bisa akses kolom by name
    return conn


def init_db():
    """
    Inisialisasi database: buat tabel 'barang' jika belum ada.
    Jika tabel kosong dan file Template.xlsx ditemukan, import data awal.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # Buat tabel barang
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS barang (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kategori TEXT NOT NULL,
            model TEXT NOT NULL,
            deskripsi TEXT NOT NULL,
            pricelist REAL NOT NULL,
            ukuran TEXT DEFAULT '1'
        )
    """)
    conn.commit()
    
    # Cek apakah tabel kosong
    cursor.execute("SELECT COUNT(*) FROM barang")
    count = cursor.fetchone()[0]
    
    if count == 0:
        # Cari file Template.xlsx di direktori yang sama
        template_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Template.xlsx")
        if os.path.exists(template_path):
            import_from_excel(template_path)
            print(f"[INFO] Data berhasil diimport dari {template_path}")
        else:
            print("[INFO] Template.xlsx tidak ditemukan. Database kosong, silakan tambah data manual.")
    
    conn.close()


def import_from_excel(filepath):
    """
    Import data dari file Excel (sheet 'Database Pricelist') ke tabel barang.
    Struktur Excel:
        Kolom B: NO (diabaikan, auto-increment)
        Kolom C: Category -> kategori
        Kolom D: Model -> model
        Kolom E: Description -> deskripsi
        Kolom F: Pricelist -> pricelist
        Kolom G: Ukuran/M/Kg -> ukuran
    """
    try:
        import openpyxl
        wb = openpyxl.load_workbook(filepath, data_only=True)
        
        if "Database Pricelist" not in wb.sheetnames:
            print("[ERROR] Sheet 'Database Pricelist' tidak ditemukan di file Excel.")
            return
        
        ws = wb["Database Pricelist"]
        conn = get_connection()
        cursor = conn.cursor()
        
        imported_count = 0
        empty_streak = 0  # Counter baris kosong berturut-turut
        
        # Batasi pembacaan ke 500 baris (data aktual ~200 baris)
        # Sheet Excel melaporkan 1M+ baris tapi sebagian besar kosong
        for row in ws.iter_rows(min_row=3, max_row=500, values_only=False):
            # Kolom: A(skip), B(NO), C(Category), D(Model), E(Desc), F(Price), G(Ukuran)
            no_val = row[1].value       # Kolom B
            kategori = row[2].value     # Kolom C
            model = row[3].value        # Kolom D
            deskripsi = row[4].value    # Kolom E
            pricelist = row[5].value    # Kolom F
            ukuran = row[6].value       # Kolom G
            
            # Skip baris yang tidak punya data lengkap
            if no_val is None or kategori is None or model is None:
                empty_streak += 1
                # Hentikan jika sudah 10 baris kosong berturut-turut
                if empty_streak >= 10:
                    break
                continue
            if deskripsi is None or pricelist is None:
                empty_streak += 1
                if empty_streak >= 10:
                    break
                continue
            
            # Reset counter baris kosong
            empty_streak = 0
            
            # Bersihkan data
            kategori = str(kategori).strip()
            model = str(model).strip()
            deskripsi = str(deskripsi).strip()
            pricelist = float(pricelist) if pricelist else 0.0
            ukuran = str(ukuran).strip() if ukuran else "1"
            
            cursor.execute(
                "INSERT INTO barang (kategori, model, deskripsi, pricelist, ukuran) VALUES (?, ?, ?, ?, ?)",
                (kategori, model, deskripsi, pricelist, ukuran)
            )
            imported_count += 1
        
        conn.commit()
        conn.close()
        wb.close()
        print(f"[INFO] Berhasil import {imported_count} barang dari Excel.")
        
    except ImportError:
        print("[ERROR] Module openpyxl tidak terinstall. Jalankan: pip install openpyxl")
    except Exception as e:
        print(f"[ERROR] Gagal import dari Excel: {e}")


# ============================================================
# OPERASI CRUD (Create, Read, Update, Delete)
# ============================================================

def get_all_barang():
    """Ambil semua data barang dari database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM barang ORDER BY kategori, model")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_barang_by_id(barang_id):
    """Ambil data barang berdasarkan ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM barang WHERE id = ?", (barang_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def search_barang(keyword):
    """Cari barang berdasarkan keyword (deskripsi atau model)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM barang WHERE deskripsi LIKE ? OR model LIKE ? ORDER BY kategori, model",
        (f"%{keyword}%", f"%{keyword}%")
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_all_kategori():
    """Ambil daftar kategori unik dari database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT kategori FROM barang ORDER BY kategori")
    rows = cursor.fetchall()
    conn.close()
    return [row["kategori"] for row in rows]


def add_barang(kategori, model, deskripsi, pricelist, ukuran):
    """Tambah barang baru ke database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO barang (kategori, model, deskripsi, pricelist, ukuran) VALUES (?, ?, ?, ?, ?)",
        (kategori, model, deskripsi, pricelist, ukuran)
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def update_barang(barang_id, kategori, model, deskripsi, pricelist, ukuran):
    """Update data barang berdasarkan ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """UPDATE barang 
           SET kategori = ?, model = ?, deskripsi = ?, pricelist = ?, ukuran = ? 
           WHERE id = ?""",
        (kategori, model, deskripsi, pricelist, ukuran, barang_id)
    )
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0


def delete_barang(barang_id):
    """Hapus barang berdasarkan ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM barang WHERE id = ?", (barang_id,))
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0


def get_barang_count():
    """Hitung jumlah total barang di database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM barang")
    count = cursor.fetchone()[0]
    conn.close()
    return count
