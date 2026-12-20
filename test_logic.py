# test_logic.py
# Pengujian sederhana untuk aturan game. Jalankan: python test_logic.py

from game_logic import state_awal, jalankan_aksi, Bidak, State
from config import PUTIH, HITAM
from ai import aksi_terbaik


def papan(*bidak, giliran=PUTIH):
    return State(list(bidak), giliran)


def test_tidak_boleh_keluar_sendiri():
    s = state_awal()
    ok, *_ = jalankan_aksi(s, "P1", "D")
    assert not ok


def test_dorong_sampai_gugur():
    s = papan(Bidak("P1", PUTIH, 1, 0, 0), Bidak("H1", HITAM, 0, 0, 3))   # H1 menghadap kiri
    ok, n, ket, kej = jalankan_aksi(s, "P1", "U")
    assert ok and kej == "gugur" and n.pemenang == PUTIH


def test_dorong_harus_ke_arah_perisai():
    s = papan(Bidak("P1", PUTIH, 1, 0, 1), Bidak("H1", HITAM, 0, 0, 1))
    ok, *_ = jalankan_aksi(s, "P1", "U")
    assert not ok


def test_tabrakan_perisai():
    s = papan(Bidak("P1", PUTIH, 1, 0, 0), Bidak("H1", HITAM, 0, 0, 2))   # saling berhadapan
    ok, *_ = jalankan_aksi(s, "P1", "U")
    assert not ok


def test_giliran_pindah_setelah_3_aksi():
    s = state_awal()
    for a in ("rotL", "rotR", "rotL"):
        ok, s, *_ = jalankan_aksi(s, "P1", a)
    assert s.giliran_siapa == HITAM and s.sisa_aksi == 3 and s.giliran_ke == 2


def test_ai_ambil_kesempatan_menggugurkan():
    s = papan(Bidak("H1", HITAM, 1, 0, 0), Bidak("P1", PUTIH, 0, 0, 1),
              Bidak("P2", PUTIH, 3, 3, 0), giliran=HITAM)
    langkah, _ = aksi_terbaik(s, 3)
    assert langkah[4] == "gugur"


if __name__ == "__main__":
    for nama, f in list(globals().items()):
        if nama.startswith("test_"):
            f()
            print("OK  ", nama)
    print("Semua tes lulus.")
