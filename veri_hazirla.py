import pandas as pd

# 1. Dosyaları oku
elec = pd.read_csv("electricity_cleaned.csv")
weather = pd.read_csv("weather.csv")

# 2. Okul binamızı seç ve zaman sütununu düzenle
df_elec = elec[["timestamp", "Panther_education_Misty"]].copy()
df_elec.columns = ["timestamp", "consumption_kwh"]
df_elec["timestamp"] = pd.to_datetime(df_elec["timestamp"])

# 3. Panther bölgesinin hava durumu (sıcaklık) verisini al
df_weather = weather[weather["site_id"] == "Panther"][["timestamp", "airTemperature"]].copy()
df_weather.columns = ["timestamp", "temperature"]
df_weather["timestamp"] = pd.to_datetime(df_weather["timestamp"])

# 4. İki tabloyu saate göre birleştir ve boşlukları temizle
df = pd.merge(df_elec, df_weather, on="timestamp", how="left")
df = df.dropna(subset=["consumption_kwh"]).copy()  # Elektrik verisi boş olan dönemleri çıkar
df["temperature"] = df["temperature"].interpolate().bfill().ffill()  # Eksik sıcaklıkları tamamla

# 5. Hafta sonu ve tatil sütunlarını ekle (0 veya 1)
df["is_weekend"] = (df["timestamp"].dt.weekday >= 5).astype(int)
df["is_holiday"] = 0  # İstenirse özel okul tatilleri 1 yapılabilir

# 6. Standart şema sırasıyla kaydet
df["timestamp"] = df["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
df = df[["timestamp", "consumption_kwh", "temperature", "is_weekend", "is_holiday"]]
df.to_csv("energuard_veri.csv", index=False)

print("✅ GERÇEK VERİ HAZIR! Toplam temiz saat:", len(df))
print(df.head(5))