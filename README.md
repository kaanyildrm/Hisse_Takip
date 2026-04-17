# 📈 İş Yatırım Hisse Takip Programı

Türk borsasındaki hisse senetlerine ait güncel fiyat, künye, cari değer, getiri ve endeks bilgilerini [İş Yatırım](https://www.isyatirim.com.tr) üzerinden çeken bir komut satırı otomasyon aracı.

---

## 🚀 Özellikler

| # | Özellik | Açıklama |
|---|---------|----------|
| 1 | **Güncel Fiyat** | Anlık fiyat, değişim ve hacim bilgisi |
| 2 | **Şirket Künyesi** | Şirketin kimlik ve temel bilgileri |
| 3 | **Cari Değerler** | Güncel finansal göstergeler |
| 4 | **Getiri Rakamları** | Günlük, haftalık, aylık ve yıl içi getiriler |
| 5 | **Dahil Olunan Endeksler** | Şirketin yer aldığı borsa endeksleri |
| 6 | **Çoklu Hisse Karşılaştırma** | Virgülle ayrılmış kodlarla toplu fiyat sorgulama |
| 7 | **CSV Dışa Aktarma** | Her sorgu sonrası verileri `.csv` olarak kaydetme |

---

## 🛠️ Kurulum

### Gereksinimler

- Python 3.8+
- `requests`
- `beautifulsoup4`

### Adımlar

```bash
# 1. Repoyu klonlayın
git clone https://github.com/KULLANICI_ADINIZ/isyatirim-hisse-takip.git
cd isyatirim-hisse-takip

# 2. Gerekli kütüphaneleri yükleyin
pip install requests beautifulsoup4

# 3. Programı çalıştırın
python isyat.py
```

---

## 💻 Kullanım

Program çalıştırıldığında bir menü görüntülenir:

```
Merhabalar, Is Yatirim otomasyon sistemine hosgeldiniz.

Lutfen yapmak istediginiz islemi seciniz:

[1] - Guncel Fiyat
[2] - Sirket Kunyesi
[3] - Cari Degerler
[4] - Getiri Rakamlari
[5] - Sirketin Dahil Oldugu Endeksler
[6] - Coklu Hisse Fiyat Karsilastirma
[7] - Cikis
```

### Örnek Kullanım

**Tek hisse fiyatı:**
```
Seciminiz: 1
Lutfen sirket kodunu giriniz: THYAO

── THYAO Guncel Fiyat Bilgileri ──
  Fiyat               : 285,50
  Degisim (%)         : +1,20
  Degisim (TL)        : +3,40
  Hacim (TL)          : 1.234.567.890
  Hacim (Adet)        : 4.321.000
```

**Çoklu hisse karşılaştırma:**
```
Seciminiz: 6
Kodlari giriniz: THYAO, ASELS, SISE
```

---

## 📁 Proje Yapısı

```
isyatirim-hisse-takip/
│
├── isyat.py        # Ana program dosyası
├── README.md       # Bu dosya
└── .gitignore      # Git dışında tutulacak dosyalar
```

---

## ⚠️ Yasal Uyarı

Bu proje yalnızca **eğitim ve kişisel kullanım** amaçlıdır. Veriler [isyatirim.com.tr](https://www.isyatirim.com.tr) adresinden çekilmektedir. Sitenin kullanım koşullarına uymak kullanıcının sorumluluğundadır. Bu araç herhangi bir yatırım tavsiyesi niteliği taşımaz.

---

## 🤝 Katkıda Bulunma

1. Bu repoyu fork'layın
2. Yeni bir dal oluşturun: `git checkout -b yeni-ozellik`
3. Değişikliklerinizi kaydedin: `git commit -m "Yeni özellik eklendi"`
4. Dalı gönderin: `git push origin yeni-ozellik`
5. Bir **Pull Request** açın

---

## 📄 Lisans

Bu proje [MIT Lisansı](LICENSE) ile lisanslanmıştır.
