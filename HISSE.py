import requests
from bs4 import BeautifulSoup
import time
import re
import csv
from datetime import datetime


class Hisse:
    def __init__(self):
        self.dongu = True
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })

    # ─────────────────────────────────────────────
    #  ANA PROGRAM AKISI
    # ─────────────────────────────────────────────

    def program(self):
        secim = self.menu()
        islemler = {
            "1": ("Guncel fiyatlar aliniyor...", self.guncelfiyat),
            "2": ("Kunye bilgileri aliniyor...", self.kunye),
            "3": ("Cari deger aliniyor...", self.carideger),
            "4": ("Getiri bilgileri aliniyor...", self.getiri),
            "5": ("Dahil olunan endeksler aliniyor...", self.dahilendeks),
            "6": ("Coklu hisse fiyatlari aliniyor...", self.coklu_fiyat),
            "7": ("Cikis yapiliyor...", self.cikis),
        }
        if secim in islemler:
            mesaj, fonksiyon = islemler[secim]
            print(f"\n{mesaj}\n")
            time.sleep(1)
            fonksiyon()

    def menu(self):
        secenekler = (
            "\nMerhabalar, Is Yatirim otomasyon sistemine hosgeldiniz."
            "\n\nLutfen yapmak istediginiz islemi seciniz:\n"
            "\n[1] - Guncel Fiyat"
            "\n[2] - Sirket Kunyesi"
            "\n[3] - Cari Degerler"
            "\n[4] - Getiri Rakamlari"
            "\n[5] - Sirketin Dahil Oldugu Endeksler"
            "\n[6] - Coklu Hisse Fiyat Karsilastirma"
            "\n[7] - Cikis"
            "\n\nSeciminiz: "
        )

        while True:
            try:
                secim = input(secenekler).strip()
                if not re.fullmatch(r"[1-7]", secim):
                    raise ValueError("Lutfen 1-7 arasinda bir secim yapiniz.")
            except ValueError as hata:
                print(f"\n[HATA] {hata}\n")
                time.sleep(1)
            else:
                return secim

    # ─────────────────────────────────────────────
    #  YARDIMCI METOTLAR
    # ─────────────────────────────────────────────

    def _get(self, url):
        """Guvenli HTTP GET; ag hatalarini yakalar."""
        try:
            yanit = self.session.get(url, timeout=10)
            yanit.raise_for_status()
            return BeautifulSoup(yanit.content, "html.parser")
        except requests.exceptions.ConnectionError:
            print("[HATA] Internet baglantisi kurulamadi.")
        except requests.exceptions.Timeout:
            print("[HATA] Sunucu yanit vermedi (zaman asimi).")
        except requests.exceptions.HTTPError as e:
            print(f"[HATA] HTTP hatasi: {e}")
        except requests.exceptions.RequestException as e:
            print(f"[HATA] Beklenmeyen ag hatasi: {e}")
        return None

    def _sirket_gir(self):
        """Kullanicidan sirket kodu alir ve buyuk harfe cevirir."""
        return input("Lutfen sirket kodunu giriniz (ornek: THYAO): ").strip().upper()

    def _csv_kaydet(self, dosya_adi, basliklar, satirlar):
        """Sonuclari CSV dosyasina kaydeder."""
        zaman = datetime.now().strftime("%Y%m%d_%H%M%S")
        tam_ad = f"{dosya_adi}_{zaman}.csv"
        try:
            with open(tam_ad, "w", newline="", encoding="utf-8-sig") as f:
                yazar = csv.writer(f)
                yazar.writerow(basliklar)
                yazar.writerows(satirlar)
            print(f"\n[BASARI] Veriler '{tam_ad}' dosyasina kaydedildi.")
        except OSError as e:
            print(f"[HATA] Dosya kaydedilemedi: {e}")

    def menudon(self):
        while True:
            x = input("\nAna menuye donmek icin [M], cikmak icin [C]: ").strip().upper()
            if x == "M":
                print("\nAna menuye donuluyor...\n")
                time.sleep(1)
                return
            elif x == "C":
                self.cikis()
            else:
                print("Gecersiz secim. Lutfen [M] veya [C] giriniz.")

    # ─────────────────────────────────────────────
    #  OZELLIKLER
    # ─────────────────────────────────────────────

    def guncelfiyat(self):
        """Tek bir hissenin guncel fiyat bilgilerini getirir."""
        while True:
            sirket = self._sirket_gir()
            url = "https://www.isyatirim.com.tr/tr-tr/analiz/hisse/Sayfalar/default.aspx"
            parser = self._get(url)
            if parser is None:
                self.menudon()
                return
            try:
                satir = parser.find(
                    "a",
                    {"href": f"/tr-tr/analiz/hisse/Sayfalar/sirket-karti.aspx?hisse={sirket}"}
                ).parent.parent.find_all("td")

                etiketler = ["Fiyat", "Degisim (%)", "Degisim (TL)", "Hacim (TL)", "Hacim (Adet)"]
                bilgiler = []
                for i in range(1, 6):
                    metin = satir[i].span.get_text(strip=True) if i == 2 else satir[i].get_text(strip=True)
                    bilgiler.append(metin)

                print(f"\n── {sirket} Guncel Fiyat Bilgileri ──")
                for etiket, bilgi in zip(etiketler, bilgiler):
                    print(f"  {etiket:<20}: {bilgi}")

                # CSV kaydet?
                kaydet = input("\nSonuclari CSV olarak kaydetmek ister misiniz? (E/H): ").strip().upper()
                if kaydet == "E":
                    self._csv_kaydet(f"{sirket}_fiyat", ["Sirket"] + etiketler, [[sirket] + bilgiler])
                break

            except AttributeError:
                print(f"[HATA] '{sirket}' kodu bulunamadi. Lutfen gecerli bir kod giriniz.")
                time.sleep(1)

        self.menudon()

    def coklu_fiyat(self):
        """Virgülle ayrilmis birden fazla hissenin fiyatlarini karsilastirir."""
        girdi = input("Karsilastirmak istediginiz hisse kodlarini virgülle giriniz (ornek: THYAO, ASELS, SISE): ")
        sirketler = [s.strip().upper() for s in girdi.split(",") if s.strip()]

        if not sirketler:
            print("[HATA] En az bir hisse kodu giriniz.")
            self.menudon()
            return

        url = "https://www.isyatirim.com.tr/tr-tr/analiz/hisse/Sayfalar/default.aspx"
        parser = self._get(url)
        if parser is None:
            self.menudon()
            return

        etiketler = ["Fiyat", "Degisim (%)", "Degisim (TL)", "Hacim (TL)", "Hacim (Adet)"]
        tum_satirlar = []

        print(f"\n{'─'*60}")
        for sirket in sirketler:
            try:
                satir = parser.find(
                    "a",
                    {"href": f"/tr-tr/analiz/hisse/Sayfalar/sirket-karti.aspx?hisse={sirket}"}
                ).parent.parent.find_all("td")

                bilgiler = []
                for i in range(1, 6):
                    metin = satir[i].span.get_text(strip=True) if i == 2 else satir[i].get_text(strip=True)
                    bilgiler.append(metin)

                print(f"\n  [{sirket}]")
                for etiket, bilgi in zip(etiketler, bilgiler):
                    print(f"    {etiket:<20}: {bilgi}")
                tum_satirlar.append([sirket] + bilgiler)

            except AttributeError:
                print(f"  [{sirket}] - Bulunamadi veya gecersiz kod.")

        print(f"{'─'*60}")

        if tum_satirlar:
            kaydet = input("\nSonuclari CSV olarak kaydetmek ister misiniz? (E/H): ").strip().upper()
            if kaydet == "E":
                self._csv_kaydet("coklu_hisse_fiyat", ["Sirket"] + etiketler, tum_satirlar)

        self.menudon()

    def kunye(self):
        """Sirketin kunye (kimlik) bilgilerini getirir."""
        while True:
            sirket = self._sirket_gir()
            url = f"https://www.isyatirim.com.tr/tr-tr/analiz/hisse/Sayfalar/sirket-karti.aspx?hisse={sirket}"
            parser = self._get(url)
            if parser is None:
                self.menudon()
                return
            try:
                div = parser.find("div", {"id": "ctl00_ctl58_g_6618a196_7edb_4964_a018_a88cc6875488"})
                if not div:
                    raise AttributeError
                satirlar = div.find_all("tr")
                print(f"\n── {sirket} Sirket Kunyesi ──")
                bilgiler = []
                for i in satirlar:
                    baslik = i.th.get_text(strip=True)
                    deger = i.td.get_text(strip=True)
                    print(f"  {baslik:<30}: {deger}")
                    bilgiler.append([baslik, deger])

                kaydet = input("\nSonuclari CSV olarak kaydetmek ister misiniz? (E/H): ").strip().upper()
                if kaydet == "E":
                    self._csv_kaydet(f"{sirket}_kunye", ["Alan", "Deger"], bilgiler)
                break

            except AttributeError:
                print(f"[HATA] '{sirket}' kodu bulunamadi. Lutfen gecerli bir kod giriniz.")
                time.sleep(1)

        self.menudon()

    def carideger(self):
        """Sirketin cari degerlerini getirir."""
        while True:
            sirket = self._sirket_gir()
            url = f"https://www.isyatirim.com.tr/tr-tr/analiz/hisse/Sayfalar/sirket-karti.aspx?hisse={sirket}"
            parser = self._get(url)
            if parser is None:
                self.menudon()
                return
            try:
                div = parser.find("div", {"id": "ctl00_ctl58_g_76ae4504_9743_4791_98df_dce2ca95cc0d"})
                if not div:
                    raise AttributeError
                satirlar = div.find_all("tr")
                print(f"\n── {sirket} Cari Degerler ──")
                bilgiler = []
                for i in satirlar:
                    baslik = i.th.get_text(strip=True)
                    deger = i.td.get_text(strip=True)
                    print(f"  {baslik:<30}: {deger}")
                    bilgiler.append([baslik, deger])

                kaydet = input("\nSonuclari CSV olarak kaydetmek ister misiniz? (E/H): ").strip().upper()
                if kaydet == "E":
                    self._csv_kaydet(f"{sirket}_carideger", ["Alan", "Deger"], bilgiler)
                break

            except AttributeError:
                print(f"[HATA] '{sirket}' kodu bulunamadi. Lutfen gecerli bir kod giriniz.")
                time.sleep(1)

        self.menudon()

    def getiri(self):
        """Sirketin getiri rakamlarini getirir."""
        while True:
            sirket = self._sirket_gir()
            url = f"https://www.isyatirim.com.tr/tr-tr/analiz/hisse/Sayfalar/sirket-karti.aspx?hisse={sirket}"
            parser = self._get(url)
            if parser is None:
                self.menudon()
                return
            try:
                div = parser.find("div", {"id": "ctl00_ctl58_g_aa8fd74f_f3b0_41b2_9767_ea6f3a837982"})
                if not div:
                    raise AttributeError
                satirlar = div.find("table").find("tbody").find_all("tr")
                print(f"\n── {sirket} Getiri Rakamlari ──")
                etiketler = ["Birim", "Gunluk (%)", "Haftalik (%)", "Aylik (%)", "Yil Ici (%)"]
                bilgiler_listesi = []
                for satir in satirlar:
                    sutunlar = satir.find_all("td")
                    if len(sutunlar) >= 5:
                        bilgiler = [sutunlar[i].get_text(strip=True) for i in range(5)]  # BUG DUZELTILDI: .strin -> .string
                        for etiket, bilgi in zip(etiketler, bilgiler):
                            print(f"  {etiket:<20}: {bilgi}")
                        print()
                        bilgiler_listesi.append(bilgiler)

                kaydet = input("Sonuclari CSV olarak kaydetmek ister misiniz? (E/H): ").strip().upper()
                if kaydet == "E":
                    self._csv_kaydet(f"{sirket}_getiri", etiketler, bilgiler_listesi)
                break

            except AttributeError:
                print(f"[HATA] '{sirket}' kodu bulunamadi. Lutfen gecerli bir kod giriniz.")
                time.sleep(1)

        self.menudon()

    def dahilendeks(self):
        """Sirketin dahil oldugu endeksleri getirir."""
        while True:
            sirket = self._sirket_gir()
            url = f"https://www.isyatirim.com.tr/tr-tr/analiz/hisse/Sayfalar/sirket-karti.aspx?hisse={sirket}"
            parser = self._get(url)
            if parser is None:
                self.menudon()
                return
            try:
                div = parser.find("div", {"id": "ctl00_ctl58_g_655a851d_3b9f_45b0_a2d4_b287d18715c9"})
                if not div:
                    raise AttributeError
                th_etiketler = div.find_all("th")
                td_degerler = div.find_all("td")
                print(f"\n── {sirket} Dahil Oldugu Endeksler ──")
                bilgiler = []
                for th, td in zip(th_etiketler, td_degerler):
                    baslik = th.get_text(strip=True)
                    deger = td.get_text(strip=True)
                    print(f"  {baslik:<30}: {deger}")
                    bilgiler.append([baslik, deger])

                kaydet = input("\nSonuclari CSV olarak kaydetmek ister misiniz? (E/H): ").strip().upper()
                if kaydet == "E":
                    self._csv_kaydet(f"{sirket}_endeks", ["Endeks", "Deger"], bilgiler)
                break

            except AttributeError:
                print(f"[HATA] '{sirket}' kodu bulunamadi veya endeks bilgisi mevcut degil.")
                time.sleep(1)

        self.menudon()

    def cikis(self):
        print("\nProgramdan cikiliyor. Iyi gunler!\n")
        self.dongu = False
        exit()


# ─────────────────────────────────────────────
#  BASLANGIC NOKTASI
# ─────────────────────────────────────────────

if __name__ == "__main__":
    sistem = Hisse()
    while sistem.dongu:
        sistem.program()