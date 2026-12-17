# SRS_PROJECT_CONTEXT.md — Konteks Proyek untuk Penyusunan Software Requirements Specification (SRS)

Dokumen ini disusun berdasarkan inspeksi langsung terhadap struktur folder dan kode sumber aktual di workspace `capstone-lstm-backup` untuk menjadi referensi utama penyusunan **Software Requirements Specification (SRS)** (mengacu pada standar IEEE 830 / ISO/IEC/IEEE 29148).

---

## 1. Identitas & Gambaran Umum Proyek

- **Nama Aplikasi:** VEKTORIS (*Prediksi Saham*)
- **Judul Besar / Proyek:** *Penerapan Long Short-Term Memory (LSTM) dengan Lookback Window untuk Prediksi Harga Penutupan Saham Sektor Perbankan Berbasis Dashboard*
- **Topik / Domain:** Dashboard Web Prediksi Harga Penutupan Harian Saham Sektor Perbankan Indonesia (IDX) menggunakan model *Deep Learning* **Long Short-Term Memory (LSTM)** dengan variasi *lookback window* (`21`, `42`, `63`, `126` hari bursa).
- **Cakupan Emiten Inti Dashboard:** 4 emiten bank utama di Bursa Efek Indonesia (IDX):
  1. `BBCA` — PT Bank Central Asia Tbk
  2. `BBRI` — PT Bank Rakyat Indonesia (Persero) Tbk
  3. `BMRI` — PT Bank Mandiri (Persero) Tbk
  4. `BBNI` — PT Bank Negara Indonesia (Persero) Tbk
- **Prinsip Operasional Model:**
  - Aplikasi web **tidak melakukan proses training** di server produksi; seluruh model adalah *pre-trained model* dari eksperimen Google Colab yang disimpan sebagai artefak `.keras`/`.h5`, scaler `.joblib`, dan metadata `.json` di `ml_services/models/`.
  - Dashboard menerapkan kebijakan *best-model-only*: untuk setiap emiten, sistem otomatis memilih 1 model aktif dengan nilai `wfv_mape` (Walk-Forward Validation MAPE) terendah.

---

## 2. Struktur Folder Proyek Aktual

| Direktori / File | Peran & Isi Utama |
| :--- | :--- |
| `app/Http/Controllers/Auth/` | `LoginController`, `SignupController`, `OtpVerificationController` (autentikasi & verifikasi OTP) |
| `app/Http/Controllers/Admin/` | `PreTrainedModelController` (CRUD model), `DatasetController` (tarik Yahoo Finance, refresh, upload CSV, hapus dataset) |
| `app/Http/Controllers/ExportController.php` | Ekspor laporan prediksi ke format CSV dan PDF |
| `app/Http/Controllers/WatchlistController.php` | Pengelolaan daftar pantau (*watchlist*) pengguna |
| `app/Http/Middleware/EnsureUserIsAdmin.php` | Middleware otorisasi khusus role `administrator` (HTTP 403 jika bukan admin) |
| `app/Livewire/StockPrediction.php` | Komponen utama dashboard prediksi interaktif (Livewire 4) |
| `app/Models/` | Eloquent models: `User`, `Stock`, `StockPrice`, `PreTrainedModel`, `Prediction`, `Watchlist` |
| `app/Services/` | `PredictionService`, `OtpService`, `ModelMetadataReader`, `OhlcvCsvParser`, `YfinanceClient` |
| `config/services.php` | Konfigurasi endpoint layanan ML (`services.lstm.url`, default `http://127.0.0.1:8001`) |
| `database/migrations/` | Skema tabel SQLite (`users`, `stocks`, `stock_prices`, `pre_trained_models`, `predictions`, `watchlists`) |
| `docs/uml-diagrams.puml` | Spesifikasi diagram UML (Activity & Sequence Diagram) dalam sintaks PlantUML |
| `ml_services/main.py` | Microservice Python FastAPI (port `8001`) untuk inferensi `/predict`, `/evaluate`, `/fetch-ohlcv`, dan `/health` |
| `resources/views/` | Blade templates, komponen layout (`layouts/app.blade.php`), `landing.blade.php`, `livewire/stock-prediction.blade.php`, view `auth/`, `watchlists/`, `admin/`, dan `exports/` |
| `routes/web.php` | Definisi seluruh rute web, grouping middleware (`guest`, `auth`, `verified`, `admin`), dan rate limiter |

---

## 3. Arsitektur & Spesifikasi Teknologi

### 3.1. Stack Teknologi
- **Backend Web:** PHP `^8.2`, Laravel Framework `^12.0`, Livewire `^4.4`, `barryvdh/laravel-dompdf` `^3.1`.
- **Frontend:** Blade, Alpine.js (terintegrasi dengan Livewire), Tailwind CSS `^4.3.5`, Vite `^7.0.7`, ApexCharts `^8.8.2`.
- **Database:** SQLite (`database/database.sqlite`).
- **ML Microservice:** Python FastAPI (`ml_services/main.py`), Uvicorn, TensorFlow/Keras, scikit-learn, joblib, pandas, numpy, yfinance.

### 3.2. Pola Komunikasi Antar-Komponen
1. **Browser ↔ Laravel/Livewire:** HTTP/AJAX & event Livewire (`prediction-loaded`, `technical-loaded`, `forecast-updated`, `prediction-loading`).
2. **Laravel ↔ SQLite:** Eloquent ORM (Read/Write).
3. **Laravel ↔ FastAPI (`ml_services`):** HTTP REST via `PredictionService` & `YfinanceClient` ke `LSTM_API_URL` (`http://127.0.0.1:8001`).
4. **FastAPI ↔ SQLite:** Koneksi read-only (`?mode=ro`) untuk membaca data harga penutupan terbaru (`stock_prices` / `predictions`).
5. **FastAPI ↔ Yahoo Finance:** Library `yfinance` (`auto_adjust=False`) untuk mengambil data OHLCV emiten IDX (`.JK`).

---

## 4. Aktor & Kelas Pengguna (*User Classes*)

| Aktor | Hak Akses & Deskripsi |
| :--- | :--- |
| **Guest (Pengunjung Belum Login)** | Mengakses halaman landing (`/`), halaman registrasi (`/signup`), dan halaman masuk (`/login`). |
| **Unverified User** | Pengguna yang sudah terdaftar/login namun belum memverifikasi email via OTP; hanya dapat mengakses `/verify-account` dan `/logout`. |
| **User / Visitor (Verified)** | Pengguna terautentikasi dan terverifikasi (`auth`, `verified`); dapat mengakses `/dashboard`, memilih emiten, mengatur horizon & analisa teknikal, mengekspor CSV/PDF, serta mengelola `/watchlists`. |
| **Administrator** | Pengguna dengan `role === 'administrator'` (lolos middleware `admin` / `EnsureUserIsAdmin`); memiliki seluruh akses User ditambah akses penuh ke `/admin/models` dan `/admin/datasets`. |

---

## 5. Kebutuhan Fungsional (*Functional Requirements* — Acuan SRS)

### FR-01: Halaman Landing Publik (`/`)
- Menampilkan informasi proyek, daftar 4 emiten perbankan (`BBCA`, `BBNI`, `BBRI`, `BMRI`), dan navigasi menuju `/login` atau `/signup` (atau `/dashboard` jika sudah terautentikasi).

### FR-02: Autentikasi, Registrasi, & Verifikasi OTP
- **Registrasi (`/signup`):** Pengguna mendaftar melalui `SignupController::store`, sistem membuat akun dan mengirim kode OTP 6 digit melalui `OtpService::issue()`, lalu mengarahkan ke `/verify-account` (`verification.notice`).
- **Verifikasi OTP (`/verify-account`):**
  - Kode OTP disimpan dalam bentuk hash (`Hash::make`), berlaku **10 menit** (`TTL_MINUTES = 10`), dengan batas **maksimal 5 percobaan salah** (`MAX_ATTEMPTS = 5`).
  - Endpoint verifikasi dibatasi rate limit `throttle:6,1`; kirim ulang OTP (`/verify-account/resend`) dibatasi `throttle:3,1`.
  - Setelah berhasil (`OtpVerificationController::verify`), pengguna diarahkan ke `/dashboard`.
- **Login (`/login`) & Logout (`/logout`):** `LoginController::store` dibatasi `throttle:5,1` dan mengarahkan pengguna ke `/dashboard`.

### FR-03: Dashboard Prediksi Saham (`/dashboard/{ticker?}`)
- **Pemuatan 2 Tahap (Asinkron):**
  1. **Tahap 1 (`wire:init="init"`):** Menampilkan skeleton awal (`$ready = false`), lalu memuat data historis & hasil evaluasi model dari SQLite (`PredictionService::series()`, `PredictionService::technical()`), mengirim event `prediction-loaded` & `technical-loaded`, dan menggambar grafik ApexCharts (`draw()` & `chart.render()`).
  2. **Tahap 2 (`$wire.loadForecast()`):** Setelah grafik historis selesai digambar, browser memanggil `loadForecast()` untuk mengambil proyeksi **20 hari bursa ke depan** (`MAX_HORIZON = 20`) dari `PredictionService::nextDay()`. Jika cache kosong, sistem memanggil FastAPI `GET /predict?ticker=...&lookback=...&horizon=20` dan menyimpannya ke cache selama **10 menit**. Hasil dikirim lewat event `forecast-updated` dan ditambahkan ke grafik via `chart.updateSeries(..., false)`.
- **Pemilihan Emiten:** Pengguna dapat memilih salah satu dari 4 emiten bank melalui dropdown pencarian (Alpine.js) atau kartu emiten (`$wire.selectStock(ticker)`).
- **Slider Horizon Prediksi:** Pengguna dapat menggeser horizon `1–20` hari bursa (`wire:model.live.debounce.250ms="horizon"`). Sistem membaca cache proyeksi 20 hari, memotong array (`array_slice`) sesuai nilai horizon, menghitung selisih (`delta`) dan persentase (`pct`) terhadap penutupan aktual terakhir, lalu memperbarui grafik tanpa memanggil ulang API Python.
- **Analisa Teknikal:** Menampilkan grafik OHLCV/Close (dengan fallback `close_only` jika OHLCV belum tersedia), filter rentang waktu (`3M`, `6M`, `1Y`, `All`), indikator `SMA` (`7`, `14`, `20`, `50`), dan overlay `Support & Resistance` (`showSnr`).

### FR-04: Ekspor Laporan (`/export/{ticker}/{lookback}/{format}`)
- `ExportController` memvalidasi `lookback` dalam `[21, 42, 63, 126]` dan `format` dalam `['csv', 'pdf']`:
  - **CSV:** Streaming download (`cursor()`) seluruh baris tabel `predictions` dengan BOM UTF-8 dan header komentar `#` berisi metrik WFV & Holdout.
  - **PDF:** Render view `exports.prediction` menggunakan `DomPDF` berisi ringkasan metrik dan baris fase `holdout` serta `forecast`.

### FR-05: Manajemen Watchlist (`/watchlists`)
- `WatchlistController` menyediakan fitur melihat daftar pantau pengguna (`index`), menambahkan emiten (`store` dengan `firstOrCreate`), dan menghapus emiten dari daftar pantau (`destroy`).

### FR-06: Manajemen Pre-Trained Model (`/admin/models` — Khusus Admin)
- `PreTrainedModelController` menyediakan CRUD model:
  - Mendukung 2 tipe model: `price_scaled` (unggah `.keras`/`.h5` maks 50 MB, `.joblib` maks 10 MB, `.json` opsional maks 1 MB ke `ml_services/models`) dan `general_return` (memakai artefak model general bersama).
  - Setiap perubahan (`store`, `update`, `destroy`) otomatis membersihkan cache proyeksi (`forgetForecasts()`) dan menyinkronkan prediksi holdout (`syncHoldoutPredictions()`).

### FR-07: Manajemen Dataset OHLCV (`/admin/datasets` — Khusus Admin)
- `DatasetController` menyediakan pengelolaan dataset harga saham:
  - `fetch()`: Menarik data OHLCV rentang tanggal tertentu dari Yahoo Finance melalui FastAPI `GET /fetch-ohlcv` (`YfinanceClient`) untuk emiten baru maupun existing.
  - `refresh()`: Memperbarui data terbaru emiten hingga hari ini (mundur 7 hari dari `data_end_date` untuk koreksi nilai sementara).
  - `store()`: Unggah berkas CSV/TXT (maks 20 MB) secara offline melalui `OhlcvCsvParser`.
  - `destroy()`: Menghapus data harga (dan opsional emiten/model terkait).

---

## 6. Model Data Utama (Skema SQLite)

1. **`users`:** `id`, `name`, `email`, `password`, `role` (`visitor` / `administrator`), `email_verified_at`, `otp_code` (hashed), `otp_expires_at`, `otp_attempts`.
2. **`stocks`:** `id`, `ticker` (unik, 4 huruf), `name`, `sector`, `data_start_date`, `data_end_date`.
3. **`stock_prices`:** `id`, `stock_id` (FK), `date`, `open`, `high`, `low`, `close`, `volume`.
4. **`pre_trained_models`:** `id`, `stock_id` (FK), `lookback_window` (`21|42|63|126`), `model_type` (`price_scaled|general_return`), `base_model_id` (nullable FK transfer), `file_path`, `file_format`, `is_active`, `wfv_mae`, `wfv_rmse`, `wfv_mape`, `holdout_mae`, `holdout_rmse`, `holdout_mape`, `trained_at`.
5. **`predictions`:** `id`, `pre_trained_model_id` (FK cascade), `date`, `phase` (`wfv|holdout|forecast`), `fold`, `actual_price`, `predicted_price`, `abs_error`, `pct_error`.
6. **`watchlists`:** `id`, `user_id` (FK), `stock_id` (FK).

---

## 7. Antarmuka Eksternal & Integrasi

| Antarmuka | Protokol / Endpoint | Keterangan |
| :--- | :--- | :--- |
| **FastAPI Health** | `GET /health` | Pengecekan status kesiapan layanan ML |
| **FastAPI Predict** | `GET /predict?ticker={t}&lookback={lb}&horizon={h}` | Inferensi rekursif 1–20 hari bursa ke depan |
| **FastAPI Evaluate** | `GET /evaluate` | Sinkronisasi prediksi & metrik evaluasi holdout |
| **FastAPI Fetch OHLCV** | `GET /fetch-ohlcv?symbol={s}.JK&start=...&end=...` | Pengambilan data historis dari Yahoo Finance |

---

## 8. Atribut Kualitas & Kebutuhan Non-Fungsional (*Non-Functional Requirements*)

1. **Kinerja & Responsivitas:**
   - Pemuatan dashboard dipisah 2 tahap agar UI grafik historis tampil cepat tanpa menunggu respons API Python.
   - Cache proyeksi 20 hari selama 10 menit + *in-request memoization* (`$forecastMemo`) mencegah panggilan HTTP berulang ke FastAPI; pergeseran slider horizon (`1–20`) diproses dari cache dengan debounce 250 ms.
   - Ekspor CSV menggunakan `cursor()` untuk efisiensi memori.
2. **Keandalan & *Graceful Degradation*:**
   - Jika FastAPI tidak aktif atau gagal merespons (connect timeout 3 detik, timeout 35 detik), `PredictionService::nextDay()` mengaktifkan *circuit breaker* cache `:down` selama 15 detik dan mengembalikan `null` sehingga dashboard historis dan analisa teknikal tetap berjalan normal.
   - Koneksi SQLite pada FastAPI dibuka dengan mode `read-only` (`?mode=ro`) untuk mencegah *database lock* saat Laravel menulis.
3. **Keamanan & Otorisasi:**
   - Proteksi rute berbasis middleware bertingkat (`guest`, `auth`, `verified`, `admin`).
   - *Rate limiting* pada login (`5/menit`), verifikasi OTP (`6/menit`), dan kirim ulang OTP (`3/menit`).
   - Penyimpanan OTP ter-hash dengan kedaluwarsa 10 menit dan batas 5 kali salah.
   - Validasi tipe dan ukuran berkas unggahan (`.keras`/`.h5` ≤ 50 MB, `.joblib` ≤ 10 MB, `.json` ≤ 1 MB, `.csv` ≤ 20 MB).
4. **Batasan Sistem & Disclaimer:**
   - Aplikasi bersifat akademik untuk analisis dan simulasi prediksi, bukan rekomendasi transaksi atau saran investasi finansial.
