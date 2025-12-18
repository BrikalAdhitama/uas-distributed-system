# Laporan UAS Sistem Paralel dan Terdistribusi

## 1. Ringkasan Sistem dan Arsitektur

Sistem yang dibangun pada tugas UAS ini merupakan **sistem event-driven berbasis Publish–Subscribe** yang dijalankan secara **multi-service** menggunakan **Docker Compose**. Sistem terdiri dari tiga komponen utama, yaitu **aggregator**, **publisher**, dan **storage (PostgreSQL)**. Seluruh layanan berjalan pada jaringan internal Docker tanpa ketergantungan pada layanan eksternal publik.

Aggregator berperan sebagai pusat penerimaan dan pemrosesan event. Publisher berfungsi sebagai generator event (termasuk duplikasi) untuk menguji ketahanan sistem. PostgreSQL digunakan sebagai *persistent deduplication store* untuk menjamin idempotency dan konsistensi data.

Arsitektur ini dipilih untuk merepresentasikan karakteristik sistem terdistribusi, yaitu konkurensi, kegagalan parsial, dan komunikasi asinkron, sebagaimana dibahas dalam buku *Distributed Systems: Concepts and Design*.

---

## 2. Keputusan Desain

### 2.1 Idempotency dan Deduplication

Sistem menerapkan **idempotent consumer** dengan menyimpan pasangan `(topic, event_id)` ke dalam tabel database yang memiliki **unique constraint**. Setiap event yang diterima akan dicatat terlebih dahulu. Jika terjadi konflik, event dikenali sebagai duplikat dan tidak diproses ulang.

Pendekatan ini memastikan bahwa meskipun event dikirim lebih dari satu kali (at-least-once delivery), sistem tetap memproses setiap event secara logis tepat satu kali.

### 2.2 Transaksi dan Konkurensi (Bab 8–9)

Pemrosesan event dilakukan di dalam satu transaksi database untuk menjamin **Atomicity** dan **Consistency**. Operasi insert deduplication dan update statistik dilakukan secara atomik menggunakan mekanisme *upsert* (`ON CONFLICT DO NOTHING`).

Kontrol konkurensi dicapai dengan memanfaatkan mekanisme **unique constraint** pada database sebagai *optimistic concurrency control*, sehingga sistem bebas dari *race condition* dan *lost update* meskipun beberapa worker memproses event secara paralel.

### 2.3 Ordering dan Retry

Sistem tidak mengharuskan *total ordering*. Ordering praktis dilakukan menggunakan `timestamp` untuk konteks bisnis. Jika terjadi keterlambatan atau retry akibat kegagalan jaringan, deduplication menjamin bahwa hasil akhir tetap konsisten.

---

## 3. Pengujian Sistem

### 3.1 Pengujian Publish Event

Proses publish event diuji melalui endpoint **POST `/publish`** dengan mengirimkan event sesuai skema yang ditentukan. Event yang dikirim memperoleh respons sukses dari sistem, menandakan bahwa aggregator berhasil menerima event.

Event yang dikirim ulang dengan `event_id` yang sama tidak diproses ulang dan dicatat sebagai duplikasi. Hal ini dibuktikan melalui perubahan nilai statistik pada endpoint **GET `/stats`**.

### 3.2 Pengujian Otomatis (Automated Testing)

Pengujian sistem dilakukan menggunakan **pytest** terhadap sistem yang berjalan di Docker Compose. Sebanyak **14 unit dan integration test** dijalankan, mencakup:
- Pengujian endpoint API
- Validasi skema event
- Deduplikasi event
- Pengujian batch request
- Pengujian konkurensi paralel

Seluruh pengujian berhasil dijalankan tanpa kegagalan, yang ditunjukkan dengan status **14 passed**. Hal ini membuktikan bahwa mekanisme idempotency, deduplication, dan kontrol transaksi berjalan dengan benar.

### 3.3 Pengujian Performa

Pengujian performa dilakukan dengan mengirimkan event secara berulang menggunakan script loop otomatis. Total event yang dikirim melebihi **30.000 event**, dengan sekitar **33% event duplikat**.

Berdasarkan hasil endpoint **GET `/stats`**, sistem mencatat:
- **20.096 event unik berhasil diproses**
- **10.192 event duplikat berhasil dibuang**

Hasil ini membuktikan bahwa sistem memenuhi persyaratan performa minimum, mampu menangani beban tinggi, dan tetap konsisten dalam membedakan event unik dan duplikat.

---

## 4. Persistensi dan Crash Recovery

Data sistem disimpan menggunakan **Docker volume** sehingga terpisah dari siklus hidup container. Pengujian dilakukan dengan menghentikan dan menjalankan ulang container. Setelah restart, data statistik tetap tersedia, yang membuktikan bahwa sistem memiliki ketahanan terhadap *crash* dan mendukung *recovery*.

---

## 5. Bagian Teori (T1–T10)

### T1 (Bab 1): Karakteristik Sistem Terdistribusi dan Trade-off Pub-Sub Aggregator

Sistem terdistribusi memiliki tiga karakteristik utama, yaitu konkurensi komponen, tidak adanya global clock, dan kemungkinan terjadinya kegagalan parsial secara independen (Coulouris, Dollimore, Kindberg, & Blair, 2011, Bab 1). Konkurensi muncul karena beberapa komponen sistem berjalan secara paralel dan berkomunikasi melalui jaringan. Tidak adanya global clock menyebabkan urutan kejadian antar node tidak dapat diasumsikan konsisten. Selain itu, kegagalan pada satu komponen tidak serta-merta menghentikan keseluruhan sistem.

Dalam konteks rancangan Pub-Sub aggregator, karakteristik tersebut menimbulkan trade-off desain yang signifikan. Model publish–subscribe memberikan *loose coupling* antara publisher dan aggregator sehingga meningkatkan skalabilitas dan toleransi kegagalan (Coulouris et al., 2011). Publisher tidak perlu mengetahui kondisi aggregator saat event dikirim. Namun, trade-off yang muncul adalah hilangnya jaminan sinkronisasi dan meningkatnya kompleksitas pengelolaan konsistensi data.

Pada sistem ini, trade-off tersebut diatasi dengan memprioritaskan availability dan fault tolerance dibandingkan konsistensi instan. Event dapat diterima meskipun terjadi keterlambatan pemrosesan, dan konsistensi dicapai secara bertahap melalui mekanisme deduplikasi dan idempotency, sesuai dengan karakteristik sistem terdistribusi yang dibahas dalam Coulouris et al. (2011).

---

### T2 (Bab 2): Kapan Memilih Publish–Subscribe dibanding Client–Server

Arsitektur publish–subscribe lebih tepat digunakan dibandingkan model client–server ketika sistem membutuhkan *decoupling* baik secara temporal maupun spasial (Coulouris et al., 2011). Pada arsitektur client–server, klien dan server harus aktif secara bersamaan untuk melakukan komunikasi. Jika server tidak tersedia, permintaan klien akan gagal.

Sebaliknya, pada publish–subscribe, publisher dapat mengirim event tanpa mengetahui apakah konsumen sedang aktif. Hal ini sangat penting pada sistem dengan tingkat event tinggi dan pola komunikasi *one-to-many*. Dalam konteks aggregator, event yang sama dapat dikonsumsi oleh beberapa komponen pemrosesan tanpa membebani publisher.

Secara teknis, publish–subscribe meningkatkan skalabilitas karena beban distribusi pesan dipindahkan ke mekanisme perantara. Sistem juga lebih mudah dikembangkan karena penambahan konsumen baru tidak memerlukan perubahan pada publisher. Pada sistem UAS ini, pendekatan publish–subscribe memungkinkan publisher mengirim ribuan event tanpa menunggu respons pemrosesan, sementara aggregator memproses event secara asinkron dan paralel.

---

### T3 (Bab 3): At-least-once vs Exactly-once Delivery dan Idempotent Consumer

Dalam sistem terdistribusi, pengiriman pesan yang benar-benar *exactly-once* sangat sulit dicapai karena ketidakpastian jaringan dan kegagalan parsial (Coulouris et al., 2011). Oleh karena itu, banyak sistem memilih semantik *at-least-once delivery*, di mana pesan dijamin sampai tetapi dapat diterima lebih dari satu kali.

Konsekuensi dari pendekatan ini adalah kemungkinan terjadinya duplikasi pesan. Untuk mengatasi hal tersebut, diperlukan *idempotent consumer*. Idempotency berarti bahwa pemrosesan pesan yang sama lebih dari satu kali tidak mengubah hasil akhir sistem.

Pada rancangan aggregator, idempotency diterapkan dengan mencatat identitas unik event pada database persisten. Jika event yang sama diterima kembali, sistem mengenalinya sebagai duplikat dan mengabaikan pemrosesan ulang. Dengan cara ini, sistem memperoleh efek exactly-once secara logis di tingkat aplikasi, meskipun jaringan hanya menjamin at-least-once.

---

### T4 (Bab 4): Skema Penamaan Topic dan Event_ID untuk Deduplication

Skema penamaan yang konsisten dan unik merupakan aspek penting dalam sistem terdistribusi, khususnya untuk keperluan routing dan deduplikasi (Coulouris et al., 2011). Event_ID harus bersifat unik secara global dan tahan terhadap tabrakan (*collision-resistant*).

Pada sistem ini, setiap event memiliki kombinasi `topic` dan `event_id` sebagai identitas unik. Pendekatan ini memungkinkan deduplikasi dilakukan secara efisien menggunakan constraint unik pada database. Dengan tidak mengandalkan penomoran terpusat, sistem menghindari bottleneck dan single point of failure.

Topic digunakan sebagai mekanisme pengelompokan logis event, sementara event_id berfungsi sebagai identitas absolut event. Kombinasi keduanya memastikan bahwa deduplikasi dapat dilakukan secara akurat meskipun event berasal dari sumber yang berbeda.

---

### T5 (Bab 5): Ordering Praktis dan Dampaknya

Pengurutan event dalam sistem terdistribusi tidak dapat sepenuhnya bergantung pada waktu fisik karena tidak adanya global clock (Coulouris et al., 2011). Perbedaan waktu antar node dapat menyebabkan event yang terjadi lebih akhir terlihat lebih awal.

Pendekatan praktis yang digunakan adalah kombinasi timestamp untuk konteks bisnis dan mekanisme urutan lokal. Sistem ini tidak menjamin total ordering, tetapi menjamin konsistensi hasil akhir melalui deduplikasi dan idempotency.

Dampaknya, sistem harus mampu menangani event yang datang tidak berurutan. Dalam rancangan aggregator, event yang datang terlambat tetap dapat diproses tanpa merusak konsistensi data agregat.

---

### T6 (Bab 6): Failure Modes dan Strategi Mitigasi

Sistem terdistribusi harus mengasumsikan berbagai jenis kegagalan, seperti crash failure dan message loss (Coulouris et al., 2011). Dalam sistem ini, kegagalan aggregator atau database merupakan skenario yang diperhitungkan.

Mitigasi dilakukan melalui retry otomatis, penyimpanan deduplikasi secara persisten, dan penggunaan Docker Compose untuk memudahkan restart layanan. Dengan pendekatan ini, sistem dapat pulih dari kegagalan tanpa kehilangan konsistensi data.

---

### T7 (Bab 7): Eventual Consistency pada Aggregator

Eventual consistency merupakan model konsistensi yang umum digunakan pada sistem terdistribusi berskala besar (Coulouris et al., 2011). Sistem tidak menjamin data langsung konsisten, tetapi menjamin bahwa data akan konsisten jika tidak ada update baru.

Pada sistem aggregator, konsistensi dicapai secara bertahap melalui pemrosesan event asinkron. Idempotency dan deduplikasi memastikan bahwa hasil akhir agregasi tetap benar meskipun terjadi retry atau keterlambatan.

---

### T8 (Bab 8): Desain Transaksi dan Pencegahan Lost Update

Desain transaksi pada sistem ini mengikuti prinsip ACID, khususnya atomicity dan consistency (Coulouris et al., 2011). Setiap pemrosesan event dilakukan dalam satu transaksi database.

Lost update dicegah dengan menghindari pola read-modify-write dan menggunakan operasi update atomik. Dengan demikian, meskipun beberapa worker berjalan paralel, nilai agregat tetap konsisten.

---

### T9 (Bab 9): Kontrol Konkurensi dan Idempotent Write Pattern

Kontrol konkurensi dilakukan dengan memanfaatkan constraint unik pada database sebagai mekanisme *optimistic concurrency control* (Coulouris et al., 2011). Jika dua worker mencoba memproses event yang sama, hanya satu yang berhasil melakukan insert.

Pendekatan ini menyederhanakan desain sistem dan menghindari kebutuhan distributed lock yang kompleks. Idempotent write pattern memastikan bahwa efek samping hanya terjadi sekali.

---

### T10 (Bab 10–13): Orkestrasi, Keamanan, Persistensi, dan Observabilitas

Docker Compose digunakan untuk orkestrasi layanan secara lokal. Jaringan internal Docker memastikan komunikasi antar layanan tetap terisolasi dari jaringan publik.

Persistensi data dijamin melalui Docker volume, sementara observabilitas disediakan melalui logging dan endpoint statistik. Pendekatan ini mendukung pengelolaan dan pemantauan sistem terdistribusi secara efektif.

---

## 6. Kesimpulan

Berdasarkan analisis teori dan implementasi, sistem telah memenuhi prinsip-prinsip utama sistem terdistribusi dengan penekanan pada transaksi dan kontrol konkurensi sebagaimana dibahas pada Bab 8 dan 9 buku Coulouris.

---

## 7. Daftar Pustaka

*(APA 7th Edition)*

Coulouris, G., Dollimore, J., Kindberg, T., & Blair, G. (2012).
*Distributed systems: Concepts and design* (5th ed.). Addison-Wesley.

Tanenbaum, A. S., & van Steen, M. (2023).
*Distributed systems* (4th ed.). Maarten van Steen.


LINK YOUTUBE : https://youtu.be/vRf9g8Yhdj8