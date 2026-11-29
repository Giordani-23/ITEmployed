import os
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from apify_client import ApifyClient
from parser import parse_tweet, apakah_relevan
from database import setup_database, simpan_lowongan, bersihkan_data_lama

load_dotenv()
client = ApifyClient(os.getenv("APIFY_API_TOKEN"))
setup_database()

HARI_MAKS = 90

run_input = {
    "searchTerms": [
        # Indonesia
        "loker programmer", "loker developer", "lowongan IT", "lowongan programmer",
        "dibutuhkan developer", "dibutuhkan programmer IT", "hiring developer indonesia",
        "magang programmer", "magang IT",
        "loker frontend", "loker backend", "lowongan data analyst",
        "lowongan UI UX", "magang web developer", "magang mobile developer",
        "loker IT terbaru", "lowongan kerja IT 2026",
        # English
        "job opening developer", "we're hiring developer",
        "join our team developer", "remote developer indonesia",
        "hiring frontend developer", "hiring backend developer",
    ],
    "maxItems": 100,
    "queryType": "Latest",
    "lang": "in",
    "filter:replies": False,
    "filter:nativeretweets": False,
    "filter:quote": False,
}

print(f"Mengambil data dari Apify... ({len(run_input['searchTerms'])} kata kunci, max {run_input['maxItems']} tweet)")
run = client.actor("CJdippxWmn9uRfooo").call(run_input=run_input)
hasil_mentah = list(client.dataset(run.default_dataset_id).iterate_items())
print(f"Berhasil mengambil {len(hasil_mentah)} tweet mentah dari Apify.")

batas_waktu = datetime.now(timezone.utc) - timedelta(days=HARI_MAKS)

jumlah_berhasil = 0
jumlah_dilewati = 0
jumlah_kadaluarsa = 0

for i, tweet in enumerate(hasil_mentah):
    # Filter: skip tweet yang terlalu tua
    tanggal_post = tweet.get("createdAt", "")
    if tanggal_post:
        try:
            tgl = datetime.strptime(tanggal_post, "%a %b %d %H:%M:%S %z %Y")
            if tgl < batas_waktu:
                jumlah_kadaluarsa += 1
                continue
        except Exception:
            pass

    text = tweet.get("text", "")
    if not apakah_relevan(text):
        jumlah_dilewati += 1
        continue
    try:
        data_bersih = parse_tweet(tweet)
        if data_bersih is None:
            jumlah_dilewati += 1
            continue
        simpan_lowongan(data_bersih)
        jumlah_berhasil += 1
    except Exception as e:
        print(f"  Gagal proses tweet #{i+1}: {e}")

# Bersihkan data lama dari database
jumlah_dihapus = bersihkan_data_lama(HARI_MAKS)

print(f"\nSelesai!")
print(f"  {jumlah_berhasil} disimpan baru")
print(f"  {jumlah_dilewati} dilewati (tidak relevan)")
print(f"  {jumlah_kadaluarsa} dilewati (lebih dari {HARI_MAKS} hari)")
print(f"  {jumlah_dihapus} data lama dihapus dari database")