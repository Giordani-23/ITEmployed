import streamlit as st
import pandas as pd
import math
from datetime import datetime, timedelta
from database import ambil_semua_lowongan, ambil_lowongan_by_id
from skill_keywords import SUB_BIDANG_LIST

st.set_page_config(
    page_title="ITEmployed",
    page_icon="💻",
    layout="wide",
    initial_sidebar_state="collapsed",
)

PRIMARY = "#1E40AF"
PRIMARY_LIGHT = "#DBEAFE"
TEXT_DARK = "#111827"
TEXT_MUTED = "#6B7280"
BORDER = "#E5E7EB"
BADGE_GREEN_BG = "#ECFDF5"
BADGE_GREEN_TEXT = "#065F46"
BADGE_GREEN_BORDER = "#A7F3D0"
SKILL_BG = "#EFF6FF"
SKILL_TEXT = "#1E40AF"
SKILL_BORDER = "#BFDBFE"
ITEMS_PER_PAGE = 10

st.markdown(f"""
<style>
    .stApp {{ font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif; }}
    [data-testid="stSidebar"] {{ display: none; }}

    .filter-box {{
        background: white;
        border: 1px solid {BORDER};
        border-radius: 12px;
        padding: 20px 24px;
        margin-bottom: 24px;
    }}
    .filter-title {{
        font-size: 0.9rem;
        font-weight: 600;
        color: {TEXT_DARK};
        margin-bottom: 12px;
    }}
    .skill-tag {{
        display: inline-block;
        padding: 2px 8px;
        border-radius: 6px;
        font-size: 0.7rem;
        font-weight: 500;
        background: {SKILL_BG};
        color: {SKILL_TEXT};
        border: 1px solid {SKILL_BORDER};
    }}
    .data-table {{
        width: 100%;
        border-collapse: collapse;
        font-size: 0.85rem;
    }}
    .data-table th {{
        text-align: left;
        padding: 10px 12px;
        border-bottom: 2px solid {BORDER};
        font-weight: 600;
        color: {TEXT_MUTED};
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }}
    .data-table td {{
        padding: 12px;
        border-bottom: 1px solid {BORDER};
        color: {TEXT_DARK};
        vertical-align: middle;
    }}
    .data-table tr:hover td {{
        background: #F9FAFB;
    }}
    .job-logo {{
        width: 40px;
        height: 40px;
        border-radius: 8px;
        object-fit: cover;
    }}
    .job-logo-placeholder {{
        width: 40px;
        height: 40px;
        border-radius: 8px;
        background: {PRIMARY_LIGHT};
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1rem;
        color: {PRIMARY};
    }}
    .badge {{
        display: inline-block;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 0.7rem;
        font-weight: 500;
    }}
    .badge-blue {{
        background: {PRIMARY_LIGHT};
        color: {PRIMARY};
        border: 1px solid {SKILL_BORDER};
    }}
    .badge-green {{
        background: {BADGE_GREEN_BG};
        color: {BADGE_GREEN_TEXT};
        border: 1px solid {BADGE_GREEN_BORDER};
    }}
    .badge-gray {{
        background: #F3F4F6;
        color: #374151;
        border: 1px solid #D1D5DB;
    }}
    .detail-btn {{
        display: inline-block;
        padding: 6px 16px;
        background: white;
        color: {PRIMARY};
        border: 1px solid {PRIMARY};
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 500;
        text-decoration: none;
        cursor: pointer;
        transition: all 0.2s;
    }}
    .detail-btn:hover {{
        background: {PRIMARY};
        color: white;
    }}
</style>
""", unsafe_allow_html=True)


# ==================== HELPER ====================
def hitung_hari(post_str):
    try:
        post_date = datetime.strptime(post_str, "%a %b %d %H:%M:%S %z %Y")
        return (datetime.now(post_date.tzinfo) - post_date).days
    except Exception:
        return None


def safe_str(val, default="-"):
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return default
    return str(val)


def render_skill_tags(skills_str, max_show=3):
    if not skills_str or (isinstance(skills_str, float) and pd.isna(skills_str)):
        return "-"
    tags = []
    all_skills = [s.strip() for s in str(skills_str).split(",") if s.strip()]
    for s in all_skills[:max_show]:
        tags.append(f'<span class="skill-tag">{s}</span>')
    sisa = len(all_skills) - max_show
    if sisa > 0:
        tags.append(f'<span style="color:{TEXT_MUTED};font-size:0.7rem;">+{sisa} lainnya</span>')
    return " ".join(tags)


# ==================== HALAMAN DETAIL ====================
query_params = st.query_params
if "detail" in query_params:
    lowongan_id = int(query_params["detail"])
    data = ambil_lowongan_by_id(lowongan_id)

    if data is None:
        st.error("Lowongan tidak ditemukan.")
        st.stop()

    st.markdown(f"[← Kembali](/)")
    st.markdown("")

    col_logo, col_info = st.columns([1, 4])
    with col_logo:
        gambar = data.get("gambar_url", "")
        if gambar and isinstance(gambar, str) and gambar.startswith("http"):
            lightbox_html = f"""
            <style>
                #lightbox:target {{
                    display: flex !important;
                }}
            </style>
            <a href="#lightbox" style="cursor:pointer; text-decoration:none;">
                <img src="{gambar}" style="width:200px; border-radius:10px; display:block;" />
                <p style="font-size:0.7rem; color:#6B7280; margin-top:4px;">Klik untuk perbesar</p>
            </a>
            <div id="lightbox"
                 style="display:none; position:fixed; top:0; left:0; width:100%; height:100%;
                        background:rgba(0,0,0,0.85); z-index:9999;
                        justify-content:center; align-items:center;">
                <a href="#" style="position:absolute; top:0; left:0; width:100%; height:100%; z-index:1;"></a>
                <a href="#" style="position:absolute; top:20px; right:30px; color:white;
                   font-size:2rem; text-decoration:none; z-index:3;">&#10005;</a>
                <img src="{gambar}"
                     style="max-width:90vw; max-height:90vh; border-radius:8px; box-shadow:0 8px 32px rgba(0,0,0,0.5); position:relative; z-index:2;" />
            </div>
            """
            st.markdown(lightbox_html, unsafe_allow_html=True)
        else:
            st.markdown(
                '<div style="width:80px;height:80px;background:#F3F4F6;border-radius:12px;'
                'display:flex;align-items:center;justify-content:center;font-size:2rem;">💼</div>',
                unsafe_allow_html=True,
            )
    with col_info:
        st.markdown(f"### {safe_str(data.get('nama_posisi'), 'Lowongan Kerja')}")
        st.caption(f"{safe_str(data.get('perusahaan'))} • {safe_str(data.get('lokasi'))}")
        if data.get("tanggal_post"):
            hari = hitung_hari(data["tanggal_post"])
            if hari is not None:
                st.caption(f"Diposting {hari} hari lalu")

    st.markdown("")

    gaji = safe_str(data.get("gaji"), "Tidak disebutkan")
    jenis = safe_str(data.get("jenis_kerja"), "Full-time")
    b1, b2, b3 = st.columns(3)
    with b1:
        st.markdown(f"💰 **{gaji}**")
    with b2:
        st.markdown(f"📋 **{jenis}**")
    with b3:
        if data.get("akun_loker") == "True":
            st.markdown("✅ **Akun Loker Resmi**")

    st.markdown("")

    skills = data.get("skill", "")
    if skills and safe_str(skills, "") != "-":
        st.markdown("**SKILL YANG DIBUTUHKAN**")
        tags = []
        for s in skills.split(","):
            s = s.strip()
            if s:
                tags.append(f'<span class="skill-tag">{s}</span>')
        if tags:
            st.markdown(" ".join(tags), unsafe_allow_html=True)

    st.markdown("")

    deskripsi = safe_str(data.get("deskripsi"), "")
    if deskripsi and deskripsi != "-":
        st.markdown("**Tentang Pekerjaan**")
        st.markdown(deskripsi)

    st.markdown("")

    link = safe_str(data.get("link_sumber"), "#")
    st.link_button("Lihat sumber asal ↗", link, use_container_width=True)

    st.stop()


# ==================== HALAMAN UTAMA ====================
# Load data
df = ambil_semua_lowongan()

if df.empty:
    st.info("Belum ada data lowongan. Jalankan `python scraper.py` terlebih dahulu.")
    st.stop()

# Hitung usia
df["hari_post"] = df["tanggal_post"].apply(hitung_hari)
df["usia_label"] = df["hari_post"].apply(lambda x: f"{x} hari lalu" if x is not None else "-")

# ===== HEADER =====
st.markdown("## ITEmployed - Info Lowongan Magang & Kerja IT")

# ===== FILTER NAVBAR =====
with st.form("filter_form"):
    col1, col2, col3, col4 = st.columns([2, 2, 4, 1])

    with col1:
        semua_jenis = ["Semua"] + sorted(df["jenis_kerja"].dropna().unique().tolist())
        jenis_dipilih = st.selectbox("Jenis Kerja", semua_jenis, key="f_jenis")

    with col2:
        semua_sub = ["Semua Sub-Bidang"] + SUB_BIDANG_LIST
        sub_bidang_dipilih = st.selectbox("Sub-Bidang IT", semua_sub, key="f_sub")

    with col3:
        semua_skill = set()
        for s in df["skill"].dropna():
            for k in str(s).split(","):
                k = k.strip()
                if k:
                    semua_skill.add(k)
        semua_skill = sorted(semua_skill)
        skill_dipilih = st.multiselect("Skill", semua_skill, key="f_skill",
                                       placeholder="Pilih skill...")

    with col4:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        submitted = st.form_submit_button("Terapkan Filter", type="primary",
                                          use_container_width=True)

    tampilkan_lama = st.checkbox("Tampilkan lowongan lebih dari 21 hari")

# ===== FILTER DATA =====
filtered = df.copy()

if not tampilkan_lama:
    filtered = filtered[
        (filtered["hari_post"].isna()) | (filtered["hari_post"] <= 21)
    ]

if jenis_dipilih != "Semua":
    filtered = filtered[filtered["jenis_kerja"] == jenis_dipilih]

if sub_bidang_dipilih != "Semua Sub-Bidang":
    filtered = filtered[filtered["sub_bidang"] == sub_bidang_dipilih]

if skill_dipilih:
    mask = filtered["skill"].apply(
        lambda x: any(s in [k.strip() for k in str(x or "").split(",")] for s in skill_dipilih)
        if pd.notna(x) else False
    )
    filtered = filtered[mask]

# ===== INFO RINGKAS =====
total_semua = len(df)
total_tampil = len(filtered)

col_count, col_info = st.columns([1, 4])
with col_count:
    st.metric("Lowongan Ditemukan", total_tampil)
with col_info:
    if total_semua != total_tampil:
        st.caption(f"Dari {total_semua} total lowongan")

# ===== ANALITIK (EXPANDER) =====
if not filtered.empty:
    with st.expander("Lihat analitik lowongan", expanded=False):
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Skill paling banyak dicari (10 Teratas)**")
            skill_counter = {}
            for s in filtered["skill"].dropna():
                for k in str(s).split(","):
                    k = k.strip()
                    if k:
                        skill_counter[k] = skill_counter.get(k, 0) + 1
            if skill_counter:
                skill_series = pd.Series(skill_counter).sort_values(ascending=False).head(10)
                st.bar_chart(skill_series, horizontal=True, height=300, color=PRIMARY)

        with col2:
            st.markdown("**Sub-bidang IT paling banyak lowongan**")
            sub_count = filtered["sub_bidang"].value_counts()
            if not sub_count.empty:
                st.bar_chart(sub_count, horizontal=True, height=300, color=PRIMARY)

        st.caption(f"Total: {total_tampil} lowongan tercatat")

# ===== TABEL LOWONGAN =====
if filtered.empty:
    st.warning("Tidak ada lowongan yang cocok dengan filter.")
else:
    # Paginasi
    total_items = len(filtered)
    total_pages = max(1, math.ceil(total_items / ITEMS_PER_PAGE))

    if "current_page" not in st.session_state:
        st.session_state["current_page"] = 0

    current_page = st.session_state["current_page"]
    current_page = max(0, min(current_page, total_pages - 1))
    start = current_page * ITEMS_PER_PAGE
    end = start + ITEMS_PER_PAGE
    page_data = filtered.iloc[start:end]

    # Render tabel
    table_html = '<table class="data-table">'
    table_html += '<thead><tr>'
    table_html += '<th>Logo</th><th>Posisi & Perusahaan</th><th>Lokasi</th>'
    table_html += '<th>Gaji</th><th>Skill</th><th>Usia</th><th>Aksi</th>'
    table_html += '</tr></thead><tbody>'

    for _, row in page_data.iterrows():
        gambar = safe_str(row.get("gambar_url"), "")
        if gambar.startswith("http"):
            logo = f'<img src="{gambar}" class="job-logo" />'
        else:
            logo = '<div class="job-logo-placeholder">💼</div>'

        gaji = safe_str(row.get("gaji"), "Tidak disebutkan")
        gaji_class = "badge-gray" if gaji == "Tidak disebutkan" else "badge-blue"

        skill_html = render_skill_tags(row.get("skill", ""))
        usia = safe_str(row.get("usia_label"), "-")
        detail_link = f"/?detail={int(row['id'])}"

        table_html += f'''
        <tr>
            <td>{logo}</td>
            <td>
                <strong>{safe_str(row.get('nama_posisi'), 'Lowongan Kerja')}</strong><br>
                <span style="color:{TEXT_MUTED};font-size:0.8rem;">{safe_str(row.get('perusahaan'))}</span>
            </td>
            <td>{safe_str(row.get('lokasi'))}</td>
            <td><span class="badge {gaji_class}">{gaji}</span></td>
            <td>{skill_html}</td>
            <td style="color:{TEXT_MUTED};font-size:0.8rem;">{usia}</td>
            <td><a href="{detail_link}" class="detail-btn">Detail</a></td>
        </tr>'''

    table_html += '</tbody></table>'

    st.markdown(table_html, unsafe_allow_html=True)

    # Paginasi navigasi
    st.markdown("")
    col_prev, col_info, col_next = st.columns([1, 3, 1])

    with col_prev:
        if st.button("← Sebelumnya", disabled=(current_page == 0)):
            st.session_state["current_page"] = current_page - 1
            st.rerun()

    with col_info:
        st.caption(f"Menampilkan {start + 1}–{min(end, total_items)} dari {total_items} lowongan")

    with col_next:
        if st.button("Berikutnya →", disabled=(current_page >= total_pages - 1)):
            st.session_state["current_page"] = current_page + 1
            st.rerun()
