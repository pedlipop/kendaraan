import sqlite3
import os

DB_PATH = "vehicle_monitoring.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    db_exists = os.path.exists(DB_PATH)
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS drivers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nama TEXT NOT NULL,
        nama_perusahaan TEXT,
        no_hp TEXT,
        tipe_kendaraan TEXT,
        is_available INTEGER DEFAULT 1
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS vehicles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nomor TEXT UNIQUE NOT NULL,
        tipe TEXT,
        status TEXT DEFAULT 'Aman',
        terakhir_oli TEXT,
        jadwal_oli_berikutnya TEXT
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS job_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tanggal TEXT,
        driver_name TEXT,
        kendaraan TEXT,
        waktu TEXT,
        tujuan TEXT,
        detail_teks TEXT,
        is_confirmed INTEGER DEFAULT 0
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS p2h_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        vehicle_id INTEGER,
        tanggal_report TEXT,
        tanggal_perbaikan TEXT,
        status TEXT,
        detail_kerusakan TEXT,
        catatan TEXT,
        FOREIGN KEY(vehicle_id) REFERENCES vehicles(id)
    )
    """)
    
    conn.commit()
    
    # Seed dummy data if tables are empty
    cursor.execute("SELECT COUNT(*) FROM drivers")
    if cursor.fetchone()[0] == 0:
        drivers_data = [
            ("PANUS", "CNGR", "081234567890", "Mitsubishi Triton", 1),
            ("HENDRA", "CNGR", "082234567891", "Toyota Hiace", 1),
            ("AGUS", "PT. Mitra", "083234567892", "Toyota Avanza", 1),
            ("BUDI", "CNGR", "084234567893", "Mitsubishi Triton", 0)
        ]
        cursor.executemany("""
        INSERT INTO drivers (nama, nama_perusahaan, no_hp, tipe_kendaraan, is_available)
        VALUES (?, ?, ?, ?, ?)
        """, drivers_data)
        
    cursor.execute("SELECT COUNT(*) FROM vehicles")
    if cursor.fetchone()[0] == 0:
        vehicles_data = [
            ("MB 13", "Mitsubishi Triton", "Aman", "2026-06-01", "2026-09-01"),
            ("MB 14", "Toyota Hiace", "Aman", "2026-05-15", "2026-08-15"),
            ("MB 15", "Toyota Avanza", "Rusak", "2026-04-20", "2026-07-20"),
            ("MB 16", "Mitsubishi L300 Box", "Aman", "2026-06-10", "2026-09-10")
        ]
        cursor.executemany("""
        INSERT INTO vehicles (nomor, tipe, status, terakhir_oli, jadwal_oli_berikutnya)
        VALUES (?, ?, ?, ?, ?)
        """, vehicles_data)
        
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")
