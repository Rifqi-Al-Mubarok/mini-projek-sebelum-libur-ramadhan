"""
SISTEM MANAJEMEN PERPUSTAKAAN KITAB
OOP Project - Manajemen Perpustakaan Kitab Kuning
Fitur: Tambah Buku, Cari Buku, Peminjaman, Pengembalian
"""

from datetime import datetime, timedelta
from typing import List, Dict, Optional, Union
import json
import os

# ====================== CLASS USER (PARENT) ======================
class User:
    """
    Class parent untuk semua user (Admin dan Santri)
    Menerapkan konsep Inheritance
    """
    def __init__(self, username: str, password: str, role: str):
        self.username = username
        self.__password = password  # Encapsulation: private attribute
        self.role = role
    
    # Getter untuk password (tidak bisa langsung diakses)
    def check_password(self, password: str) -> bool:
        """Method untuk mengecek password"""
        return self.__password == password
    
    def get_role(self) -> str:
        """Mendapatkan role user"""
        return self.role


# ====================== CLASS ADMIN (CHILD) ======================
class Admin(User):
    """Class Admin yang mewarisi class User"""
    def __init__(self, username: str, password: str):
        super().__init__(username, password, "admin")
        self.nama_lengkap = "Administrator"
    
    def get_admin_info(self) -> str:
        return f"Admin: {self.nama_lengkap}"


# ====================== CLASS SANTRI (CHILD) ======================
class Santri(User):
    """Class Santri yang mewarisi class User"""
    def __init__(self, nis: str, nama: str, password: str):
        super().__init__(nis, password, "santri")
        self.nis = nis
        self.nama = nama
        self.__saldo_denda = 0  # Private attribute untuk denda
    
    # Getter dengan property
    @property
    def saldo_denda(self) -> int:
        return self.__saldo_denda
    
    # Setter dengan property
    @saldo_denda.setter
    def saldo_denda(self, value: int) -> None:
        if value >= 0:
            self.__saldo_denda = value
        else:
            raise ValueError("Saldo denda tidak boleh negatif")
    
    def bayar_denda(self, jumlah: int) -> bool:
        """Method untuk membayar denda"""
        if jumlah <= self.__saldo_denda:
            self.__saldo_denda -= jumlah
            return True
        return False
    
    def get_info(self) -> str:
        return f"Santri: {self.nama} (NIS: {self.nis})"


# ====================== CLASS BUKU ======================
class Buku:
    """Class untuk merepresentasikan buku/kitab"""
    def __init__(self, id_buku: str, judul: str, penulis: str, 
                 kategori: str, stok: int):
        self.id_buku = id_buku
        self.judul = judul
        self.penulis = penulis
        self.kategori = kategori
        self.__stok = stok  # Private attribute untuk stok
    
    # Getter stok
    @property
    def stok(self) -> int:
        return self.__stok
    
    # Method untuk mengurangi stok
    def kurangi_stok(self, jumlah: int = 1) -> bool:
        """Mengurangi stok buku, return False jika stok tidak cukup"""
        if self.__stok >= jumlah:
            self.__stok -= jumlah
            return True
        return False
    
    # Method untuk menambah stok
    def tambah_stok(self, jumlah: int = 1) -> None:
        """Menambah stok buku"""
        self.__stok += jumlah
    
    def get_info(self) -> str:
        """Mendapatkan informasi lengkap buku"""
        status = "Tersedia" if self.__stok > 0 else "Tidak Tersedia"
        return f"[{self.id_buku}] {self.judul} - {self.penulis} | Kategori: {self.kategori} | Stok: {self.__stok} ({status})"


# ====================== CLASS PEMINJAMAN ======================
class Peminjaman:
    """Class untuk mencatat transaksi peminjaman"""
    def __init__(self, id_pinjam: str, santri: Santri, buku: Buku):
        self.id_pinjam = id_pinjam
        self.santri = santri
        self.buku = buku
        self.tanggal_pinjam = datetime.now()
        self.tanggal_kembali = self.tanggal_pinjam + timedelta(days=7)  # 7 hari peminjaman
        self.tanggal_pengembalian: Optional[datetime] = None
        self.status = "DIPINJAM"  # DIPINJAM, DIKEMBALIKAN, TERLAMBAT
    
    def hitung_denda(self) -> int:
        """Menghitung denda jika telat mengembalikan"""
        if self.tanggal_pengembalian:
            if self.tanggal_pengembalian > self.tanggal_kembali:
                selisih = (self.tanggal_pengembalian - self.tanggal_kembali).days
                return selisih * 1000  # Denda Rp 1000/hari
        return 0
    
    def kembalikan(self) -> int:
        """Proses pengembalian buku, return jumlah denda"""
        self.tanggal_pengembalian = datetime.now()
        self.status = "DIKEMBALIKAN"
        denda = self.hitung_denda()
        
        # Tambah stok buku kembali
        self.buku.tambah_stok()
        
        return denda
    
    def get_info(self) -> str:
        """Info peminjaman"""
        return (f"ID: {self.id_pinjam} | {self.santri.nama} -> "
                f"'{self.buku.judul}' | Pinjam: {self.tanggal_pinjam.strftime('%d/%m/%Y')} | "
                f"Kembali: {self.tanggal_kembali.strftime('%d/%m/%Y')} | Status: {self.status}")


# ====================== CLASS PERPUSTAKAAN (MAIN SYSTEM) ======================
class Perpustakaan:
    """
    Class utama yang mengelola seluruh sistem perpustakaan
    Mengandung semua data dan method untuk operasional
    """
    def __init__(self):
        self.__daftar_buku: Dict[str, Buku] = {}  # Private: dictionary buku
        self.__daftar_user: Dict[str, User] = {}  # Private: dictionary user
        self.__daftar_peminjaman: Dict[str, Peminjaman] = {}  # Private: dictionary peminjaman
        self.current_user: Optional[User] = None
        self.__load_data()  # Load data dari file jika ada
        
        # Inisialisasi data default jika kosong
        self.__init_default_data()
    
    def __init_default_data(self):
        """Inisialisasi data default (private method)"""
        # Tambah admin default
        if "admin" not in self.__daftar_user:
            admin = Admin("admin", "admin123")
            self.__daftar_user["admin"] = admin
        
        # Tambah santri default
        if "12345" not in self.__daftar_user:
            santri = Santri("12345", "Ahmad Santri", "santri123")
            self.__daftar_user["12345"] = santri
        
        # Tambah beberapa buku default
        buku_default = [
            ("B001", "Fathul Qorib", "Ibnu Qosim", "Fiqih", 5),
            ("B002", "Alfiyah Ibnu Malik", "Ibnu Malik", "Nahwu", 3),
            ("B003", "Tafsir Jalalain", "Jalaluddin", "Tafsir", 2),
            ("B004", "Riyadhus Shalihin", "Imam Nawawi", "Hadits", 4),
            ("B005", "Bulughul Maram", "Ibnu Hajar", "Hadits", 3)
        ]
        
        for id_buku, judul, penulis, kategori, stok in buku_default:
            if id_buku not in self.__daftar_buku:
                buku = Buku(id_buku, judul, penulis, kategori, stok)
                self.__daftar_buku[id_buku] = buku
    
    def __load_data(self):
        """Load data dari file JSON (private method)"""
        if os.path.exists("data_perpustakaan.json"):
            try:
                with open("data_perpustakaan.json", "r") as file:
                    data = json.load(file)
                    # TODO: Implementasi load data dari JSON
                    print("✅ Data berhasil dimuat dari file")
            except:
                print("⚠️ Gagal memuat data, menggunakan data default")
    
    def __save_data(self):
        """Save data ke file JSON (private method)"""
        try:
            # TODO: Implementasi save data ke JSON
            with open("data_perpustakaan.json", "w") as file:
                json.dump({"status": "data tersimpan"}, file)
        except:
            print("⚠️ Gagal menyimpan data")
    
    # ====================== METHOD LOGIN ======================
    def login(self) -> bool:
        """Method untuk login user"""
        print("\n" + "="*50)
        print("                LOGIN PERPUSTAKAAN")
        print("="*50)
        print("1. Login sebagai Admin")
        print("2. Login sebagai Santri")
        print("3. Kembali")
        
        try:
            pilihan = int(input("\nPilih tipe login (1-3): "))
            
            if pilihan == 1:  # Admin login
                username = input("Username: ")
                password = input("Password: ")
                
                user = self.__daftar_user.get(username)
                if user and user.role == "admin" and user.check_password(password):
                    self.current_user = user
                    print(f"\n✅ Selamat datang, {user.username} (Admin)")
                    return True
                else:
                    print("\n❌ Username atau password salah!")
                    return False
            
            elif pilihan == 2:  # Santri login
                nis = input("NIS: ")
                password = input("Password: ")
                
                user = self.__daftar_user.get(nis)
                if user and user.role == "santri" and user.check_password(password):
                    self.current_user = user
                    print(f"\n✅ Selamat datang, {user.nama} (Santri)")
                    return True
                else:
                    print("\n❌ NIS atau password salah!")
                    return False
            
            elif pilihan == 3:
                return False
            
            else:
                print("\n❌ Pilihan tidak valid!")
                return False
                
        except ValueError:
            print("\n❌ Input harus berupa angka!")
            return False
    
    def logout(self):
        """Method untuk logout"""
        self.current_user = None
        print("\n✅ Anda telah logout")
    
    # ====================== METHOD UNTUK BUKU ======================
    def tambah_buku(self):
        """Method untuk admin menambah buku baru"""
        if not self.current_user or self.current_user.role != "admin":
            print("\n❌ Hanya admin yang bisa menambah buku!")
            return
        
        print("\n" + "="*50)
        print("                TAMBAH BUKU BARU")
        print("="*50)
        
        id_buku = input("ID Buku (contoh: B006): ").upper()
        
        # Cek apakah ID sudah ada
        if id_buku in self.__daftar_buku:
            print(f"\n❌ Buku dengan ID {id_buku} sudah ada!")
            return
        
        judul = input("Judul Kitab: ")
        penulis = input("Penulis: ")
        kategori = input("Kategori (Fiqih/Nahwu/Tafsir/Hadits/dll): ")
        
        try:
            stok = int(input("Stok: "))
            if stok < 0:
                print("\n❌ Stok tidak boleh negatif!")
                return
        except ValueError:
            print("\n❌ Stok harus berupa angka!")
            return
        
        buku = Buku(id_buku, judul, penulis, kategori, stok)
        self.__daftar_buku[id_buku] = buku
        
        print(f"\n✅ Buku '{judul}' berhasil ditambahkan!")
        self.__save_data()
    
    def lihat_semua_buku(self):
        """Method untuk melihat semua buku"""
        print("\n" + "="*60)
        print("                DAFTAR SEMUA KITAB")
        print("="*60)
        
        if not self.__daftar_buku:
            print("\n📚 Belum ada buku di perpustakaan")
            return
        
        # Kelompokkan berdasarkan kategori
        buku_per_kategori: Dict[str, List[Buku]] = {}
        for buku in self.__daftar_buku.values():
            if buku.kategori not in buku_per_kategori:
                buku_per_kategori[buku.kategori] = []
            buku_per_kategori[buku.kategori].append(buku)
        
        for kategori, daftar_buku in buku_per_kategori.items():
            print(f"\n📖 KATEGORI: {kategori.upper()}")
            print("-" * 40)
            for buku in daftar_buku:
                print(f"  {buku.get_info()}")
    
    def cari_buku(self):
        """Method untuk mencari buku berdasarkan judul atau kategori"""
        print("\n" + "="*50)
        print("                CARI KITAB")
        print("="*50)
        print("1. Cari berdasarkan Judul")
        print("2. Cari berdasarkan Kategori")
        print("3. Lihat semua buku")
        
        try:
            pilihan = int(input("\nPilih metode pencarian (1-3): "))
            
            if pilihan == 1:
                keyword = input("Masukkan judul kitab: ").lower()
                ditemukan = []
                
                for buku in self.__daftar_buku.values():
                    if keyword in buku.judul.lower():
                        ditemukan.append(buku)
                
                if ditemukan:
                    print(f"\n📚 Ditemukan {len(ditemukan)} kitab:")
                    for buku in ditemukan:
                        print(f"  {buku.get_info()}")
                else:
                    print(f"\n❌ Tidak ditemukan kitab dengan judul '{keyword}'")
            
            elif pilihan == 2:
                keyword = input("Masukkan kategori: ").lower()
                ditemukan = []
                
                for buku in self.__daftar_buku.values():
                    if keyword in buku.kategori.lower():
                        ditemukan.append(buku)
                
                if ditemukan:
                    print(f"\n📚 Ditemukan {len(ditemukan)} kitab dalam kategori '{keyword}':")
                    for buku in ditemukan:
                        print(f"  {buku.get_info()}")
                else:
                    print(f"\n❌ Tidak ditemukan kitab dalam kategori '{keyword}'")
            
            elif pilihan == 3:
                self.lihat_semua_buku()
            
            else:
                print("\n❌ Pilihan tidak valid!")
                
        except ValueError:
            print("\n❌ Input harus berupa angka!")
    
    def hapus_buku(self):
        """Method untuk admin menghapus buku"""
        if not self.current_user or self.current_user.role != "admin":
            print("\n❌ Hanya admin yang bisa menghapus buku!")
            return
        
        print("\n" + "="*50)
        print("                HAPUS KITAB")
        print("="*50)
        
        id_buku = input("Masukkan ID buku yang akan dihapus: ").upper()
        
        if id_buku in self.__daftar_buku:
            buku = self.__daftar_buku[id_buku]
            print(f"\nBuku yang akan dihapus:")
            print(f"  {buku.get_info()}")
            
            konfirmasi = input("\nYakin ingin menghapus? (y/n): ").lower()
            if konfirmasi == 'y':
                del self.__daftar_buku[id_buku]
                print(f"\n✅ Buku berhasil dihapus!")
                self.__save_data()
            else:
                print("\n⏭️ Penghapusan dibatalkan")
        else:
            print(f"\n❌ Buku dengan ID {id_buku} tidak ditemukan!")
    
    # ====================== METHOD PEMINJAMAN ======================
    def pinjam_buku(self):
        """Method untuk santri meminjam buku"""
        if not self.current_user or self.current_user.role != "santri":
            print("\n❌ Hanya santri yang bisa meminjam buku!")
            return
        
        print("\n" + "="*50)
        print("                PINJAM KITAB")
        print("="*50)
        
        # Tampilkan buku yang tersedia
        print("\n📚 Buku yang tersedia:")
        buku_tersedia = [b for b in self.__daftar_buku.values() if b.stok > 0]
        
        if not buku_tersedia:
            print("  Tidak ada buku tersedia saat ini")
            return
        
        for buku in buku_tersedia[:5]:  # Tampilkan 5 buku pertama
            print(f"  {buku.get_info()}")
        
        id_buku = input("\nMasukkan ID buku yang ingin dipinjam: ").upper()
        
        if id_buku not in self.__daftar_buku:
            print(f"\n❌ Buku dengan ID {id_buku} tidak ditemukan!")
            return
        
        buku = self.__daftar_buku[id_buku]
        
        if buku.stok <= 0:
            print(f"\n❌ Maaf, buku '{buku.judul}' sedang tidak tersedia!")
            return
        
        # Proses peminjaman
        if buku.kurangi_stok():
            id_pinjam = f"P{len(self.__daftar_peminjaman) + 1:03d}"
            peminjaman = Peminjaman(id_pinjam, self.current_user, buku)
            self.__daftar_peminjaman[id_pinjam] = peminjaman
            
            print(f"\n✅ Berhasil meminjam buku '{buku.judul}'")
            print(f"   ID Peminjaman: {id_pinjam}")
            print(f"   Tanggal Kembali: {peminjaman.tanggal_kembali.strftime('%d/%m/%Y')}")
            print(f"   Denda terlambat: Rp 1.000/hari")
        else:
            print(f"\n❌ Gagal meminjam buku!")
    
    def kembalikan_buku(self):
        """Method untuk santri mengembalikan buku"""
        if not self.current_user or self.current_user.role != "santri":
            print("\n❌ Hanya santri yang bisa mengembalikan buku!")
            return
        
        print("\n" + "="*50)
        print("                KEMBALIKAN KITAB")
        print("="*50)
        
        # Cari peminjaman aktif santri ini
        peminjaman_santri = [
            p for p in self.__daftar_peminjaman.values() 
            if p.santri.nis == self.current_user.nis and p.status == "DIPINJAM"
        ]
        
        if not peminjaman_santri:
            print("\n📚 Anda tidak memiliki peminjaman aktif")
            return
        
        print("\n📚 Daftar peminjaman Anda:")
        for p in peminjaman_santri:
            print(f"  {p.get_info()}")
        
        id_pinjam = input("\nMasukkan ID Peminjaman: ").upper()
        
        if id_pinjam not in self.__daftar_peminjaman:
            print(f"\n❌ ID Peminjaman tidak ditemukan!")
            return
        
        peminjaman = self.__daftar_peminjaman[id_pinjam]
        
        if peminjaman.santri.nis != self.current_user.nis:
            print(f"\n❌ Ini bukan peminjaman Anda!")
            return
        
        if peminjaman.status != "DIPINJAM":
            print(f"\n❌ Buku sudah dikembalikan sebelumnya!")
            return
        
        # Proses pengembalian
        denda = peminjaman.kembalikan()
        
        print(f"\n✅ Buku '{peminjaman.buku.judul}' berhasil dikembalikan!")
        
        if denda > 0:
            print(f"⚠️ Anda terlambat mengembalikan! Denda: Rp {denda:,}")
            self.current_user.saldo_denda += denda
            print(f"   Saldo denda Anda sekarang: Rp {self.current_user.saldo_denda:,}")
    
    def lihat_peminjaman(self):
        """Method untuk melihat status peminjaman"""
        if not self.current_user:
            return
        
        print("\n" + "="*60)
        print("                STATUS PEMINJAMAN")
        print("="*60)
        
        if self.current_user.role == "admin":
            # Admin melihat semua peminjaman
            if not self.__daftar_peminjaman:
                print("\n📚 Belum ada data peminjaman")
                return
            
            for p in self.__daftar_peminjaman.values():
                print(f"  {p.get_info()}")
        
        else:  # Santri
            peminjaman_santri = [
                p for p in self.__daftar_peminjaman.values() 
                if p.santri.nis == self.current_user.nis
            ]
            
            if not peminjaman_santri:
                print(f"\n📚 {self.current_user.nama}, Anda belum pernah meminjam buku")
                return
            
            aktif = [p for p in peminjaman_santri if p.status == "DIPINJAM"]
            selesai = [p for p in peminjaman_santri if p.status == "DIKEMBALIKAN"]
            
            if aktif:
                print(f"\n📖 PEMINJAMAN AKTIF:")
                for p in aktif:
                    print(f"  {p.get_info()}")
            
            if selesai:
                print(f"\n✅ RIWAYAT PEMINJAMAN:")
                for p in selesai:
                    print(f"  {p.get_info()}")
    
    # ====================== METHOD MENU ======================
    def menu_admin(self):
        """Menu untuk admin"""
        while True:
            print("\n" + "="*50)
            print("            MENU ADMIN PERPUSTAKAAN")
            print("="*50)
            print(f"Selamat datang, {self.current_user.username}")
            print("-"*50)
            print("1. 📚 Tambah Buku Baru")
            print("2. 📖 Lihat Semua Buku")
            print("3. 🔍 Cari Buku")
            print("4. ❌ Hapus Buku")
            print("5. 📋 Lihat Semua Peminjaman")
            print("6. 🚪 Logout")
            
            try:
                pilihan = int(input("\nPilih menu (1-6): "))
                
                if pilihan == 1:
                    self.tambah_buku()
                elif pilihan == 2:
                    self.lihat_semua_buku()
                elif pilihan == 3:
                    self.cari_buku()
                elif pilihan == 4:
                    self.hapus_buku()
                elif pilihan == 5:
                    self.lihat_peminjaman()
                elif pilihan == 6:
                    self.logout()
                    break
                else:
                    print("\n❌ Pilihan tidak valid!")
                    
            except ValueError:
                print("\n❌ Input harus berupa angka!")
    
    def menu_santri(self):
        """Menu untuk santri"""
        while True:
            print("\n" + "="*50)
            print("            MENU SANTRI PERPUSTAKAAN")
            print("="*50)
            print(f"Selamat datang, {self.current_user.nama}")
            print(f"NIS: {self.current_user.nis}")
            if self.current_user.saldo_denda > 0:
                print(f"⚠️ Saldo Denda: Rp {self.current_user.saldo_denda:,}")
            print("-"*50)
            print("1. 🔍 Cari Buku")
            print("2. 📖 Lihat Semua Buku")
            print("3. 📤 Pinjam Buku")
            print("4. 📥 Kembalikan Buku")
            print("5. 📋 Status Peminjaman Saya")
            print("6. 💰 Bayar Denda")
            print("7. 🚪 Logout")
            
            try:
                pilihan = int(input("\nPilih menu (1-7): "))
                
                if pilihan == 1:
                    self.cari_buku()
                elif pilihan == 2:
                    self.lihat_semua_buku()
                elif pilihan == 3:
                    self.pinjam_buku()
                elif pilihan == 4:
                    self.kembalikan_buku()
                elif pilihan == 5:
                    self.lihat_peminjaman()
                elif pilihan == 6:
                    if self.current_user.saldo_denda > 0:
                        print(f"\n💰 Saldo denda Anda: Rp {self.current_user.saldo_denda:,}")
                        try:
                            bayar = int(input("Masukkan jumlah pembayaran: Rp "))
                            if self.current_user.bayar_denda(bayar):
                                print(f"✅ Pembayaran berhasil! Sisa denda: Rp {self.current_user.saldo_denda:,}")
                            else:
                                print("❌ Jumlah pembayaran melebihi denda!")
                        except ValueError:
                            print("❌ Input harus berupa angka!")
                    else:
                        print("\n✅ Anda tidak memiliki denda")
                elif pilihan == 7:
                    self.logout()
                    break
                else:
                    print("\n❌ Pilihan tidak valid!")
                    
            except ValueError:
                print("\n❌ Input harus berupa angka!")
    
    def main_menu(self):
        """Menu utama aplikasi"""
        while True:
            print("\n" + "="*60)
            print("       SISTEM MANAJEMEN PERPUSTAKAAN KITAB")
            print("                 Pondok Pesantren")
            print("="*60)
            print("1. 🔐 Login")
            print("2. ❌ Keluar")
            
            try:
                pilihan = int(input("\nPilih menu (1-2): "))
                
                if pilihan == 1:
                    if self.login():
                        if self.current_user.role == "admin":
                            self.menu_admin()
                        else:
                            self.menu_santri()
                elif pilihan == 2:
                    print("\n" + "="*60)
                    print("       Terima kasih telah menggunakan aplikasi ini")
                    print("              Jangan lupa jaga kitabnya! 📚")
                    print("="*60)
                    break
                else:
                    print("\n❌ Pilihan tidak valid!")
                    
            except ValueError:
                print("\n❌ Input harus berupa angka!")


# ====================== MAIN PROGRAM ======================
if __name__ == "__main__":
    """
    Entry point program
    Membuat objek Perpustakaan dan menjalankan menu utama
    """
    # Membuat aplikasi perpustakaan
    app = Perpustakaan()
    
    # Menjalankan menu utama
    app.main_menu()