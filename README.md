# UAS Sistem Paralel dan Terdistribusi

## Event-Driven Publish–Subscribe Aggregator

Repository ini berisi implementasi tugas **UAS Sistem Paralel dan Terdistribusi** berupa sistem terdistribusi berbasis **Publish–Subscribe** yang dijalankan sebagai **multi-service architecture** menggunakan **Docker Compose**. Fokus utama sistem adalah **idempotency**, **deduplication**, **transaksi database**, dan **kontrol konkurensi** (Bab 8–9).

---

## Arsitektur Sistem

Sistem terdiri dari tiga layanan utama:

- **aggregator**  
  API berbasis FastAPI yang menerima event, melakukan validasi, deduplikasi, dan pemrosesan statistik secara transaksional.

- **publisher**  
  Generator event yang mengirimkan event ke aggregator, termasuk event duplikat untuk menguji semantik *at-least-once delivery*.

- **storage (PostgreSQL)**  
  Database persisten untuk menyimpan event unik dan statistik sistem menggunakan Docker volume.

Seluruh layanan berjalan pada jaringan internal Docker Compose tanpa ketergantungan pada layanan eksternal publik.

---

## Teknologi

- Python 3.11
- FastAPI
- PostgreSQL 16
- Docker & Docker Compose
- Pytest

---

## Menjalankan Sistem

### Build dan Jalankan
```bash
docker compose up --build
```

### Cek Container
```bash
docker ps
```

### Akses API
- Base URL: http://localhost:8080
- Statistik sistem: http://localhost:8080/stats

---

## Endpoint API

### POST `/publish`
Mengirim satu event ke sistem.

Contoh payload:
```json
{
  "topic": "test",
  "event_id": "uuid-1234",
  "timestamp": "2025-01-01T10:00:00Z",
  "source": "publisher",
  "payload": { "message": "hello" }
}
```

### GET `/events?topic=...`
Mengambil daftar event unik berdasarkan topic.

### GET `/stats`
Menampilkan statistik:
- `unique_processed`
- `duplicate_dropped`

---

## Idempotency & Deduplication

Setiap event diidentifikasi menggunakan kombinasi `(topic, event_id)` dengan **unique constraint** pada database. Event yang dikirim ulang tidak diproses ulang dan dicatat sebagai duplikasi. Pendekatan ini memberikan efek *exactly-once processing* secara logis.

---

## Transaksi & Konkurensi (Bab 8–9)

- Pemrosesan event dilakukan dalam satu transaksi database.
- Deduplication dan update statistik bersifat atomik.
- Kontrol konkurensi menggunakan **unique constraint + upsert**, sehingga sistem bebas dari *race condition* dan *lost update*.

---

## Pengujian

Automated testing dilakukan menggunakan **pytest**.

### Menjalankan Test
```bash
python -m pytest tests/
```

Total terdapat **14 unit dan integration test** yang mencakup:
- API basic
- Validasi event
- Deduplication
- Batch publish (loop)
- Konkurensi paralel

---

## Pengujian Performa

Pengujian performa dilakukan menggunakan script `loop_publish.py`:
- Total event dikirim: >30.000
- Event unik diproses: >20.000
- Duplikasi: >30%

Sistem tetap konsisten dan responsif di bawah beban tinggi.

---

## Persistensi & Crash Recovery

Data disimpan menggunakan Docker volume. Setelah container dihentikan dan dijalankan ulang, data statistik tetap tersedia, membuktikan dukungan terhadap crash recovery.

---

## Struktur Repository

```
.
├── aggregator/
├── publisher/
├── tests/
├── docker-compose.yml
├── loop_publish.py
├── report.md
└── README.md
```

---

## Referensi

Coulouris, G., Dollimore, J., Kindberg, T., & Blair, G. (2011).  
*Distributed Systems: Concepts and Design* (5th ed.). Addison-Wesley.

Coulouris, G., Dollimore, J., Kindberg, T., & Blair, G. (2023).  
*Distributed Systems* (4th ed.). Pearson.
