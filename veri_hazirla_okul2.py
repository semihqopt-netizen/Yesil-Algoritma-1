import pandas as pd

# 1. Ham verileri oku
elec = pd.read_csv("electricity_cleaned.csv")
weather = pd.read_csv("weather.csv")

# 2. İkinci en temiz okul binasını seç: Panther_education_Violet
bina_adi = "Panther_education_Violet"
df = elec[["timestamp", bina_adi]].copy()
df.columns = ["timestamp", "consumption_kwh"]

# 3. Panther kampüsünün hava durumu ile birleştir
panther_weather = weather[weather["site_id"] == "Panther"][["timestamp", "airTemperature"]].copy()
panther_weather.columns = ["timestamp", "temperature"]

df = pd.merge(df, panther_weather, on="timestamp", how="left")

# 4. Eksik verileri temizle ve ortak şemaya getir
df = df.dropna(subset=["consumption_kwh"]).copy()
df["temperature"] = df["temperature"].interpolate(method="linear").bfill().ffill()
df["timestamp"] = pd.to_datetime(df["timestamp"])
df["is_weekend"] = (df["timestamp"].dt.day_of_week >= 5).astype(int)
df["is_holiday"] = 0

# 5. Kaydet
df.to_csv("energuard_veri_okul2.csv", index=False)
print(f"✅ 2. OKUL VERİSİ HAZIR! ({bina_adi}) Toplam temiz saat: {len(df)}")
print(f"Ortalama Tüketim: {df['consumption_kwh'].mean():.2f} kWh")
print(f"Hafta İçi Ortalaması: {df[df['is_weekend']==0]['consumption_kwh'].mean():.2f} kWh")
print(f"Hafta Sonu Ortalaması: {df[df['is_weekend']==1]['consumption_kwh'].mean():.2f} kWh")