# game_logic.py
# Aturan permainan Tumbang: Push or Fall.
# File ini tidak memakai pygame sama sekali, jadi bisa dipakai oleh AI dan bisa dites sendiri.

from dataclasses import dataclass, field
from config import (UKURAN, AKSI_PER_GILIRAN, MAKS_GILIRAN, PUTIH, HITAM,
                    DR, DC, NAMA_ARAH, GERAK, SEMUA_AKSI)


@dataclass
class Bidak:
    """Satu kesatria di papan.
    arah = arah perisai (depan): 0 atas, 1 kanan, 2 bawah, 3 kiri."""
    id: str
    sisi: str
    r: int
    c: int
    arah: int

    def salin(self):
        return Bidak(self.id, self.sisi, self.r, self.c, self.arah)


@dataclass
class State:
    """Keadaan permainan pada satu saat.
    sisa_aksi = berapa aksi lagi yang boleh dilakukan pemain di giliran ini."""
    bidak: list = field(default_factory=list)
    giliran_siapa: str = PUTIH
    sisa_aksi: int = AKSI_PER_GILIRAN
    giliran_ke: int = 1
    pemenang: str = None          # None, PUTIH, HITAM, atau "seri"

    def salin(self):
        return State([b.salin() for b in self.bidak], self.giliran_siapa,
                     self.sisa_aksi, self.giliran_ke, self.pemenang)

    def bidak_di(self, r, c):
        """Mengembalikan bidak di kotak (r, c), atau None kalau kosong."""
        for b in self.bidak:
            if b.r == r and b.c == c:
                return b
        return None

    def jumlah(self, sisi):
        return sum(1 for b in self.bidak if b.sisi == sisi)


def lawan(sisi):
    return HITAM if sisi == PUTIH else PUTIH


def di_papan(r, c):
    return 0 <= r < UKURAN and 0 <= c < UKURAN


def state_awal():
    """Posisi awal: 4 kesatria putih di baris bawah menghadap atas,
    4 kesatria hitam di baris atas menghadap bawah."""
    s = State()
    for i in range(UKURAN):
        s.bidak.append(Bidak(f"P{i+1}", PUTIH, UKURAN - 1, i, 0))
    for i in range(UKURAN):
        s.bidak.append(Bidak(f"H{i+1}", HITAM, 0, i, 2))
    return s


def jalankan_aksi(s, id_bidak, aksi):
    """Fungsi inti aturan game.
    Menerapkan satu aksi ke salinan state lalu mengembalikan
    (berhasil, state_baru, keterangan, jenis_kejadian).
    State asli tidak diubah, sehingga AI bisa mencoba banyak aksi dengan aman.

    Aksi yang ada:
      - rotL / rotR : putar 90 derajat ke kiri / kanan
      - U, D, L, R  : gerak 1 kotak (atas, bawah, kiri, kanan papan)
    Kalau kotak tujuan berisi bidak, gerak itu berubah jadi DORONG.
    Dorong hanya sah ke arah perisai, dan gagal kalau ada bidak di barisan
    yang menghadap balik (tabrakan perisai)."""
    if s.pemenang:
        return False, None, "Permainan sudah selesai.", None
    n = s.salin()
    p = next((b for b in n.bidak if b.id == id_bidak), None)
    if p is None or p.sisi != n.giliran_siapa:
        return False, None, "Bukan bidakmu.", None

    if aksi in ("rotL", "rotR"):
        # putar: tidak memindahkan bidak, hanya mengubah arah perisai
        p.arah = (p.arah + (1 if aksi == "rotR" else 3)) % 4
        ket, kejadian = f"{p.id} putar, sekarang menghadap {NAMA_ARAH[p.arah]}", "putar"
    else:
        d = GERAK[aksi]
        tr, tc = p.r + DR[d], p.c + DC[d]
        if not di_papan(tr, tc):
            return False, None, "Tidak boleh berjalan sendiri keluar arena.", None
        if n.bidak_di(tr, tc) is None:
            ket, kejadian = f"{p.id} gerak ke {NAMA_ARAH[d]}", "gerak"
        else:
            ok, ket, kejadian = _dorong(n, p, d)
            if not ok:
                return False, None, ket, None
        p.r, p.c = tr, tc

    _cek_pemenang(n)
    _kurangi_aksi(n)
    return True, n, ket, kejadian


def _dorong(n, p, d):
    """Mendorong seluruh barisan bidak di depan p satu kotak ke arah d.
    Bidak yang terdorong keluar papan gugur (dihapus dari state)."""
    if d != p.arah:
        return False, "Mendorong hanya bisa ke arah perisai. Putar kesatria dulu.", None
    # kumpulkan rantai bidak yang bersambung di depan
    rantai = []
    r, c = p.r + DR[d], p.c + DC[d]
    while di_papan(r, c) and n.bidak_di(r, c):
        rantai.append(n.bidak_di(r, c))
        r, c = r + DR[d], c + DC[d]
    # ada perisai yang menghadap balik -> tabrakan, dorongan ditahan
    if any(q.arah == (d + 2) % 4 for q in rantai):
        return False, "Ada kesatria di barisan itu yang menghadap balik, dorongan tertahan.", None
    gugur = []
    for q in reversed(rantai):          # geser dari yang paling depan
        q.r += DR[d]
        q.c += DC[d]
        if not di_papan(q.r, q.c):
            gugur.append(q)
    for q in gugur:
        n.bidak.remove(q)
    ket = f"{p.id} mendorong {', '.join(q.id for q in rantai)}"
    if gugur:
        ket += f" -> {', '.join(q.id for q in gugur)} GUGUR"
        return True, ket, "gugur"
    return True, ket, "dorong"


def _cek_pemenang(n):
    """Menang kalau bidak lawan habis."""
    ada_putih, ada_hitam = n.jumlah(PUTIH) > 0, n.jumlah(HITAM) > 0
    if not ada_putih and not ada_hitam:
        n.pemenang = "seri"
    elif not ada_putih:
        n.pemenang = HITAM
    elif not ada_hitam:
        n.pemenang = PUTIH


def _kurangi_aksi(n):
    """Mengurangi jatah aksi. Kalau habis, giliran pindah ke lawan.
    Setelah 30 giliran, pemenang ditentukan dari sisa bidak terbanyak."""
    n.sisa_aksi -= 1
    if n.sisa_aksi == 0 and not n.pemenang:
        n.giliran_siapa = lawan(n.giliran_siapa)
        n.sisa_aksi = AKSI_PER_GILIRAN
        n.giliran_ke += 1
        if n.giliran_ke > MAKS_GILIRAN:
            p, h = n.jumlah(PUTIH), n.jumlah(HITAM)
            n.pemenang = PUTIH if p > h else HITAM if h > p else "seri"


def aksi_legal(s):
    """Daftar semua aksi sah untuk pemain yang sedang jalan.
    Setiap item berisi (id_bidak, aksi, state_hasil, keterangan, kejadian).
    Dipakai AI untuk membangkitkan cabang pohon pencarian."""
    hasil = []
    if s.pemenang:
        return hasil
    for b in s.bidak:
        if b.sisi != s.giliran_siapa:
            continue
        for a in SEMUA_AKSI:
            ok, n, ket, kej = jalankan_aksi(s, b.id, a)
            if ok:
                hasil.append((b.id, a, n, ket, kej))
    return hasil


def lewati_giliran(s):
    """Dipakai kalau pemain tidak punya aksi sah sama sekali (sangat jarang)."""
    n = s.salin()
    n.giliran_siapa = lawan(n.giliran_siapa)
    n.sisa_aksi = AKSI_PER_GILIRAN
    n.giliran_ke += 1
    return n
