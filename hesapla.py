import pandas as pd

def ozet_ve_simulasyon(azaltma_yuzdesi=20):
    df = pd.read_csv("energuard_veri.csv")
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["saat"] = df["timestamp"].dt.hour

    # 1. Gece (22:00-06:00) ve Hafta Sonu Analizi
    gece_df = df[(df["saat"] >= 22) | (df["saat"] <= 6)].copy()
    gece_ort = gece_df["consumption_kwh"].mean()
    gece_esik = gece_ort + 2 * gece_df["consumption_kwh"].std()

    # 2. Tespit Edilen Gece İsrafları (Anomaliler)
    anomaliler = gece_df[gece_df["consumption_kwh"] > gece_esik][
        ["timestamp", "consumption_kwh", "temperature"]
    ].copy()
    anomaliler["sebep"] = anomaliler["temperature"].apply(
        lambda t: "Gece açık unutulan ısıtma/iklimlendirme" if t < 15 else "Gece açık unutulan aydınlatma/cihazlar"
    )

    # 3. What-If Tasarruf Simülasyonu (Okul kapalıyken: gece + hafta sonu tüketimi)
    kapali_saatler = df[(df["is_weekend"] == 1) | (df["saat"] >= 22) | (df["saat"] <= 6)]
    yillik_kapali_kwh = kapali_saatler["consumption_kwh"].mean() * (len(kapali_saatler) / len(df)) * 8760

    kurtarilan_kwh = yillik_kapali_kwh * (azaltma_yuzdesi / 100)
    kurtarilan_tl = kurtarilan_kwh * 4.5      # 1 kWh ≈ 4.5 TL varsayımı
    kurtarilan_co2 = kurtarilan_kwh * 0.44    # 1 kWh ≈ 0.44 kg CO2
    kurtarilan_agac = int(kurtarilan_co2 / 22) # 1 yetişkin ağaç yılda ≈ 22 kg CO2 emer

    return {
        "toplam_saat": len(df),
        "hafta_ici_ort": round(df[df["is_weekend"] == 0]["consumption_kwh"].mean(), 2),
        "hafta_sonu_ort": round(df[df["is_weekend"] == 1]["consumption_kwh"].mean(), 2),
        "anomali_sayisi": len(anomaliler),
        "anomaliler_tablosu": anomaliler,
        "kurtarilan_kwh": round(kurtarilan_kwh, 1),
        "kurtarilan_tl": round(kurtarilan_tl, 0),
        "kurtarilan_co2": round(kurtarilan_co2, 1),
        "kurtarilan_agac": kurtarilan_agac
    }

# Kodu test edelim (%20 tasarruf senaryosu ile)
sonuc = ozet_ve_simulasyon(azaltma_yuzdesi=20)
print("✅ HESAPLAMA MOTORU ÇALIŞTI!")
print(f"Yıllık Kurtarılan Enerji (%20 senaryosu): {sonuc['kurtarilan_kwh']} kWh")
print(f"Yıllık Maliyet Tasarrufu: {sonuc['kurtarilan_tl']} TL")
print(f"Engellenen CO2: {sonuc['kurtarilan_co2']} kg ({sonuc['kurtarilan_agac']} yetişkin ağaç!)")
print("\n🚨 Tespit Edilen Gece İsrafları (İlk 5):")
print(sonuc["anomaliler_tablosu"].head(5))