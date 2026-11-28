import json
import os
FILE = "data_gotravel.json"
BIAYA_ADMIN = 5000
KURSI_PER_BARIS = 4
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"
data = {"akun": [], "rute": [], "pemesanan": []}

def input_teks(pesan):
    while True:
        isi = input(pesan).strip()
        if isi:
            return isi
        print("Input tidak boleh kosong.")

def input_angka(pesan, minimum=0, maksimum=None):
    while True:
        try:
            angka = int(input(pesan))
            if angka >= minimum and (maksimum is None or angka <= maksimum):
                return angka
            print("Angka di luar batas.")
        except ValueError:
            print("Masukkan angka yang benar.")

def simpan_data():
    with open(FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

def buat_kursi(jumlah):
    kursi = []
    nomor = 0
    while nomor < jumlah:
        baris = []
        for _ in range(KURSI_PER_BARIS):
            if nomor < jumlah:
                baris.append("O")
                nomor += 1
        kursi.append(baris)
    return kursi

def atur_ulang_kode_rute():
    """Membuat kode RT001, RT002, dan seterusnya sesuai urutan rute."""
    perubahan = {}
    for nomor, rute in enumerate(data["rute"], start=1):
        kode_lama = rute.get("kode")
        kode_baru = f"RT{nomor:03d}"
        if kode_lama:
            perubahan[kode_lama] = kode_baru
        rute["kode"] = kode_baru
    for pesanan in data["pemesanan"]:
        kode_lama = pesanan.get("kode_rute")
        if kode_lama in perubahan:
            pesanan["kode_rute"] = perubahan[kode_lama]
    for akun in data["akun"]:
        kode_lama = akun.get("kode_rute")
        if kode_lama in perubahan:
            akun["kode_rute"] = perubahan[kode_lama]

def buat_kode_pemesanan():
    nomor = 1
    kode_lama = {pesanan.get("kode") for pesanan in data["pemesanan"]}
    while f"GT{nomor:03d}" in kode_lama:
        nomor += 1
    return f"GT{nomor:03d}"

def baca_data():
    global data
    if os.path.exists(FILE):
        try:
            with open(FILE, "r", encoding="utf-8") as file:
                data = json.load(file)
        except (json.JSONDecodeError, OSError):
            print("Data tidak dapat dibaca. Program dihentikan.")
            raise SystemExit
    data.setdefault("akun", [])
    data.setdefault("rute", [])
    data.setdefault("pemesanan", [])
    if not data["rute"]:
        data["rute"] = [
            {"kode": "RT001", "asal": "Bojonegoro", "tujuan": "Surabaya",
             "tanggal": "2026-12-01", "waktu": "08:00", "harga": 100000,
             "kendaraan": "Elf/HiAce", "jumlah_kursi": 15,
             "kursi": buat_kursi(15), "status": "Belum Berangkat"},
            {"kode": "RT002", "asal": "Surabaya", "tujuan": "Malang",
             "tanggal": "2026-12-01", "waktu": "10:00", "harga": 75000,
             "kendaraan": "Elf/HiAce", "jumlah_kursi": 15,
             "kursi": buat_kursi(15), "status": "Belum Berangkat"}
        ]
    admin = next((a for a in data["akun"] if a.get("peran") == "admin"), None)
    if admin:
        admin.update({
            "nama": "Administrator",
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD
        })
    else:
        data["akun"].append({
            "nama": "Administrator", "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD, "peran": "admin"
        })
    # Melengkapi data rute lama dan menyesuaikan kapasitas kendaraan.
    for rute in data["rute"]:
        rute.setdefault("tanggal", "-")
        rute.setdefault("waktu", "-")
        rute.setdefault("status", "Belum Berangkat")

        kendaraan = rute.get("kendaraan", "Elf/HiAce")

        if kendaraan == "Mobil Travel":
            kapasitas = 6
        elif kendaraan == "Bus Kecil":
            kapasitas = 20
        else:
            kendaraan = "Elf/HiAce"
            kapasitas = 15

        rute["kendaraan"] = kendaraan
        rute["jumlah_kursi"] = kapasitas

        # Kursi dibuat ulang agar formatnya selalu berupa list.
        rute["kursi"] = buat_kursi(kapasitas)

        if rute.get("status") == "Sedang Berangkat":
            rute["status"] = "Sedang Perjalanan"

    for pesanan in data["pemesanan"]:
        for orang in pesanan.get("penumpang", []):
            orang.setdefault("status", "Aktif")


    for pesanan in data["pemesanan"]:
        if pesanan.get("status") == "Aktif":
            for rute in data["rute"]:
                if rute["kode"] == pesanan.get("kode_rute"):
                    for orang in pesanan.get("penumpang", []):
                        if orang.get("status", "Aktif") == "Aktif":
                            nomor = orang.get("kursi")
                            if isinstance(nomor, int):
                                if nomor >= 1 and nomor <= rute["jumlah_kursi"]:
                                    baris = (nomor - 1) // KURSI_PER_BARIS
                                    kolom = (nomor - 1) % KURSI_PER_BARIS
                                    rute["kursi"][baris][kolom] = "X"
    atur_ulang_kode_rute()
    simpan_data()

def cari_akun(username):
    for akun in data["akun"]:
        if akun["username"].lower() == username.lower():
            return akun
    return None

def buat_akun(peran):
    print("\n=== BUAT AKUN", peran.upper(), "===")
    kode_rute = None
    if peran == "sopir":
        rute_tersedia = []
        for rute in data["rute"]:
            sudah_ditugaskan = any(
                akun.get("peran") == "sopir" and akun.get("kode_rute") == rute["kode"]
                for akun in data["akun"]
            )
            if not sudah_ditugaskan:
                rute_tersedia.append(rute)
        if not rute_tersedia:
            print("Tidak ada rute yang tersedia untuk ditugaskan kepada sopir.")
            return
        print("\nPilih satu rute untuk sopir:")
        for rute in rute_tersedia:
            print(rute["kode"], "|", rute["asal"], "-", rute["tujuan"], "|", rute["tanggal"])
        while True:
            kode_rute = input_teks("Kode rute tugas sopir: ").upper()
            if any(rute["kode"] == kode_rute for rute in rute_tersedia):
                break
            print("Rute tidak tersedia atau sudah ditugaskan kepada sopir lain.")
    nama = input_teks("Nama: ")
    username = input_teks("Username: ")
    while cari_akun(username):
        print("Username sudah digunakan.")
        username = input_teks("Username lain: ")
    password = input_teks("Password: ")
    akun_baru = {
        "nama": nama, "username": username,
        "password": password, "peran": peran
    }
    if peran == "sopir":
        akun_baru["kode_rute"] = kode_rute
    data["akun"].append(akun_baru)
    simpan_data()
    print("Akun berhasil dibuat.")
    if peran == "sopir":
        print("Sopir ditugaskan untuk rute", kode_rute)

def registrasi():
    buat_akun("penumpang")

def login():
    username = input_teks("Username: ")
    password = input_teks("Password: ")
    akun = cari_akun(username)
    if akun and akun["password"] == password:
        print("Selamat datang,", akun["nama"])
        return akun
    print("Username atau password salah.")
    return None

def cari_rute(kode):
    for rute in data["rute"]:
        if rute["kode"].lower() == kode.lower():
            return rute
    return None

def kursi_kosong(rute):
    return sum(1 for baris in rute["kursi"] for kursi in baris if kursi == "O")

def lihat_rute():
    print("\nKODE | ASAL - TUJUAN | TANGGAL | KENDARAAN | HARGA | KURSI KOSONG")
    for rute in data["rute"]:
        print(rute["kode"], "|", rute["asal"], "-", rute["tujuan"], "|",
              rute.get("tanggal", "-"), "|", rute.get("kendaraan", "-"), "| Rp",
              rute["harga"], "|", kursi_kosong(rute), "/",
              rute.get("jumlah_kursi", 0), "|",
              rute.get("status", "Belum Berangkat"))

def tambah_rute():
    print("\nPilih kendaraan:")
    kendaraan = {
        1: ("Mobil Travel", 6),
        2: ("Elf/HiAce", 15),
        3: ("Bus Kecil", 20)
    }
    for nomor, (nama, kapasitas) in kendaraan.items():
        print(f"{nomor}. {nama} ({kapasitas} kursi penumpang)")
    pilihan = input_angka("Jenis kendaraan: ", 1, 3)
    nama_kendaraan, jumlah = kendaraan[pilihan]
    asal = input_teks("Kota asal: ").title()
    tujuan = input_teks("Kota tujuan: ").title()
    tanggal = input_teks("Tanggal (YYYY-MM-DD): ")
    waktu = input_teks("Waktu (HH:MM): ")
    harga = input_angka("Harga tiket: ", 1)
    data["rute"].append({
        "kode": "", "asal": asal, "tujuan": tujuan,
        "tanggal": tanggal, "waktu": waktu, "harga": harga,
        "kendaraan": nama_kendaraan,
        "jumlah_kursi": jumlah, "kursi": buat_kursi(jumlah),
        "status": "Belum Berangkat"
    })
    atur_ulang_kode_rute()
    simpan_data()
    print("Rute berhasil ditambahkan dengan kode:",
          data["rute"][-1]["kode"])

def hapus_rute():
    lihat_rute()
    kode = input_teks("Masukkan kode rute yang akan dihapus: ").upper()
    rute = cari_rute(kode)
    if not rute:
        print("Rute tidak ditemukan.")
        return
    for pesanan in data["pemesanan"]:
        if pesanan.get("kode_rute") == rute["kode"] and pesanan.get("status") == "Aktif":
            print("Rute tidak bisa dihapus karena masih memiliki pemesanan aktif.")
            return
    for akun in data["akun"]:
        if akun.get("peran") == "sopir" and akun.get("kode_rute") == rute["kode"]:
            print("Rute tidak bisa dihapus karena masih menjadi tugas akun sopir", akun["username"])
            return
    data["rute"].remove(rute)
    atur_ulang_kode_rute()
    simpan_data()
    print("Rute berhasil dihapus. Kode rute lainnya sudah diurutkan ulang.")

def tampilkan_kursi(rute):
    nomor = 1
    print("\nTampilan kursi (O = kosong, X = terisi)")
    print("                 SOPIR")
    print("             [  DEPAN  ]")
    for baris in rute["kursi"]:
        kiri = []
        kanan = []
        for isi in baris:
            kursi = f"[{nomor}:{isi}]"
            if len(kiri) < 2:
                kiri.append(kursi)
            else:
                kanan.append(kursi)
            nomor += 1
        print("  ".join(kiri), "   ", "  ".join(kanan))

def hitung_total(rute, jumlah):
    return (rute["harga"] * jumlah) + BIAYA_ADMIN

def pesan_tiket(akun):
    while True:
        lihat_rute()
        kode = input_teks("Pilih kode rute (atau 0 untuk batal): ").upper()
        if kode == "0":
            return
        rute = cari_rute(kode)
        if not rute:
            print("Kode rute tidak ditemukan. Silakan pilih lagi.")
            continue
        if rute["status"] != "Belum Berangkat":
            print(f"Rute {rute['kode']} berstatus {rute['status']}.")
            print("Silakan pilih rute lain yang belum berangkat.")
            continue
        if kursi_kosong(rute) == 0:
            print("Kursi pada rute ini sudah penuh. Silakan pilih rute lain.")
            continue
        break
    jumlah = input_angka("Jumlah tiket: ", 1, kursi_kosong(rute))
    pilihan_kursi = []
    for i in range(jumlah):
        tampilkan_kursi(rute)
        nomor = input_angka("Pilih nomor kursi: ", 1, rute["jumlah_kursi"])
        baris = (nomor - 1) // KURSI_PER_BARIS
        kolom = (nomor - 1) % KURSI_PER_BARIS
        if rute["kursi"][baris][kolom] == "X" or nomor in pilihan_kursi:
            print("Kursi sudah dipilih. Pemesanan dibatalkan.")
            return
        pilihan_kursi.append(nomor)
    penumpang = []
    for i in range(jumlah):
        nama = input_teks(f"Nama penumpang {i + 1}: ")
        umur = input_angka("Umur: ", 0, 120)
        penumpang.append({
            "nama": nama, "umur": umur,
            "kursi": pilihan_kursi[i], "status": "Aktif"
        })
    total = hitung_total(rute, jumlah)
    print("Total pembayaran: Rp", total)
    if input("Lanjutkan pemesanan? (y/n): ").lower() != "y":
        return
    for nomor in pilihan_kursi:
        baris = (nomor - 1) // KURSI_PER_BARIS
        kolom = (nomor - 1) % KURSI_PER_BARIS
        rute["kursi"][baris][kolom] = "X"
    pesanan = {
        "kode": buat_kode_pemesanan(),
        "username": akun["username"], "nama": akun["nama"],
        "kode_rute": rute["kode"], "asal": rute["asal"],
        "tujuan": rute["tujuan"], "tanggal": rute["tanggal"],
        "waktu": rute["waktu"], "penumpang": penumpang,
        "total": total, "pembayaran": "Belum Lunas", "status": "Aktif"
    }
    data["pemesanan"].append(pesanan)
    simpan_data()
    print("Pemesanan berhasil. Kode tiket:", pesanan["kode"])

def daftar_penumpang(pesanan):
    for nomor, orang in enumerate(pesanan.get("penumpang", []), start=1):
        status = orang.get("status", "Aktif")
        print(f"   {nomor}. {orang['nama']} | Umur: {orang['umur']} "
              f"| Kursi: {orang['kursi']} | {status}")

def riwayat(akun):
    ditemukan = False
    for pesanan in data["pemesanan"]:
        if akun["peran"] == "admin" or pesanan["username"] == akun["username"]:
            print("\nKode pemesanan:", pesanan["kode"])
            print("Pemesan akun:", pesanan.get("nama", "-"))
            print("Rute:", pesanan["asal"], "-", pesanan["tujuan"],
                  f"({pesanan.get('kode_rute', '-')})")
            print("Tanggal:", pesanan["tanggal"], "| Waktu:", pesanan["waktu"])
            print("Daftar penumpang:")
            daftar_penumpang(pesanan)
            print("Total: Rp", pesanan["total"])
            print("Pembayaran:", pesanan["pembayaran"])
            print("Status pemesanan:", pesanan["status"])
            ditemukan = True
    if not ditemukan:
        print("Belum ada pemesanan.")

def cari_pesanan(kode, akun):
    for pesanan in data["pemesanan"]:
        pemilik = pesanan["username"] == akun["username"]
        if pesanan["kode"].upper() == kode.upper() and (
                pemilik or akun["peran"] == "admin"):
            return pesanan
    return None

def hitung_penumpang_aktif(pesanan):
    return sum(1 for orang in pesanan["penumpang"]
               if orang.get("status", "Aktif") == "Aktif")

def perbarui_status_pesanan(pesanan):
    if hitung_penumpang_aktif(pesanan) == 0:
        pesanan["status"] = "Dibatalkan"
        pesanan["total"] = 0
    else:
        pesanan["status"] = "Aktif"

def bayar_tiket(akun):
    pesanan = cari_pesanan(input_teks("Kode pemesanan: ").upper(), akun)
    if not pesanan or pesanan["status"] != "Aktif":
        print("Pemesanan tidak ditemukan atau sudah dibatalkan.")
        return
    if pesanan["pembayaran"] == "Lunas":
        print("Tiket sudah dibayar.")
        return
    print("Total pembayaran: Rp", pesanan["total"])
    print("1. Tunai\n2. Transfer (simulasi)")
    metode = input_angka("Pilih pembayaran: ", 1, 2)
    if metode == 1:
        uang = input_angka("Uang yang dibayarkan: ", pesanan["total"])
        print("Kembalian: Rp", uang - pesanan["total"])
    else:
        print("Pembayaran transfer disimulasikan.")
    pesanan["pembayaran"] = "Lunas"
    simpan_data()
    print("Pembayaran berhasil.")

def batalkan_tiket(akun):
    pesanan = cari_pesanan(input_teks("Kode pemesanan: ").upper(), akun)
    if not pesanan or pesanan["status"] != "Aktif":
        print("Pemesanan tidak ditemukan atau sudah dibatalkan.")
        return
    aktif = [orang for orang in pesanan["penumpang"]
             if orang.get("status", "Aktif") == "Aktif"]
    print("\nPilih penumpang yang tiketnya akan dibatalkan:")
    for nomor, orang in enumerate(aktif, start=1):
        print(f"{nomor}. {orang['nama']} | Kursi {orang['kursi']}")
    pilihan = input_angka("Nomor penumpang: ", 1, len(aktif))
    orang = aktif[pilihan - 1]
    rute = cari_rute(pesanan.get("kode_rute", ""))
    if rute:
        nomor_kursi = orang["kursi"]
        baris = (nomor_kursi - 1) // KURSI_PER_BARIS
        kolom = (nomor_kursi - 1) % KURSI_PER_BARIS
        rute["kursi"][baris][kolom] = "O"
    orang["status"] = "Dibatalkan"
    jumlah_aktif = hitung_penumpang_aktif(pesanan)
    if jumlah_aktif:
        rute_lama = rute
        harga = rute_lama["harga"] if rute_lama else 0
        pesanan["total"] = harga * jumlah_aktif + BIAYA_ADMIN
    perbarui_status_pesanan(pesanan)
    simpan_data()
    print(f"Tiket atas nama {orang['nama']} berhasil dibatalkan.")
    if pesanan["pembayaran"] == "Lunas":
        print("Catatan: status pembayaran tetap Lunas; pengembalian dana tidak disimulasikan.")

def ubah_pesanan(akun):
    pesanan = cari_pesanan(input_teks("Kode pemesanan: ").upper(), akun)
    if not pesanan or pesanan["status"] != "Aktif":
        print("Pemesanan tidak ditemukan atau sudah dibatalkan.")
        return
    aktif = [orang for orang in pesanan["penumpang"]
             if orang.get("status", "Aktif") == "Aktif"]
    print("\nPilih data penumpang yang ingin diubah:")
    for nomor, orang in enumerate(aktif, start=1):
        print(f"{nomor}. {orang['nama']} | Umur: {orang['umur']} "
              f"| Kursi: {orang['kursi']}")
    pilihan = input_angka("Nomor penumpang: ", 1, len(aktif))
    orang = aktif[pilihan - 1]
    print("Kosongkan perubahan nama jika tidak ingin mengganti nama.")
    nama_baru = input("Nama baru: ").strip()
    if nama_baru:
        orang["nama"] = nama_baru
    umur_baru = input("Umur baru (Enter jika tetap): ").strip()
    if umur_baru:
        try:
            umur = int(umur_baru)
            if 0 <= umur <= 120:
                orang["umur"] = umur
            else:
                print("Umur di luar batas. Umur tidak diubah.")
        except ValueError:
            print("Umur tidak valid. Umur tidak diubah.")
    if input("Ingin mengganti kursi? (y/n): ").lower() == "y":
        rute = cari_rute(pesanan.get("kode_rute", ""))
        if not rute or rute["status"] != "Belum Berangkat":
            print("Kursi tidak dapat diubah karena rute tidak tersedia atau sudah berangkat.")
        else:
            kursi_lama = orang["kursi"]
            baris_lama = (kursi_lama - 1) // KURSI_PER_BARIS
            kolom_lama = (kursi_lama - 1) % KURSI_PER_BARIS
            rute["kursi"][baris_lama][kolom_lama] = "O"
            tampilkan_kursi(rute)
            nomor = input_angka("Pilih nomor kursi baru: ", 1, rute["jumlah_kursi"])
            baris = (nomor - 1) // KURSI_PER_BARIS
            kolom = (nomor - 1) % KURSI_PER_BARIS
            if rute["kursi"][baris][kolom] == "X":
                print("Kursi sudah terisi. Kursi lama dikembalikan.")
                rute["kursi"][baris_lama][kolom_lama] = "X"
            else:
                rute["kursi"][baris][kolom] = "X"
                orang["kursi"] = nomor
    simpan_data()
    print("Data pesanan berhasil diperbarui.")

def hapus_akun(akun_login):
    print("\n=== HAPUS AKUN ===")
    for akun in data["akun"]:
        print(akun["username"], "|", akun["nama"], "|", akun["peran"])
    username = input_teks("Username akun yang akan dihapus: ")
    akun_target = cari_akun(username)
    if not akun_target:
        print("Akun tidak ditemukan.")
        return
    if akun_target["username"].lower() == akun_login["username"].lower():
        print("Admin tidak dapat menghapus akunnya sendiri.")
        return
    if akun_target["peran"] == "admin":
        print("Akun admin tidak dapat dihapus melalui menu ini.")
        return
    for pesanan in data["pemesanan"]:
        if pesanan["username"] == akun_target["username"] and pesanan["status"] == "Aktif":
            print("Akun tidak bisa dihapus karena masih memiliki pemesanan aktif.")
            return
    konfirmasi = input(
        f"Yakin menghapus akun {akun_target['nama']} ({username})? (y/n): "
    ).lower()
    if konfirmasi == "y":
        data["akun"].remove(akun_target)
        simpan_data()
        print("Akun berhasil dihapus. Riwayat pemesanan lama tetap disimpan.")
    else:
        print("Penghapusan akun dibatalkan.")

def atur_tugas_sopir():
    sopir = [akun for akun in data["akun"] if akun.get("peran") == "sopir"]
    if not sopir:
        print("Belum ada akun sopir.")
        return
    print("\n=== ATUR TUGAS SOPIR ===")
    for akun_sopir in sopir:
        print(akun_sopir["username"], "|", akun_sopir["nama"], "| Rute:", akun_sopir.get("kode_rute", "Belum ditugaskan"))
    username = input_teks("Username sopir yang akan diatur: ")
    target = next((a for a in sopir if a["username"].lower() == username.lower()), None)
    if not target:
        print("Akun sopir tidak ditemukan.")
        return
    print("\nPilih rute tugas baru:")
    for rute in data["rute"]:
        pemilik = next((a for a in sopir if a.get("kode_rute") == rute["kode"] and a != target), None)
        if not pemilik:
            tanda = " (tugas saat ini)" if target.get("kode_rute") == rute["kode"] else ""
            print(rute["kode"], "|", rute["asal"], "-", rute["tujuan"], tanda)
    kode = input_teks("Kode rute: ").upper()
    rute_pilihan = cari_rute(kode)
    if not rute_pilihan:
        print("Rute tidak ditemukan.")
        return
    pemilik = next((a for a in sopir if a.get("kode_rute") == kode and a != target), None)
    if pemilik:
        print("Rute tersebut sudah ditugaskan kepada", pemilik["username"])
        return
    target["kode_rute"] = kode
    simpan_data()
    print("Tugas sopir berhasil diperbarui:", target["username"], "->", kode)

def menu_admin(akun):
    while True:
        print("\n=== MENU ADMIN ===")
        print("1. Lihat rute\n2. Tambah rute\n3. Hapus rute")
        print("4. Lihat pemesanan\n5. Tambah sopir\n6. Hapus akun")
        print("7. Atur tugas sopir")
        print("0. Logout")
        pilih = input_angka("Pilih: ", 0, 7)
        if pilih == 1:
            lihat_rute()
        elif pilih == 2:
            tambah_rute()
        elif pilih == 3:
            hapus_rute()
        elif pilih == 4:
            riwayat(akun)
        elif pilih == 5:
            buat_akun("sopir")
        elif pilih == 6:
            hapus_akun(akun)
        elif pilih == 7:
            atur_tugas_sopir()
        else:
            break

def menu_penumpang(akun):
    while True:
        print("\n=== MENU PENUMPANG ===")
        print("1. Lihat rute\n2. Pesan tiket\n3. Riwayat")
        print("4. Bayar tiket\n5. Batalkan tiket\n6. Ubah pesanan")
        print("0. Logout")
        pilih = input_angka("Pilih: ", 0, 6)
        if pilih == 1:
            lihat_rute()
        elif pilih == 2:
            pesan_tiket(akun)
        elif pilih == 3:
            riwayat(akun)
        elif pilih == 4:
            bayar_tiket(akun)
        elif pilih == 5:
            batalkan_tiket(akun)
        elif pilih == 6:
            ubah_pesanan(akun)
        else:
            break

def menu_sopir(akun):
    kode_rute = akun.get("kode_rute")
    rute = cari_rute(kode_rute) if kode_rute else None
    if not rute:
        print("Akun sopir ini belum memiliki rute tugas. Hubungi admin.")
        return
    while True:
        print("\n=== MENU SOPIR ===")
        print("Rute tugas:")
        print(rute["kode"], "|", rute["asal"], "-", rute["tujuan"], "|", rute["tanggal"])
        print("Status saat ini:", rute["status"])
        print("1. Belum Berangkat\n2. Sedang Perjalanan\n3. Selesai\n0. Logout")
        pilih = input_angka("Pilih status: ", 0, 3)
        if pilih == 0:
            break
        status = ["Belum Berangkat", "Sedang Perjalanan", "Selesai"]
        rute["status"] = status[pilih - 1]
        simpan_data()
        print("Status perjalanan rute", kode_rute, "berhasil diperbarui.")

def main():
    baca_data()
    print("Login admin bawaan: username = admin, password = admin123")
    while True:
        print("\n====== GOTRAVEL ======")
        print("1. Login\n2. Registrasi penumpang\n0. Keluar")
        pilih = input_angka("Pilih menu: ", 0, 2)
        if pilih == 1:
            akun = login()
            if akun:
                if akun["peran"] == "admin":
                    menu_admin(akun)
                elif akun["peran"] == "penumpang":
                    menu_penumpang(akun)
                elif akun["peran"] == "sopir":
                    menu_sopir(akun)
        elif pilih == 2:
            registrasi()
        else:
            simpan_data()
            print("Terima kasih telah menggunakan GoTravel.")
            break
if __name__ == "__main__":
    main()
