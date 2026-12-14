import argparse
import pandas as pd
import numpy as np

def run_cli(csv_path, azaltma_yuzdesi, buildings):
    df = pd.read_csv(csv_path)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["saat"] = df["timestamp"].dt.hour

    gece_df = df[(df["saat"] >= 22) | (df["saat"] <= 6)].copy()
    gece_ort = gece_df["consumption_kwh"].mean()
    gece_esik = gece_ort + 2 * gece_df["consumption_kwh"].std()

    anomaliler = gece_df[gece_df["consumption_kwh"] > gece_esik][["timestamp", "consumption_kwh", "temperature"]].copy()
    anomaliler["sebep"] = anomaliler["temperature"].apply(
        lambda t: "Gece açık unutulan ısıtma/iklimlendirme" if t < 15 else "Gece açık unutulan aydınlatma/cihazlar"
    )

    kapali_saatler = df[(df["is_weekend"] == 1) | (df["saat"] >= 22) | (df["saat"] <= 6)]
    yillik_kapali_kwh = kapali_saatler["consumption_kwh"].mean() * (len(kapali_saatler) / len(df)) * 8760

    kurtarilan_kwh = yillik_kapali_kwh * (azaltma_yuzdesi / 100.0) * buildings
    kurtarilan_tl = kurtarilan_kwh * 4.5
    kurtarilan_co2 = kurtarilan_kwh * 0.44
    kurtarilan_agac = int(kurtarilan_co2 / 22)

    eep_pct = (yillik_kapali_kwh * 0.20) / max(df["consumption_kwh"].mean() * 8760, 1) * 100
    ews_score = int(np.clip((len(anomaliler) / max(len(gece_df), 1)) * 600 + eep_pct * 2.5, 0, 100))

    print("\n" + "=" * 62)
    print("⚡ ENERGUARD AI — CLI ENERJİ İSRAF & KARBON ANALİZ MOTORU")
    print("=" * 62)
    print(f"📂 Veri Seti           : {csv_path} ({len(df)} saatlik kayıt)")
    print(f"🚨 EWS Risk Skoru      : {ews_score} / 100")
    print(f"🌙 Gece İsraf Eşiği    : {gece_esik:.2f} kWh (Gece Ort: {gece_ort:.2f} kWh)")
    print(f"🔍 Tespit Edilen İsraf : {len(anomaliler)} adet kritik gece anomalisi")
    print("-" * 62)
    print("📋 'NEDEN BÖYLE OLDU?' ÖRNEK TESPİTLER (İLK 3):")
    for _, r in anomaliler.head(3).iterrows():
        print(f"  • [{r['timestamp']}] {r['consumption_kwh']:.2f} kWh ({r['temperature']}°C) -> {r['sebep']}")
    print("-" * 62)
    print(f"🎛️ WHAT-IF SİMÜLASYONU (%{azaltma_yuzdesi} Tasarruf x {buildings} Bina):")
    print(f"  • Kurtarılan Enerji  : {kurtarilan_kwh:,.1f} kWh/yıl")
    print(f"  • Maliyet Tasarrufu  : {kurtarilan_tl:,.0f} TL/yıl")
    print(f"  • Engellenen CO2     : {kurtarilan_co2:,.1f} kg CO2 (🌳 {kurtarilan_agac} yetişkin ağaç!)")
    print("=" * 62 + "\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ENERGUARD AI CLI Prototipi")
    parser.add_argument("--csv", default="energuard_veri.csv", help="CSV dosya yolu")
    parser.add_argument("--what-if", type=int, default=20, help="Tasarruf yüzdesi (varsayılan: 20)")
    parser.add_argument("--buildings", type=int, default=1, help="Bina sayısı (varsayılan: 1)")
    args = parser.parse_args()
    run_cli(args.csv, args.what_if, args.buildings)