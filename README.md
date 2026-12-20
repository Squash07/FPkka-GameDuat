TUMBANG: PUSH OR FALL
Final Project KKA D - Kelompok 3

Anggota:
- Shine Lee Romenzio Tarigan      5025251058
- Nicholaus Ardian Nugraha        5025251147
- Garda Putra Brahmantya          5025251133
- Fawwas Razzan Sulfi Andreyawan  5025251202
- Fayyadh Ahmad Zuhri             5025251225

Cara menjalankan
1. Install Python 3.10 atau lebih baru.
2. pip install -r requirements.txt
3. python main.py
   (tes aturan game: python test_logic.py)

Aturan
- Arena 4x4. Tiap pemain punya 4 kesatria. Perisai (depan) menghadap lawan.
- Satu giliran = tepat 3 aksi, boleh dibagi ke kesatria mana saja.
- Aksi: gerak 1 kotak (atas/bawah/kiri/kanan) atau putar 90 derajat.
- Kalau kotak tujuan berisi kesatria, gerak berubah jadi DORONG.
  Dorong hanya bisa ke arah perisai. Seluruh barisan ikut terdorong 1 kotak,
  kecuali ada kesatria di barisan itu yang menghadap balik (tabrakan perisai).
- Kesatria yang terdorong keluar arena gugur. Tidak boleh berjalan sendiri keluar arena.
- Menang kalau kesatria lawan habis. Setelah 30 giliran, sisa kesatria terbanyak menang.

Mode
- Lawan AI: pilih main sebagai Putih (jalan duluan) atau Hitam. Kalau main Hitam,
  papan diputar 180 derajat (bukan dicerminkan) supaya kesatriamu tetap di bawah layar.
  Tombol dan W/A/S/D tetap mengikuti arah layar.
- 2 Pemain: gantian di satu laptop.

Kendali
- Klik kesatria untuk memilih.
- W/A/S/D = gerak atas/kiri/bawah/kanan, Q/E = putar kiri/kanan (atau klik tombol di panel).

Struktur file
- main.py        titik masuk program
- config.py      konstanta aturan, warna, ukuran layar, lokasi aset
- game_logic.py  aturan game (state, aksi, dorong, gugur, pergantian giliran, pemenang)
- ai.py          AI lawan: Minimax + Alpha-Beta Pruning dan fungsi evaluasi
- ui.py          tampilan Pygame (menu, papan, panel aksi, riwayat, layar akhir)
- test_logic.py  pengujian aturan dan AI
- assets/images  gambar kesatria putih dan hitam
- assets/sounds  efek suara gerak, putar, dorong, gugur, menang, salah
