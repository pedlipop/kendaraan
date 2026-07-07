import streamlit as st
import sqlite3
import datetime
import urllib.parse
from database import get_connection, init_db

# Initialize database
init_db()

# Page configuration
st.set_page_config(
    page_title="Vehicle & Driver Monitoring",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for rich aesthetics and modern dark mode styling
st.markdown("""
<style>
    /* Styling for cards */
    .card {
        background-color: #1e293b;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 15px;
        border: 1px solid #334155;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        transition: transform 0.2s, border-color 0.2s;
    }
    .card:hover {
        transform: translateY(-2px);
        border-color: #3b82f6;
    }
    
    /* Custom button styling */
    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.2s ease-in-out;
    }
    
    /* Status Badges */
    .badge-available {
        background-color: #059669;
        color: white;
        padding: 4px 8px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .badge-busy {
        background-color: #dc2626;
        color: white;
        padding: 4px 8px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .badge-aman {
        background-color: #10b981;
        color: white;
        padding: 4px 8px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .badge-rusak {
        background-color: #ef4444;
        color: white;
        padding: 4px 8px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# Helper function to generate WhatsApp and WeCom sharing links or text blocks
def generate_job_text(tanggal, driver_nama, waktu, tki_antar, tka_antar, tki_jemput, tka_jemput, dari, ke, mobil):
    # format date to string
    date_str = tanggal.strftime("%Y-%m-%d") if isinstance(tanggal, (datetime.date, datetime.datetime)) else str(tanggal)
    
    # build orang details
    orang_parts = []
    if tki_antar > 0 or tka_antar > 0:
        orang_parts.append(f"Antar TKI {tki_antar} / TKA {tka_antar}")
    else:
        orang_parts.append("Antar TKI 0 / TKA 0")
        
    if tki_jemput > 0 or tka_jemput > 0:
        orang_parts.append(f"Jemput TKI {tki_jemput} / TKA {tka_jemput}")
    else:
        orang_parts.append("Jemput TKI 0 / TKA 0")
        
    orang_text = " | ".join(orang_parts)
    
    text = (
        f"JADWAL PENGANTARAN: {date_str}\n"
        f"DRIVER: {driver_nama}\n"
        f"JAM: {waktu}\n"
        f"ORANG: {orang_text}\n"
        f"TUJUAN: {dari} - {ke}\n"
        f"MOBIL: {mobil}"
    )
    return text

# Navigation Sidebar
with st.sidebar:
    st.title("🚗 Monitoring System")
    st.markdown("---")
    menu = st.radio(
        "Menu Utama:",
        ["📋 Job Assignment & Text Generator", "👥 Driver Management", "🔧 P2H & Oil Change Monitor"]
    )
    st.markdown("---")
    st.caption("Aplikasi Monitoring Kendaraan & Driver v1.0")

# --- MENU 1: JOB ASSIGNMENT ---
if menu == "📋 Job Assignment & Text Generator":
    st.title("📋 Job Assignment & Text Generator")
    
    # Fetch drivers and vehicles
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, nama, no_hp, is_available FROM drivers")
    drivers = [dict(row) for row in cursor.fetchall()]
    
    cursor.execute("SELECT id, nomor, tipe, status FROM vehicles")
    vehicles = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    if not drivers or not vehicles:
        st.warning("Silakan tambahkan data Driver dan Kendaraan terlebih dahulu di menu Management.")
    else:
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("Input Penugasan")
            # Date Picker
            tanggal = st.date_input("Tanggal", datetime.date.today())
            
            # Driver selection with status indicator
            driver_options = [f"{d['nama']} ({'Available' if d['is_available'] == 1 else 'On Duty'})" for d in drivers]
            driver_sel = st.selectbox("Driver", driver_options)
            selected_driver_idx = driver_options.index(driver_sel)
            selected_driver = drivers[selected_driver_idx]
            
            # Auto-populate or override phone number
            no_hp = st.text_input("No Telpon Driver", value=selected_driver['no_hp'])
            
            # Vehicle selection
            vehicle_options = [f"{v['nomor']} - {v['tipe']} ({v['status']})" for v in vehicles]
            vehicle_sel = st.selectbox("Kendaraan", vehicle_options)
            selected_vehicle_idx = vehicle_options.index(vehicle_sel)
            selected_vehicle = vehicles[selected_vehicle_idx]
            
            # Waktu Selection with custom input support
            waktu_options = ["08:00", "09:00", "10:00", "11:00", "13:00", "14:00", "15:00", "16:00", "Lainnya..."]
            waktu_sel = st.selectbox("Waktu (Jam)", waktu_options)
            if waktu_sel == "Lainnya...":
                waktu = st.text_input("Masukkan Waktu Manual (Contoh: 17:30)", "17:30")
            else:
                waktu = waktu_sel
                
            # Passenger count (TKI & TKA)
            st.markdown("**Jumlah Antar / Jemput**")
            sub_col1, sub_col2 = st.columns(2)
            with sub_col1:
                st.markdown("*Antar:*")
                tki_antar = st.number_input("TKI Antar", min_value=0, value=0, step=1)
                tka_antar = st.number_input("TKA Antar", min_value=0, value=0, step=1)
            with sub_col2:
                st.markdown("*Jemput:*")
                tki_jemput = st.number_input("TKI Jemput", min_value=0, value=0, step=1)
                tka_jemput = st.number_input("TKA Jemput", min_value=0, value=0, step=1)
                
            # Tujuan
            st.markdown("**Rute Tujuan**")
            sub_col3, sub_col4 = st.columns(2)
            with sub_col3:
                tujuan_dari = st.text_input("Dari", "Kantor Pusat")
            with sub_col4:
                tujuan_ke = st.text_input("Ke", "Mess Karyawan")
                
        with col2:
            st.subheader("Live Text Preview")
            
            # Generate target text block
            job_text = generate_job_text(
                tanggal, 
                selected_driver['nama'], 
                waktu, 
                tki_antar, 
                tka_antar, 
                tki_jemput, 
                tka_jemput, 
                tujuan_dari, 
                tujuan_ke, 
                selected_vehicle['nomor']
            )
            
            # Display text code block (which has built-in copy utility in Streamlit)
            st.code(job_text, language=None)
            
            # Clipboard Copy Helper using HTML & JS
            encoded_text = urllib.parse.quote(job_text)
            copy_html = f"""
            <div style="display: flex; gap: 10px;">
                <button onclick="navigator.clipboard.writeText(decodeURIComponent('{encoded_text}')).then(() => alert('Teks disalin ke Clipboard!'));" 
                    style="
                        background-color: #3b82f6; 
                        color: white; 
                        border: none; 
                        padding: 10px 18px; 
                        border-radius: 8px; 
                        cursor: pointer; 
                        font-weight: 600; 
                        font-family: inherit;
                        font-size: 14px;
                    ">
                    📋 Copy Text
                </button>
                <a href="https://wa.me/{selected_driver['no_hp']}?text={encoded_text}" target="_blank" style="text-decoration: none;">
                    <button style="
                        background-color: #25d366; 
                        color: white; 
                        border: none; 
                        padding: 10px 18px; 
                        border-radius: 8px; 
                        cursor: pointer; 
                        font-weight: 600; 
                        font-family: inherit;
                        font-size: 14px;
                    ">
                        💬 Send to WA
                    </button>
                </a>
                <a href="wechat://share?text={encoded_text}" style="text-decoration: none;">
                    <button style="
                        background-color: #1aad19; 
                        color: white; 
                        border: none; 
                        padding: 10px 18px; 
                        border-radius: 8px; 
                        cursor: pointer; 
                        font-weight: 600; 
                        font-family: inherit;
                        font-size: 14px;
                    ">
                        🟢 WeCom Share
                    </button>
                </a>
            </div>
            """
            st.components.v1.html(copy_html, height=55)
            
            st.markdown("---")
            
            # Save to history button
            if st.button("💾 Save to History", use_container_width=True):
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("""
                INSERT INTO job_history (tanggal, driver_name, kendaraan, waktu, tujuan, detail_teks, is_confirmed)
                VALUES (?, ?, ?, ?, ?, ?, 0)
                """, (
                    tanggal.strftime("%Y-%m-%d"),
                    selected_driver['nama'],
                    selected_vehicle['nomor'],
                    waktu,
                    f"{tujuan_dari} - {tujuan_ke}",
                    job_text
                ))
                # Also set driver to "On Duty" (is_available = 0)
                cursor.execute("UPDATE drivers SET is_available = 0 WHERE id = ?", (selected_driver['id'],))
                conn.commit()
                conn.close()
                st.success("Tugas berhasil disimpan ke Riwayat dan Driver di-set ke On Duty!")
                st.rerun()

        st.markdown("---")
        st.subheader("History Log & Job Queue")
        
        # Display the log panel
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM job_history ORDER BY id DESC LIMIT 20")
        history = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        if not history:
            st.info("Belum ada riwayat penugasan.")
        else:
            for idx, h in enumerate(history):
                with st.container():
                    col_h1, col_h2, col_h3 = st.columns([3, 1, 1])
                    with col_h1:
                        st.markdown(f"**Tanggal:** {h['tanggal']} | **Driver:** {h['driver_name']} | **Waktu:** {h['waktu']} | **Mobil:** {h['kendaraan']}")
                        st.text(h['tujuan'])
                    with col_h2:
                        # Confirmed/Unconfirmed status toggler
                        status_label = "Confirmed" if h['is_confirmed'] == 1 else "Unconfirmed"
                        status_color = "green" if h['is_confirmed'] == 1 else "red"
                        st.markdown(f"Status: **:{status_color}[{status_label}]**")
                        
                        if h['is_confirmed'] == 0:
                            if st.button("Confirm", key=f"conf_{h['id']}_{idx}"):
                                conn = get_connection()
                                cursor = conn.cursor()
                                cursor.execute("UPDATE job_history SET is_confirmed = 1 WHERE id = ?", (h['id'],))
                                conn.commit()
                                conn.close()
                                st.success("Job confirmed!")
                                st.rerun()
                    with col_h3:
                        if st.button("Delete", key=f"del_{h['id']}_{idx}"):
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute("DELETE FROM job_history WHERE id = ?", (h['id'],))
                            conn.commit()
                            conn.close()
                            st.info("Tugas dihapus dari riwayat.")
                            st.rerun()
                    st.markdown("---")

# --- MENU 2: DRIVER MANAGEMENT ---
elif menu == "👥 Driver Management":
    st.title("👥 Driver Availability & Management")
    
    # Tabs for Availability overview vs management
    tab1, tab2 = st.tabs(["🚦 Driver Availability & Status", "⚙️ Manage Drivers (Add/Delete)"])
    
    with tab1:
        st.subheader("Daftar Driver & Ketersediaan")
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM drivers ORDER BY nama ASC")
        drivers = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        if not drivers:
            st.info("Belum ada driver terdaftar.")
        else:
            cols = st.columns(3)
            for idx, d in enumerate(drivers):
                with cols[idx % 3]:
                    st.markdown(f"""
                    <div class="card">
                        <h3>👤 {d['nama']}</h3>
                        <p><strong>Perusahaan:</strong> {d['nama_perusahaan']}</p>
                        <p><strong>No HP:</strong> {d['no_hp']}</p>
                        <p><strong>Tipe Mobil Biasa:</strong> {d['tipe_kendaraan']}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Status Button Trigger
                    status_str = "Available" if d['is_available'] == 1 else "On Duty"
                    btn_color = "🟢 Set On Duty" if d['is_available'] == 1 else "🔴 Set Available"
                    
                    st.markdown(f"Status Saat Ini: **{':green[Available]' if d['is_available'] == 1 else ':red[On Duty]'}**")
                    if st.button(btn_color, key=f"toggle_status_{d['id']}_{idx}"):
                        new_status = 0 if d['is_available'] == 1 else 1
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("UPDATE drivers SET is_available = ? WHERE id = ?", (new_status, d['id']))
                        conn.commit()
                        conn.close()
                        st.success(f"Status {d['nama']} berhasil diubah!")
                        st.rerun()
                    st.markdown("<br>", unsafe_allow_html=True)
                    
    with tab2:
        col_m1, col_m2 = st.columns([1, 1])
        
        with col_m1:
            st.subheader("➕ Tambah Driver Baru")
            with st.form("add_driver_form"):
                nama = st.text_input("Nama Driver", placeholder="PANUS")
                nama_perusahaan = st.text_input("Nama Perusahaan", placeholder="CNGR")
                no_hp = st.text_input("Nomor HP (WhatsApp)", placeholder="08xxxxxxxxx")
                tipe_kendaraan = st.text_input("Spesialisasi Tipe Kendaraan", placeholder="Mitsubishi Triton")
                
                submitted = st.form_submit_button("Simpan Driver")
                if submitted:
                    if not nama or not no_hp:
                        st.error("Nama dan No HP wajib diisi!")
                    else:
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("""
                        INSERT INTO drivers (nama, nama_perusahaan, no_hp, tipe_kendaraan, is_available)
                        VALUES (?, ?, ?, ?, 1)
                        """, (nama.upper(), nama_perusahaan, no_hp, tipe_kendaraan))
                        conn.commit()
                        conn.close()
                        st.success(f"Driver {nama.upper()} berhasil ditambahkan!")
                        st.rerun()
                        
        with col_m2:
            st.subheader("❌ Hapus Driver")
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id, nama, tipe_kendaraan FROM drivers ORDER BY nama ASC")
            drivers_list = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            if not drivers_list:
                st.info("Tidak ada driver untuk dihapus.")
            else:
                for idx, dl in enumerate(drivers_list):
                    col_del1, col_del2 = st.columns([3, 1])
                    with col_del1:
                        st.markdown(f"**{dl['nama']}** ({dl['tipe_kendaraan']})")
                    with col_del2:
                        if st.button("Hapus", key=f"del_driver_{dl['id']}_{idx}"):
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute("DELETE FROM drivers WHERE id = ?", (dl['id'],))
                            conn.commit()
                            conn.close()
                            st.success(f"Driver berhasil dihapus!")
                            st.rerun()
                    st.markdown("---")

# --- MENU 3: P2H & OIL CHANGE ---
elif menu == "🔧 P2H & Oil Change Monitor":
    st.title("🔧 P2H Vehicle Monitoring & Oil Change Schedule")
    
    # Dialog definition for P2H
    @st.dialog("Cek Kondisi Kendaraan (P2H)")
    def open_p2h_dialog(vehicle):
        st.subheader(f"Form P2H: {vehicle['nomor']} ({vehicle['tipe']})")
        
        status_kondisi = st.selectbox("Status Kondisi", ["Aman", "Rusak"], index=0 if vehicle['status'] == "Aman" else 1)
        
        st.markdown("**Checklist / Detail Komponen yang Rusak**")
        rem = st.checkbox("Sistem Rem Bermasalah")
        ban = st.checkbox("Ban Gundul / Bocor")
        lampu = st.checkbox("Lampu Mati (Utama / Sein / Rem)")
        mesin = st.checkbox("Mesin Bunyi Tidak Wajar / Overheat")
        oli = st.checkbox("Kebocoran Oli / Cairan Pendingin")
        body = st.checkbox("Body Penyok / Kerusakan Eksterior")
        lainnya = st.checkbox("Lainnya (Tulis di Catatan)")
        
        # Build damage details string
        damage_list = []
        if rem: damage_list.append("Rem")
        if ban: damage_list.append("Ban")
        if lampu: damage_list.append("Lampu")
        if mesin: damage_list.append("Mesin")
        if oli: damage_list.append("Kebocoran Oli/Cairan")
        if body: damage_list.append("Kerusakan Body")
        if lainnya: damage_list.append("Lainnya")
        
        detail_kerusakan = ", ".join(damage_list) if damage_list else "Tidak ada"
        
        tanggal_report = st.date_input("Tanggal Report Kerusakan", datetime.date.today())
        
        is_diperbaiki = st.checkbox("Sudah Diperbaiki?")
        tanggal_perbaikan = None
        if is_diperbaiki:
            tanggal_perbaikan = st.date_input("Tanggal Selesai Diperbaiki", datetime.date.today())
            
        catatan = st.text_area("Catatan Tambahan / Detail Kerusakan Spesifik")
        
        if st.button("Simpan Data P2H", use_container_width=True):
            conn = get_connection()
            cursor = conn.cursor()
            
            # Save record
            tgl_repair_str = tanggal_perbaikan.strftime("%Y-%m-%d") if tanggal_perbaikan else None
            cursor.execute("""
            INSERT INTO p2h_records (vehicle_id, tanggal_report, tanggal_perbaikan, status, detail_kerusakan, catatan)
            VALUES (?, ?, ?, ?, ?, ?)
            """, (
                vehicle['id'],
                tanggal_report.strftime("%Y-%m-%d"),
                tgl_repair_str,
                status_kondisi,
                detail_kerusakan,
                catatan
            ))
            
            # Update vehicle main status
            new_vehicle_status = "Aman" if (status_kondisi == "Aman" or is_diperbaiki) else "Rusak"
            cursor.execute("UPDATE vehicles SET status = ? WHERE id = ?", (new_vehicle_status, vehicle['id']))
            conn.commit()
            conn.close()
            st.success("Data P2H dan Status Mobil berhasil diperbarui!")
            st.rerun()
            
        st.markdown("---")
        st.subheader("Riwayat Pemeriksaan P2H")
        
        # Fetch historical records for this specific vehicle
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
        SELECT * FROM p2h_records WHERE vehicle_id = ? ORDER BY id DESC
        """, (vehicle['id'],))
        records = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        if not records:
            st.info("Belum ada riwayat P2H untuk kendaraan ini.")
        else:
            for r in records:
                st.markdown(f"""
                **Tanggal Report:** {r['tanggal_report']} | **Status Kondisi:** {r['status']}
                *   **Komponen Rusak:** {r['detail_kerusakan']}
                *   **Tanggal Diperbaiki:** {r['tanggal_perbaikan'] if r['tanggal_perbaikan'] else 'Belum diperbaiki'}
                *   **Catatan:** {r['catatan'] if r['catatan'] else '-'}
                """)
                st.markdown("---")

    # Fetch vehicles
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM vehicles ORDER BY nomor ASC")
    vehicles = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    st.subheader("Status Armada & Jadwal Perawatan")
    
    # Grid display of vehicles
    cols = st.columns(2)
    for idx, v in enumerate(vehicles):
        with cols[idx % 2]:
            status_class = "badge-aman" if v['status'] == "Aman" else "badge-rusak"
            
            # Render card
            st.markdown(f"""
            <div class="card">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <h2>🚗 {v['nomor']}</h2>
                    <span class="{status_class}">{v['status']}</span>
                </div>
                <p><strong>Tipe:</strong> {v['tipe']}</p>
                <p><strong>Terakhir Ganti Oli:</strong> {v['terakhir_oli']}</p>
                <p><strong>Jadwal Ganti Oli Berikutnya:</strong> {v['jadwal_oli_berikutnya']}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Open Dialog button
            if st.button(f"🔍 Cek Kondisi & P2H ({v['nomor']})", key=f"p2h_btn_{v['id']}_{idx}"):
                open_p2h_dialog(v)
            st.markdown("<br>", unsafe_allow_html=True)
            
    # Add new vehicle option in sidebar or under the list
    st.markdown("---")
    st.subheader("➕ Tambah Kendaraan Baru")
    with st.form("add_vehicle_form"):
        col_v1, col_v2 = st.columns(2)
        with col_v1:
            nomor = st.text_input("Nomor Lambung / Plat Kendaraan", placeholder="MB 17")
            tipe = st.text_input("Tipe/Merk Kendaraan", placeholder="Toyota Hilux")
        with col_v2:
            terakhir_oli = st.date_input("Tanggal Terakhir Oli", datetime.date.today())
            jadwal_oli_berikutnya = st.date_input("Jadwal Oli Berikutnya", datetime.date.today() + datetime.timedelta(days=90))
            
        submitted = st.form_submit_button("Simpan Kendaraan")
        if submitted:
            if not nomor or not tipe:
                st.error("Nomor Lambung dan Tipe Kendaraan wajib diisi!")
            else:
                conn = get_connection()
                cursor = conn.cursor()
                try:
                    cursor.execute("""
                    INSERT INTO vehicles (nomor, tipe, status, terakhir_oli, jadwal_oli_berikutnya)
                    VALUES (?, ?, 'Aman', ?, ?)
                    """, (nomor.upper(), tipe, terakhir_oli.strftime("%Y-%m-%d"), jadwal_oli_berikutnya.strftime("%Y-%m-%d")))
                    conn.commit()
                    st.success(f"Kendaraan {nomor.upper()} berhasil ditambahkan!")
                except sqlite3.IntegrityError:
                    st.error("Nomor lambung kendaraan sudah terdaftar!")
                conn.close()
                st.rerun()
