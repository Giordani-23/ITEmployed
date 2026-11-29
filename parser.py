import re
from skill_keywords import DAFTAR_SKILL, klasifikasi_sub_bidang

KATA_SINYAL_LOKER = [
    "loker", "lowongan", "dibutuhkan", "vacancy", "hiring", "recruitment", "karir",
    "open", "positions", "join", "team", "need", "available", "posisi",
]
KATA_KONTEKS_IT = [
    "programmer", "developer", "software engineer", "backend", "frontend",
    "fullstack", "full stack", "web developer", "mobile developer",
    "it support", "network engineer", "system administrator", "devops",
    "qa engineer", "ui/ux", "data scientist", "data analyst",
    "database administrator", "cyber security", "cloud engineer",
    "tech", "startup", "digital", "remote", "cloud", "network",
]

KATA_PERSONAL = [
    "aku", "gue", "gw", "kamu", "kalian", "mereka",
    "saya rasa", "menurutku", "menurut gue", "imo",
]
KATA_PERTANYAAN = ["kah", "ya?", "gimana", "bagaimana", "kenapa", "mengapa", "kok", "emang"]
KATA_OPINI_PASAR = [
    "susah", "sepi", "lagi cari", "lagi butuh", "makin", "semakin",
    "kayaknya", "kayak di", "udah apply", "katanya mau", "jadwalnya",
    "baru interview", "udah nemu",
]
KATA_CERITA_PENGALAMAN = [
    "udah apply", "udah kirim", "baru interview", "jadwalnya",
    "katanya mau", "terus gitu", "dijadiin", "backburner",
]

KATA_JABATAN = [
    "developer", "engineer", "programmer", "staff", "admin", "administrator",
    "manager", "lead", "architect", "analyst", "designer", "consultant",
    "specialist", "coordinator", "officer", "supervisor", "director",
    "intern", "trainee", "operator", "technician", "support",
    "scientist", "architect", "head", "vp", "cto", "ceo", "freelance",
]

KATAusahaan_VALID = ["pt", "cv", "inc", "ltd", "tbk", "persero", "yanstra", "group"]

PETA_LOKASI_HASHTAG = {
    "lokerjogja": "Yogyakarta",
    "lokersolo": "Solo",
    "lokersemarang": "Semarang",
    "lokersoloraya": "Solo Raya",
    "lokersmg": "Semarang",
    "lokerjateng": "Jawa Tengah",
    "lokerdiy": "DIY",
    "lowonganjogja": "Yogyakarta",
    "lokerjakarta": "Jakarta",
    "lokerbandung": "Bandung",
    "lokersurabaya": "Surabaya",
}

def apakah_relevan(text):
    # Bersihkan emoji di awal teks
    text_bersih = re.sub(r'^[\U0001F300-\U0001FAFF\s️]+', '', text).strip()
    text_lower = text_bersih.lower()

    ada_sinyal_loker = any(
        re.search(r'\b' + kw + r'\b', text_lower) for kw in KATA_SINYAL_LOKER
    )
    ada_konteks_it = any(
        re.search(r'\b' + kw + r'\b', text_lower) for kw in KATA_KONTEKS_IT
    )
    bukan_balasan = not text.strip().startswith("@")
    cukup_panjang = len(text_bersih.split()) >= 5
    bukan_retweet = not text.strip().lower().startswith("rt @")

    return (ada_sinyal_loker and ada_konteks_it
            and bukan_balasan and cukup_panjang and bukan_retweet)

def apakah_curhat_atau_opini(text):
    text_lower = text.lower()

    # Cek 1: Ada kata personal → tweet ini pendapat/cerita pribadi
    ada_kata_personal = any(
        re.search(r'\b' + re.escape(kw) + r'\b', text_lower) for kw in KATA_PERSONAL
    )

    # Cek 2: Ada pertanyaan → tweet ini tanya/jajak pendapat, bukan pengumuman
    ada_pertanyaan = any(kw in text_lower for kw in KATA_PERTANYAAN) or "?" in text

    # Cek 3: Ada opini tentang pasar kerja
    ada_opini = any(kw in text_lower for kw in KATA_OPINI_PASAR)

    # Cek 4: Ada cerita pengalaman melamar
    ada_cerita = any(kw in text_lower for kw in KATA_CERITA_PENGALAMAN)

    # Logika: tweet dianggap curhat/opini JIKA:
    # - ada kata personal DAN ada pertanyaan, ATAU
    # - ada opini pasar (misal "susah", "makin banyak"), ATAU
    # - ada cerita pengalaman (misal "udah apply 100x")
    curhat_karena_personal = ada_kata_personal and ada_pertanyaan
    curhat_karena_opini = ada_opini
    curhat_karena_cerita = ada_cerita

    return curhat_karena_personal or curhat_karena_opini or curhat_karena_cerita


def apakah_pengumuman_loker(text):
    text_lower = text.lower().strip()

    # Tanda WAJIB (minimal 1 harus ada):
    pola_pengumuman_awal = [
        r'^(?:loker|lowongan|hiring|dibutuhkan|posisi|butuh)\b',
    ]
    awal_tweet = text_lower[:80]
    ada_pola_awal = any(re.search(pola, awal_tweet) for pola in pola_pengumuman_awal)

    jumlah_baris = text.count("\n")
    ada_list = jumlah_baris >= 2 or bool(re.search(r'(?:^|\n)\s*[-•\d]', text))

    tanda_wajib = ada_pola_awal or ada_list

    # Tanda PENDUKUNG (minimal 1 lagi):
    kata_cta = [
        "kirim cv", "apply", "daftar", "info lengkap", "link di bio",
        "linktree", "klik", "hubungi", "cek bio", "send cv", "kirim lamaran",
        "bergabung", "join us", "apply now", "open position",
    ]
    ada_cta = any(kw in text_lower for kw in kata_cta)
    ada_url = "http" in text_lower or "t.co/" in text_lower

    tanda_pendukung = sum([ada_cta, ada_url])

    return tanda_wajib and tanda_pendukung >= 1


def _validasi_parse(posisi, perusahaan):
    if len(posisi) < 3 or len(perusahaan) < 3:
        return False
    # Posisi harus mengandung kata jabatan
    pos_lower = posisi.lower()
    punya_kata_jabatan = any(
        re.search(r'\b' + re.escape(kata) + r'\b', pos_lower) for kata in KATA_JABATAN
    )
    if not punya_kata_jabatan:
        return False
    # Perusahaan harus valid (PT/CV/Tbk/dll ATAU minimal 2 kata)
    per_lower = perusahaan.lower()
    punya_nama_perusahaan = any(kata in per_lower for kata in KATAusahaan_VALID)
    cukup_kata = len(perusahaan.split()) >= 2
    return punya_nama_perusahaan or cukup_kata


def parse_posisi_dan_perusahaan(text):
    text_clean = text.replace("&amp;", "&")

    # --- Pola prioritas tinggi: ada "di" atau "untuk" sebagai pemisah ---
    pola_dengan_di = [
        r'(?:Loker|Lowongan)\s*[:\-]?\s*(.+?)\s+di\s+(.+?)(?:\n|https?://|#|$)',
        r'(?:Dibutuhkan|Membutuhkan)\s+(.+?)\s+(?:di|untuk)\s+(.+?)(?:\n|https?://|#|$)',
    ]
    for pola in pola_dengan_di:
        match = re.search(pola, text_clean, re.IGNORECASE)
        if match and match.start() <= 25:
            g1 = match.group(1).strip(" ,.-")
            g2 = match.group(2).strip(" ,.-")
            if _validasi_parse(g1, g2):
                return g1, g2

    # --- Pola: "Hiring: [Posisi]" ---
    pola_hiring = [
        r'[Hh]iring\s*:\s*(.+?)\s+(?:di|at|for)\s+(.+?)(?:\n|https?://|#|$)',
        r'[Hh]iring\s*:\s*(.+?)(?:\n|https?://|#|$)',
    ]
    for pola in pola_hiring:
        match = re.search(pola, text_clean, re.IGNORECASE)
        if match and match.start() <= 25:
            g1 = match.group(1).strip(" ,.-")
            g2 = match.group(2).strip(" ,.-") if match.lastindex >= 2 else None
            if g2 and _validasi_parse(g1, g2):
                return g1, g2
            elif _validasi_parse(g1, "Tidak diketahui"):
                return g1, "Tidak diketahui"

    # --- Pola: "X di PT Y" (tanpa Loker/Lowongan) ---
    pola_x_di_pt = r'(.+?)\s+di\s+(PT\.?\s*.+?)(?:\n|https?://|#|$)'
    match = re.search(pola_x_di_pt, text_clean, re.IGNORECASE)
    if match and match.start() <= 25:
        g1 = match.group(1).strip(" ,.-")
        g2 = match.group(2).strip(" ,.-")
        if _validasi_parse(g1, g2):
            return g1, g2

    # --- Pola: "PT X butuh Y" ---
    pola_pt_butuh = r'(PT\.?\s*.+?)\s+(?:butuh|membuka|buka)\s+(?:lowongan\s+)?(?:untuk\s+)?(.+?)(?:\n|https?://|$)'
    match = re.search(pola_pt_butuh, text_clean, re.IGNORECASE)
    if match and match.start() <= 25:
        g1 = match.group(2).strip(" ,.-")
        g2 = match.group(1).strip(" ,.-")
        if _validasi_parse(g1, g2):
            return g1, g2

    # --- Pola: "Dibutuhkan X" tanpa "di" ---
    pola_dibutuhkan_saja = r'(?:Dibutuhkan|Membutuhkan)\s+(.+?)(?:\n|https?://|#|$)'
    match = re.search(pola_dibutuhkan_saja, text_clean, re.IGNORECASE)
    if match and match.start() <= 25:
        g1 = match.group(1).strip(" ,.-")
        if len(g1) >= 3 and any(
            re.search(r'\b' + re.escape(kata) + r'\b', g1.lower()) for kata in KATA_JABATAN
        ):
            return g1, "Tidak diketahui"

    # --- Pola: PT/CV di depan ---
    pola_perusahaan_depan = [
        r'(PT\.?\s*.+?)\s+(?:membuka|buka)\s+lowongan\s+(?:untuk\s+)?(.+?)(?:\n|https?://|$)',
        r'(.+?)\s*[-–]\s*(PT\.?\s*.+?)(?:\n|https?://|$)',
    ]
    for pola in pola_perusahaan_depan:
        match = re.search(pola, text_clean, re.IGNORECASE)
        if match and match.start() <= 25:
            g1 = match.group(1).strip(" ,.-")
            g2 = match.group(2).strip(" ,.-")
            if _validasi_parse(g1, g2):
                return g1, g2

    return None, None

def parse_lokasi(hashtags):
    for tag in hashtags:
        lokasi = PETA_LOKASI_HASHTAG.get(tag.lower())
        if lokasi:
            return lokasi
    return "Tidak diketahui"

def parse_gaji(text):
    pola = r'(\d[\d.,]*)\s*(?:-|s/d|sampai)?\s*(\d[\d.,]*)?\s*(jt|juta)'
    match = re.search(pola, text, re.IGNORECASE)
    return match.group(0).strip() if match else None

def parse_skill(text):
    text_lower = text.lower()
    hasil = []
    for skill in DAFTAR_SKILL:
        pola = r'\b' + re.escape(skill.lower()) + r'\b'
        if re.search(pola, text_lower):
            hasil.append(skill)
    return hasil

def parse_jenis_kerja(text):
    text_lower = text.lower()
    if "magang" in text_lower or "internship" in text_lower:
        return "Magang"
    return "Full-time"

def parse_tweet(tweet_data):
    text = tweet_data.get("text", "")
    hashtags = [h["text"] for h in tweet_data.get("entities", {}).get("hashtags", [])]

    # Langkah 1: Cek apakah ini curhat/opini (bukan pengumuman loker)
    if apakah_curhat_atau_opini(text):
        return None

    # Langkah 2: Cek apakah ini benar-benar pengumuman loker
    if not apakah_pengumuman_loker(text):
        return None

    # Langkah 3: Parse posisi dan perusahaan
    posisi, perusahaan = parse_posisi_dan_perusahaan(text)
    if not posisi:
        return None

    # Langkah 4: Cek apakah dari akun loker resmi
    author = tweet_data.get("author", {})
    username = author.get("userName", "").lower()
    akun_loker = any(kw in username for kw in ["loker", "karir", "jobs", "hiring", "recruitment"])

    # Fallback: kalau perusahaan tidak ditemukan, coba dari author
    if not perusahaan or perusahaan == "Tidak diketahui":
        author_name = author.get("name", "")
        if author_name and len(author_name) >= 3:
            # Cek apakah author name mengandung PT/CV/Tbk
            if re.search(r'\b(PT|CV|Tbk|Inc|Ltd|Co\.?)\b', author_name, re.IGNORECASE):
                perusahaan = author_name
            # Atau kalau author name cukup pendek dan mirip nama perusahaan
            elif len(author_name.split()) <= 4 and not any(
                kw in author_name.lower() for kw in ["loker", "karir", "jobs", "info", "update"]
            ):
                perusahaan = author_name
        if not perusahaan:
            perusahaan = "Tidak diketahui"

    media = tweet_data.get("extendedEntities", {}).get("media", [])
    gambar_url = media[0]["media_url_https"] if media else author.get("profilePicture")

    skill_list = parse_skill(text)
    skill_string = ", ".join(skill_list)
    sub_bidang = klasifikasi_sub_bidang(posisi, skill_string)

    return {
        "nama_posisi": posisi,
        "perusahaan": perusahaan,
        "lokasi": parse_lokasi(hashtags),
        "gaji": parse_gaji(text),
        "jenis_kerja": parse_jenis_kerja(text),
        "skill": skill_string,
        "deskripsi": text,
        "link_sumber": tweet_data.get("url"),
        "tanggal_post": tweet_data.get("createdAt"),
        "gambar_url": gambar_url,
        "akun_loker": str(akun_loker),
        "sub_bidang": sub_bidang,
    }