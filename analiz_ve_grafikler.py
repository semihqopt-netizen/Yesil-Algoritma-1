import pandas as pd
import matplotlib.pyplot as plt

# 1. Hazırladığımız temiz gerçek veriyi oku
df = pd.read_csv("energuard_veri.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"])
df["saat"] = df["timestamp"].dt.hour

# 2. Temel İstatistikler ve Basit İsraf (Anomali) Kuralı
gece_df = df[(df["saat"] >= 22) | (df["saat"] <= 6)]
gece_ort = gece_df["consumption_kwh"].mean()
gece_esik = gece_ort + 2 * gece_df["consumption_kwh"].std()
anomali_sayisi = (gece_df["consumption_kwh"] > gece_esik).sum()

print("📊 --- ENERGUARD AI VERİ ANALİZİ ÖZETİ ---")
print(f"Toplam Saat: {len(df)}")
print(f"Ortalama Tüketim: {df['consumption_kwh'].mean():.2f} kWh")
print(f"Hafta İçi Ortalaması: {df[df['is_weekend']==0]['consumption_kwh'].mean():.2f} kWh")
print(f"Hafta Sonu Ortalaması: {df[df['is_weekend']==1]['consumption_kwh'].mean():.2f} kWh")
print(f"Gece (22:00-06:00) Ortalaması: {gece_ort:.2f} kWh | İsraf Eşiği: {gece_esik:.2f} kWh")
print(f"Tespit Edilen Gece İsrafı (Anomali) Saati: {anomali_sayisi}")

# 3. GRAFİK 1: Hafta İçi vs Hafta Sonu Saatlik Tüketim Profili
saatlik = df.groupby(["saat", "is_weekend"])["consumption_kwh"].mean().unstack()
plt.figure(figsize=(9, 4.5))
plt.plot(saatlik.index, saatlik[0], marker="o", label="Hafta İçi (Okul Açık)")
plt.plot(saatlik.index, saatlik[1], marker="s", linestyle="--", label="Hafta Sonu (Okul Kapalı)")
plt.title("ENERGUARD AI - Saatlik Ortalama Elektrik Tüketimi (kWh)")
plt.xlabel("Günün Saati (0-23)")
plt.ylabel("Ortalama Tüketim (kWh)")
plt.xticks(range(0, 24))
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig("grafik1_saatlik_profil.png", dpi=150)
plt.close()

# 4. GRAFİK 2: Sıcaklık - Tüketim İlişkisi
plt.figure(figsize=(9, 4.5))
plt.scatter(df["temperature"], df["consumption_kwh"], alpha=0.25, s=12, color="#1f77b4")
plt.title("ENERGUARD AI - Dış Ortam Sıcaklığı ve Elektrik Tüketimi İlişkisi")
plt.xlabel("Dış Ortam Sıcaklığı (°C)")
plt.ylabel("Elektrik Tüketimi (kWh)")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("grafik2_sicaklik_tuketim.png", dpi=150)
plt.close()

print("✅ grafik1_saatlik_profil.png ve grafik2_sicaklik_tuketim.png kaydedildi!")