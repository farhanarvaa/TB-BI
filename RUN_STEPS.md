# Langkah Menjalankan Proyek (MySQL + ETL + Streamlit)

1. Install dependency:

```powershell
& ".venv\Scripts\python.exe" -m pip install -r requirements.txt
```

2. Siapkan file environment dari template:

```powershell
Copy-Item .env.example .env
```

3. Edit file `.env` sesuai kredensial MySQL Anda.

4. Buat database dan user MySQL (opsional user khusus) dengan menjalankan `data mart.sql`.

5. Pastikan file CSV (misalnya `DataCo_200row.csv` atau `DataCoSupplyChainDataset.csv` sesuai dengan isi `CSV_FILE` di `.env`) ada di root folder proyek.

6. Jalankan ETL untuk load data ke MySQL (opsional jika data belum ada di database):

```powershell
& ".venv\Scripts\python.exe" ETL/etl_to_mysql.py
```

7. Jalankan dashboard Streamlit:

```powershell
& ".venv\Scripts\python.exe" -m streamlit run dashboard/app.py
```

Jika koneksi gagal, periksa nilai `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_TABLE`, dan `CSV_FILE` di `.env`.
