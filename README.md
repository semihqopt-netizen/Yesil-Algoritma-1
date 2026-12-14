# ⚡ ENERGUARD AI — Bağlam Duyarlı Akıllı Enerji & Karbon Komuta Merkezi

**ENERGUARD AI**, COP31 iklim eylem hedefleri doğrultusunda okul ve kamu binalarındaki görünmez mesai dışı enerji israfını tespit eden, dış hava sıcaklığı ve takvim verileriyle yanlış alarmları ayıklayan ve yöneticilere somut aksiyon planları sunan veri odaklı bir karar destek sistemidir.

---

## 🎯 Problem Tanımı ve Çözüm Yaklaşımı

Okul ve kamu binalarında elektrik tüketimi yalnızca ders veya mesai saatlerinde gerçekleşmez; gece saatlerinde (22:00–06:00), hafta sonlarında ve resmi tatillerde açık unutulan aydınlatmalar, iklimlendirme üniteleri ve bekleme (standby) yükleri ciddi enerji israfına ve karbon salımına yol açar.

Klasik eşik tabanlı izleme sistemleri soğuk kış veya sıcak yaz günlerindeki zorunlu iklimlendirme artışlarını "israf" sanarak yanlış alarm üretir. **ENERGUARD AI** ise tüketimi **dış hava sıcaklığı (`temperature`)** ve **takvim bağlamı (`is_weekend`, `is_holiday`)** ile birlikte değerlendirerek gerçek enerji kaçaklarını nokta atışıyla tespit eder.

---

## 📊 Veri Kaynağı ve Örneklem Doğrulaması

Sistemde açık bilim veri havuzu **Building Data Genome Project 2 (BDG2)** kapsamında yer alan gerçek eğitim binası saatlik sayaç ve meteoroloji verileri kullanılmıştır:

* **1. Eğitim Binası (`energuard_veri.csv` — `Panther_education_Misty`):** 14.287 saatlik kesintisiz tüketim ve sıcaklık kaydı. Hafta içi ortalama **33.43 kWh** iken hafta sonu ortalamasının **33.55 kWh** seyrettiği ve **57 kritik mesai dışı israf** vakası oluştuğu tespit edilmiştir.
* **2. Eğitim Binası Ölçekleme Testi (`energuard_veri_okul2.csv` — `Panther_education_Violet`):** 14.274 saatlik büyük ölçekli bina kaydı. Ortalama **149.50 kWh** tüketim profilinde hafta sonu baz yükünün **148.23 kWh** seviyesinde kalarak sorunun farklı bina ölçeklerinde de geçerli olduğu kanıtlanmıştır.

---

## 🧠 Metodoloji ve Hesaplama Kriterleri

1. **İstatistiksel Gece İsraf Eşiği ($\mu + 2\sigma$):** Binanın kapalı olduğu 22:00–06:00 saatleri arasındaki normal baz yük ortalamasının 2 standart sapma üzeri kritik gece israfı olarak işaretlenir.
2. **Bağlam Filtresi (Context Filter):** Dış sıcaklığın **10°C'nin altında** veya **27°C'nin üzerinde** olduğu saatlerdeki artışlar *"Bağlamsal Artış (Zorunlu İklimlendirme Yükü)"* olarak etiketlenir ve yanlış alarm üretmesi engellenir.
3. **Enerji İsraf Puanı (EWS — 0/100):** Gece/hafta sonu anomali sıklığı ile yıllık tasarruf potansiyelini birleştirerek binaya **A+ ile D** arasında verimlilik karnesi ve otomatik müdahale planı üretir.
4. **Çevresel ve Ekonomik Etki Katsayıları:**
   * **Şebeke Emisyon Faktörü:** `0.44 kg CO₂ / kWh` (T.C. Enerji ve Tabii Kaynaklar Bakanlığı ulusal referans değeri)
   * **Yetişkin Ağaç Eşdeğeri:** `22 kg CO₂ / yıl` (Avrupa Çevre Ajansı referansı)
   * **Elektrik Birim Fiyatı:** `4.50 TL / kWh` (Arayüz üzerinden canlı değiştirilebilir)

---

## 🖥️ Arayüz Özellikleri (`app.py`)

* **Üst Komuta Paneli (5 Ana KPI Kartı):** EWS İsraf Puanı, Gece İsraf Eşiği, Yıllık Tasarruf Potansiyeli (kWh), Önlenebilir Karbon Salımı (kg CO₂ & Ağaç Eşdeğeri) ve Yıllık Net Bütçe Kazancı (TL) — her kartta formül inceleme penceresi (`@st.dialog`).
* **Yapay Zekâ Destekli Akıllı Aksiyon Önerileri:** Gece, hafta sonu ve tatil israf dağılımına göre otomatik önceliklendirilmiş teknik müdahale planı.
* **5 Etkileşimli Analiz Sekmesi:**
  1. *Canlı Komuta & İsraf Risk Göstergesi* (Eko-Kulüp Karnesi, Gauge Göstergesi, Saatlik Profil)
  2. *Bağlam Filtresi & Eylem Raporu* (Neden-Aksiyon tablosu ve tek tıkla indirilebilir CSV raporu)
  3. *Senaryo & Ölçekleme Simülatörü* (Tasarruf oranı ve 1–250 okul/kamu binası ölçekleme hesabı)
  4. *Isı Haritası & Veri Analizi* (Gün-saat tüketim yoğunluğu ve keşifsel analiz grafikleri)
  5. *Veri Kaynağı & Bilimsel Metodoloji*

---

## 📂 Proje Dosya Yapısı

```text
├── app.py                        # Streamlit karar destek ve komuta merkezi arayüzü
├── energuard_veri.csv            # 1. eğitim binası temizlenmiş saatlik veri seti (14.287 satır)
├── energuard_veri_okul2.csv      # 2. eğitim binası ölçekleme veri seti (14.274 satır)
├── grafik1_saatlik_profil.png    # Hafta içi / hafta sonu saatlik tüketim profili grafiği
├── grafik2_sicaklik_tuketim.png  # Dış sıcaklık - elektrik tüketimi korelasyon grafiği
├── PROMPT_BOOK.md                # 3 ekip üyesinin kronolojik yapay zekâ iş akışı günlüğü
└── README.md                     # Proje dokümantasyonu ve kullanım kılavuzu
