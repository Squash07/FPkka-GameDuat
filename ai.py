# ai.py
# Lawan komputer: Adversarial Search dengan Minimax + Alpha-Beta Pruning.
# Satu node di pohon pencarian = satu aksi (bukan satu giliran),
# karena tiap giliran berisi 3 aksi dan pemain yang jalan baru berganti setelah 3 aksi.

import math
import random
from config import UKURAN, DR, DC
from game_logic import aksi_legal, di_papan

MENANG = 10000


class StatistikAI:
    """Mencatat jumlah node yang dikunjungi dan yang dipangkas, untuk ditampilkan di UI."""
    def __init__(self):
        self.node = 0
        self.pangkas = 0


def evaluasi(s, aku):
    """Fungsi evaluasi (heuristik) untuk state yang bukan akhir permainan.
    Nilai positif = menguntungkan 'aku'. Komponennya:
      1. jumlah bidak (bobot terbesar, 100 per bidak)
      2. jarak bidak dari tepi papan (makin ke tengah makin aman)
      3. penalti kalau bidak berada di tepi
      4. penalti bahaya: ada musuh di belakang bidak yang menghadap ke arahnya
         dan bisa mendorongnya keluar papan pada aksi berikutnya."""
    if s.pemenang == aku:
        return MENANG
    if s.pemenang == "seri":
        return 0
    if s.pemenang:
        return -MENANG

    skor = 0
    for b in s.bidak:
        tanda = 1 if b.sisi == aku else -1
        nilai = 100
        jarak_tepi = min(b.r, b.c, UKURAN - 1 - b.r, UKURAN - 1 - b.c)
        nilai += jarak_tepi * 8
        di_tepi = (b.r in (0, UKURAN - 1)) + (b.c in (0, UKURAN - 1))
        nilai -= di_tepi * 4
        for d in range(4):
            # q = bidak di belakang b (searah d), yang bisa mendorong b ke arah d
            q = s.bidak_di(b.r - DR[d], b.c - DC[d])
            depan_kosong_keluar = not di_papan(b.r + DR[d], b.c + DC[d])
            if q and q.sisi != b.sisi and depan_kosong_keluar:
                saling_hadap = b.arah == (d + 2) % 4
                if q.arah == d and not saling_hadap:
                    nilai -= 25
        skor += tanda * nilai
    return skor


def alphabeta(s, kedalaman, alpha, beta, aku, stat):
    """Minimax dengan Alpha-Beta Pruning (rekursif).
    - Kalau yang jalan adalah 'aku' -> node MAX (cari nilai terbesar).
    - Kalau yang jalan lawan       -> node MIN (cari nilai terkecil).
    - Cabang dipangkas begitu alpha >= beta, karena cabang itu
      tidak mungkin dipilih oleh salah satu pemain."""
    stat.node += 1
    if kedalaman == 0 or s.pemenang:
        return evaluasi(s, aku)
    langkah = aksi_legal(s)
    if not langkah:
        return evaluasi(s, aku)
    # move ordering: aksi yang menggugurkan bidak dicoba lebih dulu
    # supaya pemangkasan terjadi lebih awal
    langkah.sort(key=lambda m: len(m[2].bidak))

    if s.giliran_siapa == aku:
        nilai = -math.inf
        for _, _, anak, _, _ in langkah:
            nilai = max(nilai, alphabeta(anak, kedalaman - 1, alpha, beta, aku, stat))
            alpha = max(alpha, nilai)
            if alpha >= beta:
                stat.pangkas += 1
                break
        return nilai
    else:
        nilai = math.inf
        for _, _, anak, _, _ in langkah:
            nilai = min(nilai, alphabeta(anak, kedalaman - 1, alpha, beta, aku, stat))
            beta = min(beta, nilai)
            if alpha >= beta:
                stat.pangkas += 1
                break
        return nilai


def aksi_terbaik(s, kedalaman):
    """Dipanggil dari UI setiap kali giliran AI.
    Mencoba semua aksi sah, menilai masing-masing dengan alphabeta(),
    lalu memilih yang nilainya paling tinggi.
    Ditambah angka acak kecil supaya AI tidak selalu memilih langkah yang sama
    kalau beberapa aksi nilainya seri."""
    aku = s.giliran_siapa
    stat = StatistikAI()
    terbaik, nilai_terbaik = None, -math.inf
    alpha = -math.inf
    langkah = aksi_legal(s)
    langkah.sort(key=lambda m: len(m[2].bidak))
    for m in langkah:
        nilai = alphabeta(m[2], kedalaman - 1, alpha, math.inf, aku, stat)
        nilai += random.random() * 0.5
        if nilai > nilai_terbaik:
            nilai_terbaik, terbaik = nilai, m
        alpha = max(alpha, nilai_terbaik - 0.5)
    return terbaik, stat
