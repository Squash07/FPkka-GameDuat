# config.py
# Semua konstanta game dikumpulkan di sini supaya mudah diubah.

import os

# ---------------- aturan permainan ----------------
UKURAN = 4            # arena 4x4
AKSI_PER_GILIRAN = 3  # tiap giliran wajib tepat 3 aksi
MAKS_GILIRAN = 30     # 15 giliran per pemain

PUTIH = "putih"       # pemain manusia (jalan duluan)
HITAM = "hitam"       # pemain 2 / AI

# arah hadap: 0 = atas, 1 = kanan, 2 = bawah, 3 = kiri
DR = [-1, 0, 1, 0]
DC = [0, 1, 0, -1]
NAMA_ARAH = ["atas", "kanan", "bawah", "kiri"]

# kode aksi
GERAK = {"U": 0, "R": 1, "D": 2, "L": 3}   # aksi gerak -> arah papan
SEMUA_AKSI = ["U", "D", "L", "R", "rotL", "rotR"]

# kedalaman pencarian AI (dihitung per aksi, bukan per giliran)
LEVEL_AI = {"Mudah": 3, "Sedang": 5, "Sulit": 6}

# ---------------- tampilan ----------------
LEBAR_LAYAR = 980
TINGGI_LAYAR = 640
UKURAN_KOTAK = 130
POS_PAPAN = (40, 60)          # pojok kiri atas papan
FPS = 60

WARNA_BG = (26, 20, 16)
WARNA_PANEL = (42, 32, 25)
WARNA_GARIS = (74, 58, 44)
WARNA_TEKS = (243, 236, 224)
WARNA_REDUP = (191, 174, 151)
WARNA_TERANG = (236, 217, 180)
WARNA_GELAP = (165, 112, 63)
WARNA_BINGKAI = (91, 58, 31)
WARNA_PILIH = (233, 185, 73)
WARNA_TOMBOL = (74, 55, 38)
WARNA_TOMBOL_HOVER = (94, 70, 48)
WARNA_PERINGATAN = (255, 224, 138)

# ---------------- lokasi aset ----------------
FOLDER = os.path.dirname(os.path.abspath(__file__))
FOLDER_GAMBAR = os.path.join(FOLDER, "assets", "images")
FOLDER_SUARA = os.path.join(FOLDER, "assets", "sounds")
