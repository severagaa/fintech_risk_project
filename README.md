# Portfolio Project: IndoCepat PayLater - Credit Scoring & Risk Analytics

Proyek ini adalah simulasi studi kasus nyata sebagai **Risk Data Analyst** di industri Finansial Teknologi (Fintech P2P Lending / PayLater) di Indonesia. Fokus utama proyek ini adalah menganalisis data portofolio kredit historis, mengidentifikasi faktor utama penyebab gagal bayar, mengembangkan model penilaian kredit (*Credit Scorecard*), serta menyimulasikan kebijakan pengetatan kredit (*underwriting*) untuk menurunkan rasio Non-Performing Loan (NPL) sesuai regulasi OJK.

---

## 📌 1. Ringkasan Eksekutif (Executive Summary)
Peningkatan rasio NPL (TWP90) yang menyentuh **13.96%** pada portofolio pinjaman IndoCepat PayLater menimbulkan risiko pembekuan izin operasional dari OJK. Sebagai langkah strategis, dilakukan pemodelan *credit scoring* kuantitatif berbasis poin dari data historis nasabah.

Berdasarkan analisis statistik, ditemukan bahwa faktor keuangan nasabah berupa rasio utang bulanan (*Debt-to-Income*) dan status multi-pinjaman (*multi-platform borrowing*) adalah pemicu utama kegagalan pembayaran. Dengan menaikkan *cut-off score* penyetujuan kredit ke angka **650**, perusahaan dapat menurunkan NPL secara masif dengan tetap menyetujui **38.4%** aplikasi berkualitas terbaik.

---

## 📁 2. Struktur Proyek
```text
fintech_risk_project/
│
├── data/
│   ├── loan_portfolio_data.csv        # Data aplikasi pinjaman historis
│   └── scorecard_results.csv          # Hasil kalkulasi credit score nasabah
│
├── scripts/
│   ├── generate_risk_data.py          # Skrip pembuat data kredit sintetis
│   └── analyze_risk.py                # Skrip scorecard modeling & cutoff simulation
│
├── visualizations/
│   ├── npl_by_age_income.png          # Analisis NPL berdasarkan pendapatan & DTI
│   ├── credit_score_distribution.png  # Kurva distribusi skor nasabah Paid vs Default
│   ├── risk_feature_correlation.png   # Matriks korelasi faktor risiko keuangan
│   ├── approval_vs_npl_tradeoff.png   # Grafik trade-off penentuan batas skor kredit
│   └── portfolio_banner.png           # Cover visual portofolio proyek
│
└── README.md                          # Dokumentasi ini
```

---

## 📈 3. Visualisasi Hasil & Analisis Grafik

### A. Analisis NPL Berdasarkan Kategori Finansial
Grafik bar ini menyajikan tingkat NPL (%) nasabah berdasarkan tingkat pendapatan dan rasio debt-to-income (DTI).

* **Analisis**:
  * **Pendapatan**: Nasabah dengan pendapatan UMR (< Rp 5 Juta) memiliki NPL sangat tinggi mencapai **~18%**, jauh di atas batas aman OJK (garis merah putus-putus). Sebaliknya, nasabah berpendapatan > Rp 10 Juta memiliki NPL rendah di kisaran **~4%**.
  * **Rasio DTI**: Nasabah yang mengalokasikan > 40% pendapatannya untuk membayar utang memiliki tingkat default ekstrem sebesar **~30%**. Hal ini menunjukkan tingkat *over-leverage* yang parah pada portofolio nasabah saat ini.

---

### B. Distribusi Skor Kredit (Paid vs Default)
Kurva di bawah memetakan seberapa baik scorecard yang dibangun membedakan nasabah yang disiplin bayar (biru) vs macet (merah).

* **Analisis**:
  * Terjadi pemisahan yang jelas antara kedua kurva. Nasabah yang gagal bayar (*Default*) terpusat pada skor rendah (puncak di ~566), sedangkan nasabah yang bayar tepat waktu (*Paid*) bergeser ke kanan (puncak di ~623).
  * Garis hitam vertikal menunjukkan batas rekomendasi *cut-off* di angka **550** (skor minimal penyetujuan). Nasabah di sebelah kiri garis ini memiliki probabilitas gagal bayar yang sangat tinggi.

---

### C. Matriks Korelasi Risiko Finansial
Heatmap ini menunjukkan arah dan kekuatan korelasi antara parameter keuangan nasabah dan status gagal bayar (`IsDefault`).

* **Analisis**:
  * Korelasi terkuat terhadap kegagalan bayar (`IsDefault`) ditunjukkan oleh `DTI_Ratio` (+0.18) dan `OtherActiveLoans` (+0.14), membuktikan nasabah yang sudah banyak berutang di tempat lain sangat rentan default.
  * `CreditScore` memiliki korelasi negatif yang kuat (-0.25) terhadap `IsDefault`, membuktikan bahwa semakin tinggi skor kredit yang didapatkan nasabah dari scorecard kita, semakin rendah peluang mereka untuk gagal bayar.

---

### D. Simulasi Trade-off Penentuan Cut-off Score
Grafik dual-axis ini menggambarkan konsekuensi penentuan batas minimal skor kredit (*Cut-off*) terhadap tingkat penerimaan aplikasi (*Approval Rate*) dan persentase NPL portofolio baru.

* **Analisis**:
  * **Kondisi Awal**: Tanpa pengetatan filter, NPL berada di **13.96%** (sangat berisiko).
  * **Skenario Optimal 1 (Cut-off 650)**: Jika minimal skor disetujui adalah 650, tingkat persetujuan (*Approval*) menjadi **38.4%** dan NPL turun tajam ke **5.41%** (hampir memenuhi batas OJK).
  * **Skenario Regulasi OJK (Cut-off 675)**: Menaikkan cut-off ke 675 menyetujui **24.9%** nasabah terbaik dan menekan NPL ke angka **4.49%** (berada di zona aman OJK < 5%).

---

## 📝 4. Rekomendasi Mitigasi Risiko & Kebijakan Underwriting
Berdasarkan hasil simulasi risiko, berikut adalah rekomendasi kebijakan underwriting yang harus segera diimplementasikan oleh tim Risk Management:

1. **Implementasi Sistem Auto-Reject**: Integrasikan nilai *credit scorecard* ke dalam *underwriting engine* secara real-time. Terapkan aturan penolakan otomatis (*auto-reject*) bagi setiap pelamar dengan **Credit Score < 650**.
2. **Pemberlakuan Hard-Limit pada DTI & Multi-Lending**: 
   * Tolak langsung nasabah yang memiliki rasio DTI > 40% saat pengajuan.
   * Hubungkan sistem dengan Pusdafil (Pusat Data Fintech Lending) OJK atau SLIK OJK. Nasabah yang terdeteksi memiliki **>= 3 pinjaman aktif** di platform lain harus ditolak secara otomatis untuk mencegah perilaku *gali lubang tutup lubang*.
3. **Penyesuaian Limit Kredit (Credit Limit Rightsizing)**: Untuk nasabah dengan skor sedang (antara 550 - 650) yang lolos peninjauan manual, berikan limit kredit awal yang sangat rendah (misalnya maksimal Rp 1.000.000) dan pantau performa pembayarannya selama 3 bulan pertama.
4. **Fokus Pemasaran pada Karyawan Tetap**: Alihkan alokasi anggaran pemasaran untuk menargetkan segmen berisiko rendah, yaitu pekerja kantoran dengan status *Full-time* dan usia di atas 25 tahun, guna menyeimbangkan portofolio yang saat ini didominasi oleh segmen UMR berisiko tinggi.
