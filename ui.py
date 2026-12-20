# ui.py
# Semua tampilan Pygame: layar menu, papan, panel aksi, log, dan layar akhir.

import os
import threading
import pygame

import config as K
from config import PUTIH, HITAM, UKURAN
from game_logic import state_awal, jalankan_aksi, aksi_legal, lewati_giliran
from ai import aksi_terbaik


class Tombol:
    """Tombol sederhana: kotak bertulisan yang bisa diklik."""
    def __init__(self, rect, teks, kode):
        self.rect = pygame.Rect(rect)
        self.teks = teks
        self.kode = kode
        self.aktif = True
        self.dipilih = False

    def gambar(self, layar, font):
        hover = self.rect.collidepoint(pygame.mouse.get_pos()) and self.aktif
        warna = K.WARNA_TOMBOL_HOVER if hover else K.WARNA_TOMBOL
        if self.dipilih:
            warna = K.WARNA_GELAP
        pygame.draw.rect(layar, warna, self.rect, border_radius=8)
        if self.dipilih:
            pygame.draw.rect(layar, K.WARNA_PILIH, self.rect, 2, border_radius=8)
        warna_teks = K.WARNA_TEKS if self.aktif else (125, 105, 85)
        t = font.render(self.teks, True, warna_teks)
        layar.blit(t, t.get_rect(center=self.rect.center))

    def diklik(self, pos):
        return self.aktif and self.rect.collidepoint(pos)


class Aplikasi:
    """Kelas utama aplikasi. Menyimpan state permainan dan
    berpindah antara layar 'menu' dan layar 'main'."""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Tumbang: Push or Fall - Kelompok 3 KKA D")
        self.layar = pygame.display.set_mode((K.LEBAR_LAYAR, K.TINGGI_LAYAR))
        self.jam = pygame.time.Clock()
        self.font_judul = pygame.font.SysFont("georgia,timesnewroman,serif", 54, bold=True)
        self.font_besar = pygame.font.SysFont("georgia,timesnewroman,serif", 24, bold=True)
        self.font = pygame.font.SysFont("segoeui,arial,dejavusans", 17)
        self.font_kecil = pygame.font.SysFont("segoeui,arial,dejavusans", 14)
        self._muat_aset()

        self.layar_aktif = "menu"
        self.mode = "ai"            # "ai" atau "pvp"
        self.level = "Sedang"
        self.sisi_manusia = PUTIH   # warna yang dimainkan manusia saat lawan AI
        self.state = None
        self.dipilih = None         # id bidak yang sedang dipilih
        self.log = []
        self.pesan = ""
        self.ai_berpikir = False
        self.hasil_ai = None
        self.info_ai = ""
        self.sesi = 0               # nomor permainan, agar hasil AI dari permainan lama diabaikan
        self._buat_tombol()

    # ------------------------------------------------------------------ aset
    def _muat_aset(self):
        """Memuat gambar kesatria dan efek suara dari folder assets."""
        ukuran = int(K.UKURAN_KOTAK * 0.82)
        self.img = {}
        for sisi, nama in ((PUTIH, "kesatria_putih.png"), (HITAM, "kesatria_hitam.png")):
            img = pygame.image.load(os.path.join(K.FOLDER_GAMBAR, nama)).convert_alpha()
            self.img[sisi] = pygame.transform.smoothscale(img, (ukuran, ukuran))
        self.suara = {}
        try:
            pygame.mixer.init()
            for nama in ("gerak", "putar", "dorong", "gugur", "menang", "salah"):
                self.suara[nama] = pygame.mixer.Sound(os.path.join(K.FOLDER_SUARA, nama + ".wav"))
        except pygame.error:
            self.suara = {}         # tanpa perangkat audio, game tetap jalan

    def bunyi(self, nama):
        if nama in self.suara:
            self.suara[nama].play()

    # ---------------------------------------------------------------- tombol
    def _buat_tombol(self):
        cx = K.LEBAR_LAYAR // 2
        self.tombol_menu = [
            Tombol((cx - 230, 285, 220, 46), "Lawan AI", "ai"),
            Tombol((cx + 10, 285, 220, 46), "2 Pemain", "pvp"),
            Tombol((cx - 230, 365, 220, 44), "Putih (jalan duluan)", PUTIH),
            Tombol((cx + 10, 365, 220, 44), "Hitam", HITAM),
            Tombol((cx - 230, 445, 140, 44), "Mudah", "Mudah"),
            Tombol((cx - 70, 445, 140, 44), "Sedang", "Sedang"),
            Tombol((cx + 90, 445, 140, 44), "Sulit", "Sulit"),
            Tombol((cx - 110, 515, 220, 50), "MULAI", "mulai"),
        ]
        x0, y0 = 600, 250
        label = [("rotL", "Putar kiri (Q)"), ("U", "Atas (W)"), ("rotR", "Putar kanan (E)"),
                 ("L", "Kiri (A)"), ("D", "Bawah (S)"), ("R", "Kanan (D)")]
        self.tombol_aksi = []
        for i, (kode, teks) in enumerate(label):
            self.tombol_aksi.append(Tombol((x0 + (i % 3) * 120, y0 + (i // 3) * 50, 112, 42), teks, kode))
        self.tombol_menu_kembali = Tombol((600, 585, 170, 38), "Kembali ke menu", "menu")
        self.tombol_ulang = Tombol((780, 585, 170, 38), "Main lagi", "ulang")

    # ---------------------------------------------------------- alur permainan
    def mulai_permainan(self):
        self.state = state_awal()
        self.dipilih = None
        self.log = ["Permainan dimulai. Putih jalan duluan."]
        self.pesan = ""
        self.info_ai = ""
        self.ai_berpikir = False
        self.hasil_ai = None
        self.sesi += 1
        self.layar_aktif = "main"

    def sisi_ai(self):
        return HITAM if self.sisi_manusia == PUTIH else PUTIH

    def papan_dibalik(self):
        """Kalau manusia main Hitam melawan AI, papan diputar 180 derajat
        (bukan dicerminkan) supaya kesatria pemain tetap di bawah layar."""
        return self.mode == "ai" and self.sisi_manusia == HITAM

    def ke_layar(self, r, c):
        """Mengubah koordinat papan menjadi posisi di layar (dan sebaliknya, karena simetris)."""
        if self.papan_dibalik():
            return UKURAN - 1 - r, UKURAN - 1 - c
        return r, c

    def giliran_ai(self):
        return self.mode == "ai" and self.state.giliran_siapa == self.sisi_ai() and not self.state.pemenang

    def lakukan_aksi(self, aksi):
        """Dipanggil saat pemain menekan tombol aksi atau keyboard.
        Aksi dikirim ke game_logic; kalau tidak sah, pesan alasannya ditampilkan."""
        if self.dipilih is None or self.ai_berpikir or self.state.pemenang or self.giliran_ai():
            return
        if self.papan_dibalik():
            # tombol dan W/A/S/D mengikuti arah layar; karena papan diputar 180 derajat,
            # arahnya dibalik ke arah papan. Putar kiri/kanan tidak berubah (rotasi, bukan cermin).
            aksi = {"U": "D", "D": "U", "L": "R", "R": "L"}.get(aksi, aksi)
        ok, baru, ket, kejadian = jalankan_aksi(self.state, self.dipilih, aksi)
        if not ok:
            self.pesan = ket
            self.bunyi("salah")
            return
        self._terapkan(baru, ket, kejadian, self.state.giliran_siapa)

    def _terapkan(self, baru, ket, kejadian, sisi):
        """Mengganti state lama dengan state baru, menulis log, dan memutar suara."""
        nama = "Putih" if sisi == PUTIH else "Hitam"
        if self.papan_dibalik():
            # papan diputar 180 derajat, jadi nama arah di riwayat ikut dibalik agar sesuai layar
            tukar = {"atas": "bawah", "bawah": "atas", "kiri": "kanan", "kanan": "kiri"}
            ket = " ".join(tukar.get(kata, kata) for kata in ket.split(" "))
        self.log.insert(0, f"{nama}: {ket}")
        self.pesan = ""
        self.bunyi(kejadian)
        self.state = baru
        if not any(b.id == self.dipilih for b in baru.bidak) or baru.giliran_siapa != sisi:
            self.dipilih = None
        if baru.pemenang:
            self.bunyi("menang")
            hasil = "Seri!" if baru.pemenang == "seri" else f"{baru.pemenang.capitalize()} menang!"
            self.log.insert(0, f"=== {hasil} ===")
        elif not aksi_legal(baru):
            self.log.insert(0, "Tidak ada aksi sah, giliran dilewati.")
            self.state = lewati_giliran(baru)

    def jalankan_ai(self):
        """AI dijalankan di thread terpisah supaya jendela tidak macet saat AI berpikir."""
        self.ai_berpikir = True
        state, dalam, sesi = self.state, K.LEVEL_AI[self.level], self.sesi

        def kerja():
            hasil = aksi_terbaik(state, dalam)
            if sesi == self.sesi:
                self.hasil_ai = hasil
        threading.Thread(target=kerja, daemon=True).start()

    def cek_hasil_ai(self):
        if self.hasil_ai is None:
            return
        langkah, stat = self.hasil_ai
        self.hasil_ai = None
        self.ai_berpikir = False
        self.info_ai = f"AI: {stat.node} node dicek, {stat.pangkas} cabang dipangkas"
        if langkah is None:
            self.state = lewati_giliran(self.state)
            return
        _, _, baru, ket, kejadian = langkah
        self._terapkan(baru, ket + "  (AI)", kejadian, self.sisi_ai())

    # ------------------------------------------------------------------ input
    def kotak_dari_mouse(self, pos):
        x, y = pos[0] - K.POS_PAPAN[0], pos[1] - K.POS_PAPAN[1]
        if 0 <= x < UKURAN * K.UKURAN_KOTAK and 0 <= y < UKURAN * K.UKURAN_KOTAK:
            return self.ke_layar(y // K.UKURAN_KOTAK, x // K.UKURAN_KOTAK)
        return None

    def proses_event(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if self.layar_aktif == "menu":
                for t in self.tombol_menu:
                    if t.diklik(e.pos):
                        if t.kode in ("ai", "pvp"):
                            self.mode = t.kode
                        elif t.kode in K.LEVEL_AI:
                            self.level = t.kode
                        elif t.kode in (PUTIH, HITAM):
                            self.sisi_manusia = t.kode
                        else:
                            self.mulai_permainan()
                return
            if self.tombol_menu_kembali.diklik(e.pos):
                self.layar_aktif = "menu"
                return
            if self.tombol_ulang.diklik(e.pos):
                self.mulai_permainan()
                return
            for t in self.tombol_aksi:
                if t.diklik(e.pos):
                    self.lakukan_aksi(t.kode)
                    return
            kotak = self.kotak_dari_mouse(e.pos)
            if kotak and not self.giliran_ai():
                b = self.state.bidak_di(*kotak)
                if b and b.sisi == self.state.giliran_siapa:
                    self.dipilih = b.id
                    self.pesan = ""
        elif e.type == pygame.KEYDOWN and self.layar_aktif == "main":
            peta = {pygame.K_w: "U", pygame.K_s: "D", pygame.K_a: "L", pygame.K_d: "R",
                    pygame.K_q: "rotL", pygame.K_e: "rotR"}
            if e.key in peta:
                self.lakukan_aksi(peta[e.key])

    # ---------------------------------------------------------------- gambar
    def gambar_menu(self):
        L = self.layar
        L.fill(K.WARNA_BG)
        cx = K.LEBAR_LAYAR // 2
        t = self.font_judul.render("TUMBANG", True, K.WARNA_TEKS)
        L.blit(t, t.get_rect(center=(cx, 120)))
        t = self.font_besar.render("Push or Fall", True, K.WARNA_PILIH)
        L.blit(t, t.get_rect(center=(cx, 175)))
        t = self.font_kecil.render("Kelompok 3 - Kecerdasan Komputasional dan Aplikasi (D)", True, K.WARNA_REDUP)
        L.blit(t, t.get_rect(center=(cx, 210)))
        L.blit(self.img[PUTIH], (cx - 330, 110))
        L.blit(pygame.transform.rotate(self.img[HITAM], 180), (cx + 230, 110))
        for judul, y in (("Mode permainan", 268), ("Main sebagai", 348), ("Tingkat kesulitan AI", 428)):
            t = self.font.render(judul, True, K.WARNA_REDUP)
            L.blit(t, t.get_rect(center=(cx, y)))
        for tb in self.tombol_menu:
            tb.dipilih = tb.kode in (self.mode, self.level, self.sisi_manusia)
            tb.aktif = not ((tb.kode in K.LEVEL_AI or tb.kode in (PUTIH, HITAM)) and self.mode == "pvp")
            tb.gambar(L, self.font)
        t = self.font_kecil.render("Kendali: klik kesatria, lalu W/A/S/D untuk gerak dan Q/E untuk putar.",
                                   True, K.WARNA_REDUP)
        L.blit(t, t.get_rect(center=(cx, 598)))

    def gambar_papan(self):
        L, s = self.layar, self.state
        x0, y0, k = K.POS_PAPAN[0], K.POS_PAPAN[1], K.UKURAN_KOTAK
        bingkai = pygame.Rect(x0 - 14, y0 - 14, UKURAN * k + 28, UKURAN * k + 28)
        pygame.draw.rect(L, K.WARNA_BINGKAI, bingkai, border_radius=10)
        for r in range(UKURAN):
            for c in range(UKURAN):
                warna = K.WARNA_GELAP if (r + c) % 2 else K.WARNA_TERANG
                pygame.draw.rect(L, warna, (x0 + c * k, y0 + r * k, k, k))
        for b in s.bidak:
            arah_layar = (b.arah + 2) % 4 if self.papan_dibalik() else b.arah
            img = pygame.transform.rotate(self.img[b.sisi], -90 * arah_layar)
            r, c = self.ke_layar(b.r, b.c)
            pusat = (x0 + c * k + k // 2, y0 + r * k + k // 2)
            if b.id == self.dipilih:
                pygame.draw.circle(L, K.WARNA_PILIH, pusat, int(k * 0.45), 5)
            L.blit(img, img.get_rect(center=pusat))
            lbl = self.font_kecil.render(b.id, True, (60, 40, 20))
            L.blit(lbl, (x0 + c * k + 4, y0 + r * k + 2))

    def gambar_panel(self):
        L, s = self.layar, self.state
        pygame.draw.rect(L, K.WARNA_PANEL, (585, 20, 375, 610), border_radius=12)
        if s.pemenang:
            teks = "SERI!" if s.pemenang == "seri" else f"{s.pemenang.upper()} MENANG!"
            warna = K.WARNA_PILIH
        else:
            nama = "Putih" if s.giliran_siapa == PUTIH else "Hitam"
            teks = f"Giliran {s.giliran_ke}/{K.MAKS_GILIRAN}: {nama}"
            warna = K.WARNA_TEKS
        L.blit(self.font_besar.render(teks, True, warna), (600, 35))
        if self.ai_berpikir:
            L.blit(self.font.render("AI sedang berpikir...", True, K.WARNA_PILIH), (600, 72))
        # titik jatah aksi
        L.blit(self.font.render("Sisa aksi:", True, K.WARNA_REDUP), (600, 100))
        for i in range(K.AKSI_PER_GILIRAN):
            on = i < s.sisa_aksi and not s.pemenang
            pygame.draw.circle(L, K.WARNA_PILIH if on else K.WARNA_GARIS, (700 + i * 26, 112), 9)
        L.blit(self.font.render(f"Putih: {s.jumlah(PUTIH)}    Hitam: {s.jumlah(HITAM)}", True, K.WARNA_TEKS),
               (600, 135))
        mode = f"Lawan AI ({self.level}), kamu {self.sisi_manusia.capitalize()}" if self.mode == "ai" else "2 Pemain"
        L.blit(self.font_kecil.render("Mode: " + mode, True, K.WARNA_REDUP), (600, 165))
        petunjuk = "Pilih kesatriamu dulu (klik di papan)." if self.dipilih is None else f"Terpilih: {self.dipilih}"
        L.blit(self.font_kecil.render(petunjuk, True, K.WARNA_REDUP), (600, 190))
        if self.pesan:
            pygame.draw.rect(L, (58, 47, 18), (598, 212, 350, 30), border_radius=6)
            L.blit(self.font_kecil.render(self.pesan[:52], True, K.WARNA_PERINGATAN), (606, 218))
        bisa = self.dipilih is not None and not self.ai_berpikir and not s.pemenang and not self.giliran_ai()
        for t in self.tombol_aksi:
            t.aktif = bisa
            t.gambar(L, self.font_kecil)
        # log
        pygame.draw.rect(L, (30, 23, 18), (598, 355, 350, 220), border_radius=8)
        L.blit(self.font_kecil.render("Riwayat aksi", True, K.WARNA_TEKS), (606, 360))
        for i, baris in enumerate(self.log[:10]):
            L.blit(self.font_kecil.render(baris[:50], True, K.WARNA_REDUP), (606, 382 + i * 19))
        if self.info_ai:
            L.blit(self.font_kecil.render(self.info_ai, True, K.WARNA_REDUP), (40, 608))
        self.tombol_menu_kembali.gambar(L, self.font_kecil)
        self.tombol_ulang.gambar(L, self.font_kecil)

    def gambar_layar_akhir(self):
        """Lapisan gelap di atas papan saat permainan selesai."""
        s = self.state
        lapisan = pygame.Surface((UKURAN * K.UKURAN_KOTAK, 120), pygame.SRCALPHA)
        lapisan.fill((0, 0, 0, 190))
        y = K.POS_PAPAN[1] + UKURAN * K.UKURAN_KOTAK // 2 - 60
        self.layar.blit(lapisan, (K.POS_PAPAN[0], y))
        teks = "SERI!" if s.pemenang == "seri" else f"{s.pemenang.upper()} MENANG!"
        t = self.font_judul.render(teks, True, K.WARNA_PILIH)
        cx = K.POS_PAPAN[0] + UKURAN * K.UKURAN_KOTAK // 2
        self.layar.blit(t, t.get_rect(center=(cx, y + 45)))
        sub = f"Sisa bidak  Putih {s.jumlah(PUTIH)} : {s.jumlah(HITAM)} Hitam"
        t = self.font.render(sub, True, K.WARNA_TEKS)
        self.layar.blit(t, t.get_rect(center=(cx, y + 95)))

    def gambar(self):
        if self.layar_aktif == "menu":
            self.gambar_menu()
        else:
            self.layar.fill(K.WARNA_BG)
            judul = self.font_besar.render("Tumbang: Push or Fall", True, K.WARNA_TEKS)
            self.layar.blit(judul, (40, 12))
            self.gambar_papan()
            self.gambar_panel()
            if self.state.pemenang:
                self.gambar_layar_akhir()
        pygame.display.flip()

    # ------------------------------------------------------------- loop utama
    def jalankan(self):
        """Game loop: baca input -> perbarui state (termasuk giliran AI) -> gambar ulang."""
        while True:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    return
                self.proses_event(e)
            if self.layar_aktif == "main":
                self.cek_hasil_ai()
                if self.giliran_ai() and not self.ai_berpikir:
                    self.jalankan_ai()
            self.gambar()
            self.jam.tick(K.FPS)
