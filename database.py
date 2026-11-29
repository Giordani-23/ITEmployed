import sqlite3
import pandas as pd
from datetime import date

DB_PATH = "lowongan.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

def setup_database():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS lowongan (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_posisi TEXT,
            perusahaan TEXT,
            lokasi TEXT,
            gaji TEXT,
            jenis_kerja TEXT,
            skill TEXT,
            deskripsi TEXT,
            link_sumber TEXT UNIQUE,
            tanggal_post TEXT,
            gambar_url TEXT,
            tanggal_scrape TEXT,
            akun_loker TEXT DEFAULT 'False',
            sub_bidang TEXT DEFAULT 'Lainnya'
        )
    """)
    conn.commit()
    conn.close()

def simpan_lowongan(data):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM lowongan WHERE link_sumber = ?", (data["link_sumber"],))
    existing = cursor.fetchone()

    if existing:
        cursor.execute(
            "UPDATE lowongan SET tanggal_scrape = ? WHERE link_sumber = ?",
            (date.today().isoformat(), data["link_sumber"])
        )
    else:
        cursor.execute("""
            INSERT INTO lowongan
            (nama_posisi, perusahaan, lokasi, gaji, jenis_kerja, skill, deskripsi,
             link_sumber, tanggal_post, gambar_url, tanggal_scrape, akun_loker, sub_bidang)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data["nama_posisi"], data["perusahaan"], data["lokasi"], data["gaji"],
            data["jenis_kerja"], data["skill"], data["deskripsi"], data["link_sumber"],
            data["tanggal_post"], data["gambar_url"], date.today().isoformat(),
            data.get("akun_loker", "False"), data.get("sub_bidang", "Lainnya")
        ))
    conn.commit()
    conn.close()

def ambil_semua_lowongan():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM lowongan ORDER BY id DESC", conn)
    conn.close()
    return df

def ambil_lowongan_by_id(lowongan_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM lowongan WHERE id = ?", (lowongan_id,))
    columns = [desc[0] for desc in cursor.description]
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(zip(columns, row))
    return None

def bersihkan_data_lama(hari_max=90):
    from datetime import datetime, timedelta, timezone

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id, tanggal_post FROM lowongan")
    rows = cursor.fetchall()

    ids_hapus = []
    for row_id, tp in rows:
        if not tp:
            continue
        try:
            tgl = datetime.strptime(tp, "%a %b %d %H:%M:%S %z %Y")
            if tgl < datetime.now(timezone.utc) - timedelta(days=hari_max):
                ids_hapus.append(row_id)
        except Exception:
            continue

    if ids_hapus:
        placeholders = ",".join("?" * len(ids_hapus))
        cursor.execute(f"DELETE FROM lowongan WHERE id IN ({placeholders})", ids_hapus)
        conn.commit()

    conn.close()
    return len(ids_hapus)

def update_sub_bidang_semua():
    from skill_keywords import klasifikasi_sub_bidang

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nama_posisi, skill, sub_bidang FROM lowongan")
    rows = cursor.fetchall()

    updated = 0
    for row_id, posisi, skill, sub_bidang in rows:
        if not sub_bidang or sub_bidang == "Lainnya":
            new_sub = klasifikasi_sub_bidang(posisi or "", skill or "")
            if new_sub != "Lainnya":
                cursor.execute("UPDATE lowongan SET sub_bidang = ? WHERE id = ?", (new_sub, row_id))
                updated += 1

    conn.commit()
    conn.close()
    return updated
