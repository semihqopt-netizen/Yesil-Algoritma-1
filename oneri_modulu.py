# --- AKILLI AKSİYON & ÖNERİ MOTORU ---
st.subheader("🤖 Yapay Zekâ Destekli Akıllı Aksiyon Önerileri")

hafta_sonu_israf = waste_df[waste_df["Durum"].str.contains("Hafta Sonu")]["excess_kwh"].sum()
gece_israf = waste_df[waste_df["Durum"].str.contains("Gece")]["excess_kwh"].sum()
tatil_israf = waste_df[waste_df["Durum"].str.contains("Tatil")]["excess_kwh"].sum()

aksiyonlar = []
if hafta_sonu_israf >= gece_israf and hafta_sonu_israf > 0:
    aksiyonlar.append(f"**1. Hafta Sonu Otomasyonu (Öncelikli):** Hafta sonu toplam **{hafta_sonu_israf:,.0f} kWh** fazla tüketim tespit edildi. Cuma 18:00 – Pazartesi 07:00 arası iklimlendirme ve ortak alan hatlarına otomatik zamanlayıcı (timer) bağlanmalıdır.")
if gece_israf > 0:
    aksiyonlar.append(f"**2. Gece Baz Yük Kesintisi:** Mesai dışı gece saatlerinde **{gece_israf:,.0f} kWh** gereksiz çekiş var. Bilgisayar laboratuvarları, akıllı tahtalar ve koridor aydınlatmaları için 20:00 sonrası otomatik uyku/kesme protokolü uygulanmalıdır.")
if tatil_israf > 0:
    aksiyonlar.append(f"**3. Tatil Modu Entegrasyonu:** Resmi tatillerde **{tatil_israf:,.0f} kWh** israf oluştu. Okul takvimi enerji kontrol panosuna tanımlanmalıdır.")
if not aksiyonlar:
    aksiyonlar.append("**1. Koruyucu İzleme:** Bina tüketimi referans eğrisiyle uyumlu seyrediyor. Mevcut periyodik bakım ve termostat ayarları korunmalıdır.")

ozet_metin = (
    f"**Tespit Edilen İsraf Oranı (EEP): %{eep_pct:.1f}** | Yıllık Tahmini Kurtarılabilir Bütçe: **₺{financial_loss:,.0f}** ({avoidable_co2:,.0f} kg CO₂)\n\n"
    + "\n\n".join(aksiyonlar)
)

if ews_score >= 65:
    st.error("🚨 **KRİTİK MÜDAHALE PLANI**\n\n" + ozet_metin)
elif ews_score >= 35:
    st.warning("⚠️ **OPTİMİZASYON & TASARRUF PLANI**\n\n" + ozet_metin)
else:
    st.success("✅ **VERİMLİ İŞLETME & MİKRO İYİLEŞTİRME PLANI**\n\n" + ozet_metin)
