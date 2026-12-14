# 📓 ENERGUARD AI — Kronolojik Ekip Prompt Book (Yapay Zekâ İş Akışı Günlüğü)

Bu belge, **ENERGUARD AI** projesinin geliştirme sürecinde 3 ekip üyesinin veri mühendisliği, bağlam duyarlı algoritma tasarımı, arayüz geliştirme ve sunum aşamalarında kullandığı en kritik yapay zekâ komutlarını (prompt) ve ekip doğrulamalarını kronolojik sırayla özetler.

---

## 🛠️ Aşama 1: Veri Mühendisliği, Keşifsel Analiz & Çoklu Bina Ölçekleme

### 1. Problem Tanımı ve Veri Seti Seçimi
* **Prompt Özeti:** *"COP31 iklim hedefleri doğrultusunda okul ve kamu binalarındaki enerji israfını tespit edecek bir proje için Kaggle'daki Building Data Genome Project 2 (BDG2) veri setinden hangi tabloları ve örneklem binaları birleştirmeliyiz?"*
* **Çıktı & Doğrulama:** Ham elektrik (`electricity_cleaned.csv`) ve hava durumu (`weather.csv`) tablolarının `timestamp` üzerinden birleştirilmesine karar verildi. En eksiksiz kayda sahip iki eğitim binası (`Panther_education_Misty` ve `Panther_education_Violet`) ekip tarafından seçilerek doğrulandı.

### 2. Veri Temizleme & Keşifsel Analiz Grafikleri (`energuard_veri.csv`)
* **Prompt Özeti:** *"Building Data Genome Project 2 veri setinden bir eğitim binasının saatlik elektrik tüketimi (`consumption_kwh`), dış hava sıcaklığı (`temperature`), hafta sonu (`is_weekend`) ve resmi tatil (`is_holiday`) bilgilerini içeren temiz bir CSV (`energuard_veri.csv`) oluştur. Ardından saatlik tüketim profilini ve sıcaklık-tüketim ilişkisini gösteren 2 adet analiz grafiği çiz."*
* **Çıktı & Doğrulama:** 5 sütunlu standart şema oluşturularak 1. okul için **14.287 saat** kesintisiz veri üretildi ve saatlik profil ile sıcaklık-tüketim korelasyon grafikleri (`grafik1_saatlik_profil.png`, `grafik2_sicaklik_tuketim.png`) doğrulandı.

### 3. Çoklu Bina Ölçekleme Doğrulaması (`energuard_veri_okul2.csv`)
* **Prompt Özeti:** *"Sistemin yalnızca tek bir binaya bağımlı olmadığını kanıtlamak için büyük ölçekli ikinci bir okul binasının (`Panther_education_Violet`) temizlenmiş CSV veri setini üret."*
* **Çıktı & Doğrulama:** Ortalama `149.50 kWh` tüketime sahip 2. okul verisi (**14.274 saat**) üretildi ve hafta sonu baz yük israfının burada da (`148.23 kWh`) sürdüğü kanıtlandı.

---

## 🧠 Aşama 2: Bağlam Duyarlı İsraf & Karar Algoritması Tasarımı

### 4. Bağlam Filtresi ve Gece Eşik Kurgusu
* **Prompt Özeti:** *"14.287 saatlik gerçek bina tüketim verisinde (sıcaklık, hafta sonu ve resmi tatil bilgisiyle birlikte) sabah 10:00 zirvesi ve gece 04:00–05:00 dibini incele; kör bir eşik değeri kullanma. 22:00–06:00 arası gece tüketiminde ortalamanın 2 standart sapma ($\mu + 2\sigma$) üzerini 'Kritik Gece İsrafı', resmi tatillerdeki yüksek tüketimi 'Tatil İsrafı' olarak işaretle. Ancak dış sıcaklık 10°C altındaysa veya 27°C üzerindeyse bunu 'Bağlamsal Artış (Zorunlu İklimlendirme Yükü)' olarak ayır ve yanlış alarm üretme. Her kayıt için 'Neden Böyle Oldu?' ve 'Önerilen Aksiyon' sütunları oluştur."*
* **Çıktı & Doğrulama:** Dış sıcaklık kaynaklı zorunlu iklimlendirme artışlarını gerçek israftan ayıran bağlam filtresi (134 doğal artış ayıklandı) ve açıklanabilir neden-aksiyon tabloları gerçek veri üzerinde doğrulandı.

### 5. Karar Zinciri, EWS Puanlama ve Etki Simülasyonu
* **Prompt Özeti:** *"Tespit edilen gerçek israf vakalarını EWS (33/100) puanı, aksiyon planı ve kWh, CO₂ (`0.44 kg/kWh`), ağaç eşdeğeri (`22 kg/yıl`) ile TL (`4.5 TL/kWh`) etkilerine bağlayan karar zincirini kur; kapalı saat tasarruf oranı ve bina sayısı değiştirildiğinde yıllık tasarruf potansiyelini simüle eden yapı tasarla."*
* **Çıktı & Doğrulama:** EWS risk puanlaması ve karbon/bütçe/ağaç eşdeğeri formülleri ulusal referans katsayılarıyla test edilerek doğrulandı.

---

## 🖥️ Aşama 3: Komuta Merkezi Arayüzü, Simülatör & Sunum Cilası

### 6. Streamlit Komuta Merkezi & Görsel Arayüz
* **Prompt Özeti:** *"ENERGUARD AI için koyu temalı (dark mode) bir Streamlit komuta merkezi arayüzü tasarla. Üstte 5 ana KPI kartı yer alsın: Enerji İsraf Puanı (EWS), Gece İsraf Eşiği, Yıllık Tasarruf Potansiyeli (kWh), Önlenebilir Karbon Salımı (kg CO₂ ve 22 kg/yıl bazlı yetişkin ağaç eşdeğeri) ve Yıllık Net Bütçe Kazancı (TL). Alt bölümde sekmeler halinde Risk Göstergesi (Gauge), Gerçek Tüketim Çizgi Grafiği, Haftalık Isı Haritası (Heatmap) ve indirilebilir CSV Eylem Raporu sun."*
* **Çıktı & Doğrulama:** 5 sekmeli etkileşimli komuta merkezi arayüzü (`app.py`) oluşturuldu ve teknik ekip CSV eylem raporu çıktısı doğrulandı.

### 7. Canlı Eylem Planı & Ölçekleme Simülatörü
* **Prompt Özeti:** *"Sol menüye (sidebar) 'Ne Yaparsak Tasarruf Ederiz?' başlığı altında seçilebilir önlemler (Gece aydınlatma kapatma +%8, İklimlendirme eko-modu +%10, Bekleme modu şalter kesimi +%5, Hareket sensörü +%4, Resmi tatil tam kapanma +%6) ekle. Seçilen önlemler tüm KPI kartlarını anlık güncellesin. Ayrıca 1 binadan 250 kamu binasına kadar ölçekleme yapılabilen ayrı bir simülatör sekmesi oluştur."*
* **Çıktı & Doğrulama:** Önlem seçimleri ve 1–250 bina ölçekleme simülasyonunun KPI metriklerini anlık ve tutarlı biçimde güncellediği test edildi.

### 8. Sıfır Bağımlılık (Pure Python), %100 Türkçe Cilası & Sunum Uyarlaması
* **Prompt Özeti:** *"Uygulamanın veri okuma ve istatistiksel hesaplama çekirdeğini sadeleştir; arayüzdeki 'Standby' ve 'What-If' dahil tüm İngilizce kelimeleri ('Bekleme Modu', 'Tasarruf Senaryosu') tamamen Türkçeye çevir ve her KPI kartının altına hesaplama formülünü açılır pencerede (`@st.dialog`) gösteren detay butonları ekle. Elde edilen gerçek metrikleri (57 kritik israf olayı, 134 ayıklanan kayıt, yıllık kWh/CO₂/TL potansiyeli) sunum slaytlarına sade ve kanıt odaklı biçimde yerleştir."*
* **Çıktı & Doğrulama:** Formül inceleme pencereleri (`@st.dialog`), %100 Türkçe arayüz metinleri ve kanıt odaklı sunum slaytları son kontrolle doğrulandı.
