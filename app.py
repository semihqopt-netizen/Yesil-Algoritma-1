import csv
import statistics
from datetime import datetime
import streamlit as st
import plotly.graph_objects as go

st.set_page_config(
    page_title="ENERGUARD AI | Enerji Komuta Merkezi",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

CSS_STYLE = (
    "<style>"
    ".main { background-color: #0b0f19; }"
    ".kpi-card {"
    "  background: linear-gradient(135deg, #172035, #0f172a);"
    "  border: 1px solid rgba(56, 189, 248, 0.35);"
    "  padding: 18px 20px; border-radius: 14px;"
    "  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);"
    "  margin-bottom: 8px; min-height: 135px;"
    "}"
    ".kpi-title { color: #94a3b8; font-size: 0.95rem; font-weight: 600; margin-bottom: 6px; }"
    ".kpi-val { color: #f8fafc; font-size: 1.75rem; font-weight: 800; line-height: 1.2; margin-bottom: 8px; }"
    ".kpi-badge-green {"
    "  display: inline-block; background: rgba(16, 185, 129, 0.18);"
    "  color: #34d399; padding: 4px 10px; border-radius: 999px;"
    "  font-size: 0.82rem; font-weight: 600;"
    "}"
    ".kpi-badge-red {"
    "  display: inline-block; background: rgba(239, 68, 68, 0.18);"
    "  color: #f87171; padding: 4px 10px; border-radius: 999px;"
    "  font-size: 0.82rem; font-weight: 600;"
    "}"
    ".hero-banner {"
    "  background: linear-gradient(90deg, #0f172a, #1e293b, #064e3b);"
    "  border: 1px solid rgba(16, 185, 129, 0.35);"
    "  border-radius: 16px; padding: 22px 26px; margin-bottom: 20px;"
    "}"
    ".hero-title { font-size: 1.95rem; font-weight: 800; color: #38bdf8; margin: 0; }"
    ".hero-sub { color: #cbd5e1; font-size: 1.0rem; margin-top: 6px; margin-bottom: 0; }"
    ".badge-box {"
    "  background-color: rgba(16, 185, 129, 0.12);"
    "  border-left: 4px solid #10b981; padding: 12px 16px;"
    "  border-radius: 8px; color: #e2e8f0; margin-bottom: 16px;"
    "}"
    ".grade-card {"
    "  background: linear-gradient(135deg, #065f46, #047857);"
    "  border: 2px solid #34d399; border-radius: 14px;"
    "  padding: 16px; text-align: center; color: #ffffff; margin-bottom: 16px;"
    "}"
    ".sidebar-saving-box {"
    "  background: rgba(16, 185, 129, 0.14);"
    "  border: 1px solid rgba(52, 211, 153, 0.45);"
    "  border-radius: 10px; padding: 12px; margin-top: 10px;"
    "}"
    ".custom-table {"
    "  width: 100%; border-collapse: collapse; font-size: 0.9rem; color: #e2e8f0;"
    "}"
    ".custom-table th {"
    "  background-color: #1e293b; color: #38bdf8; text-align: left;"
    "  padding: 10px; border-bottom: 2px solid #334155;"
    "}"
    ".custom-table td {"
    "  padding: 9px 10px; border-bottom: 1px solid #1e293b;"
    "}"
    ".custom-table tr:hover { background-color: rgba(56, 189, 248, 0.08); }"
    "</style>"
)
st.markdown(CSS_STYLE, unsafe_allow_html=True)

HERO_HTML = (
    '<div class="hero-banner">'
    '<h1 class="hero-title">⚡ ENERGUARD AI — Akıllı Enerji & Karbon Komuta Merkezi</h1>'
    '<p class="hero-sub">COP31 Eylem Gündemi Uyumlu | Bağlam Duyarlı İsraf Tespiti ve Canlı Tasarruf Simülatörü</p>'
    '</div>'
)
st.markdown(HERO_HTML, unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## ⚡ ENERGUARD AI")
    st.caption("Akıllı Enerji İzleme & Karar Destek Sistemi")
    st.divider()

    st.header("💡 Ne Yaparsak Tasarruf Ederiz?")
    st.caption("Uygulanacak önlemleri seçerek anlık etkiyi görün:")

    act_light = st.checkbox("🌙 Gece Aydınlatma & Akıllı Tahta Kapatma (+%8)", value=True)
    act_hvac = st.checkbox("🌡️ Gece/Hafta Sonu İklimlendirme Eko-Modu (+%10)", value=True)
    act_standby = st.checkbox("🔌 Bilgisayar Lab. & Bekleme Modu Şalter Kesimi (+%5)", value=False)
    act_sensor = st.checkbox("🚶 Koridor Hareket Sensörü Dönüşümü (+%4)", value=False)
    act_holiday = st.checkbox("🏫 Resmi Tatil Tam Kapanma Protokolü (+%6)", value=False)

    secili_tasarruf_orani = (
        (8 if act_light else 0)
        + (10 if act_hvac else 0)
        + (5 if act_standby else 0)
        + (4 if act_sensor else 0)
        + (6 if act_holiday else 0)
    )
    aktif_onlem_sayisi = sum([act_light, act_hvac, act_standby, act_sensor, act_holiday])

    sidebar_metric_slot = st.empty()

    st.divider()
    st.subheader("🔧 Model & Katsayı Ayarları")
    std_carpan = st.slider("Gece İsraf Eşiği (Std. Sapma Çarpanı)", 1.0, 3.0, 2.0, 0.25)
    co2_factor = st.slider("Şebeke Karbon Faktörü (kg CO₂/kWh)", 0.30, 0.65, 0.44, 0.01)
    unit_price = st.number_input("Elektrik Birim Fiyatı (TL/kWh)", min_value=1.0, max_value=15.0, value=4.50, step=0.10)

@st.cache_data
def analyze_data_pure(filename, sigma_mult):
    with open(filename, "r", encoding="utf-8-sig") as f:
        raw_rows = list(csv.DictReader(f))

    gun_map = {0: "Pazartesi", 1: "Salı", 2: "Çarşamba", 3: "Perşembe", 4: "Cuma", 5: "Cumartesi", 6: "Pazar"}
    records = []
    for r in raw_rows:
        ts_str = r["timestamp"].strip()
        dt = datetime.fromisoformat(ts_str)
        kwh = float(r["consumption_kwh"])
        temp = float(r["temperature"])
        is_wknd = int(float(r.get("is_weekend", 1 if dt.weekday() >= 5 else 0)))
        is_hol = int(float(r.get("is_holiday", 0)))
        records.append({
            "timestamp": ts_str,
            "dt": dt,
            "saat": dt.hour,
            "gun": gun_map[dt.weekday()],
            "consumption_kwh": kwh,
            "temperature": temp,
            "is_weekend": is_wknd,
            "is_holiday": is_hol
        })

    records.sort(key=lambda x: x["dt"])

    gece_vals = [x["consumption_kwh"] for x in records if x["saat"] >= 22 or x["saat"] <= 6]
    gece_ort = statistics.mean(gece_vals) if gece_vals else 0.0
    gece_std = statistics.stdev(gece_vals) if len(gece_vals) > 1 else 0.0
    gece_esik = gece_ort + sigma_mult * gece_std

    grp_vals = {}
    for x in records:
        key = (x["saat"], x["is_weekend"])
        grp_vals.setdefault(key, []).append(x["consumption_kwh"])
    grp_med = {k: round(statistics.median(v), 2) for k, v in grp_vals.items()}

    all_kwh_sorted = sorted(x["consumption_kwh"] for x in records)
    q75 = all_kwh_sorted[int(0.75 * (len(all_kwh_sorted) - 1))] if all_kwh_sorted else 0.0

    for x in records:
        saat = x["saat"]
        kwh = x["consumption_kwh"]
        temp = x["temperature"]
        exp_kwh = grp_med[(saat, x["is_weekend"])]
        x["expected_kwh"] = exp_kwh
        is_night = (saat >= 22) or (saat <= 6)

        if is_night and kwh > gece_esik:
            sebep = "Gece açık unutulan ısıtma/iklimlendirme" if temp < 15 else "Gece açık unutulan aydınlatma/cihazlar"
            x["Durum"] = "🚨 Kritik İsraf (Gece)"
            x["Neden Böyle Oldu?"] = sebep
            x["Önerilen Aksiyon"] = "Otomatik zamanlayıcı / gece kontrolü ekle"
        elif x["is_holiday"] == 1 and kwh > q75:
            x["Durum"] = "🚨 Kritik İsraf (Tatil)"
            x["Neden Böyle Oldu?"] = "Resmi tatilde okul/bina kapalıyken yüksek baz yük!"
            x["Önerilen Aksiyon"] = "Tatil modu ana şalter kontrolü uygula"
        elif kwh > exp_kwh * 1.25:
            if temp < 10:
                x["Durum"] = "❄️ Bağlamsal Artış (İsraf Değil)"
                x["Neden Böyle Oldu?"] = f"Düşük dış sıcaklık ({temp:.1f}°C) zorunlu ısıtma yükü."
                x["Önerilen Aksiyon"] = "Müdahale gerekmiyor (İklim yükü)"
            elif temp > 27:
                x["Durum"] = "☀️ Bağlamsal Artış (İsraf Değil)"
                x["Neden Böyle Oldu?"] = f"Yüksek dış sıcaklık ({temp:.1f}°C) soğutma yükü."
                x["Önerilen Aksiyon"] = "Müdahale gerekmiyor (İklim yükü)"
            elif x["is_weekend"] == 1:
                x["Durum"] = "🔥 Yüksek İsraf (Hafta Sonu)"
                x["Neden Böyle Oldu?"] = "Hafta sonu mesai dışı normalin üzerinde tüketim."
                x["Önerilen Aksiyon"] = "Hafta sonu etkinlik takvimini doğrula"
            else:
                x["Durum"] = "✅ Normal Tüketim"
                x["Neden Böyle Oldu?"] = "Referans profil ve hava koşulları ile uyumlu."
                x["Önerilen Aksiyon"] = "Standart izlemeye devam et"
        else:
            x["Durum"] = "✅ Normal Tüketim"
            x["Neden Böyle Oldu?"] = "Referans profil ve hava koşulları ile uyumlu."
            x["Önerilen Aksiyon"] = "Standart izlemeye devam et"

    return records, gece_ort, gece_esik

records, gece_ort, gece_esik = analyze_data_pure("energuard_veri.csv", std_carpan)

waste_rows = [x for x in records if "İsraf (" in x["Durum"]]
context_rows = [x for x in records if "Bağlamsal Artış" in x["Durum"]]

kapali_rows = [x for x in records if x["is_weekend"] == 1 or x["saat"] >= 22 or x["saat"] <= 6]
oran = len(kapali_rows) / max(len(records), 1)
kapali_ort = statistics.mean([x["consumption_kwh"] for x in kapali_rows]) if kapali_rows else 0.0
yillik_kapali_kwh = kapali_ort * oran * 8760

aktif_oran_float = (secili_tasarruf_orani / 100.0) if secili_tasarruf_orani > 0 else 0.0
ref_kurtarilan_kwh = yillik_kapali_kwh * aktif_oran_float
ref_kurtarilan_tl = ref_kurtarilan_kwh * unit_price
ref_kurtarilan_co2 = ref_kurtarilan_kwh * co2_factor
ref_kurtarilan_agac = int(ref_kurtarilan_co2 / 22)

sidebar_metric_slot.markdown(
    f'<div class="sidebar-saving-box">'
    f'<div style="font-size:0.85rem; color:#94a3b8;">Seçili {aktif_onlem_sayisi} Eylem Planı Etkisi:</div>'
    f'<div style="font-size:1.25rem; font-weight:800; color:#34d399; margin:4px 0;">%{secili_tasarruf_orani} Kapalı Saat Tasarrufu</div>'
    f'<div style="font-size:0.9rem; color:#f8fafc;">⚡ <b>{ref_kurtarilan_kwh:,.0f} kWh</b> / yıl</div>'
    f'<div style="font-size:0.9rem; color:#f8fafc;">💰 <b>₺{ref_kurtarilan_tl:,.0f}</b> / yıl kazanç</div>'
    f'<div style="font-size:0.85rem; color:#cbd5e1;">🌱 <b>{ref_kurtarilan_co2:,.0f} kg CO₂</b> ({ref_kurtarilan_agac} ağaç)</div>'
    f'</div>',
    unsafe_allow_html=True
)

genel_ort = statistics.mean([x["consumption_kwh"] for x in records]) if records else 1.0
yillik_toplam = max(genel_ort * 8760, 1.0)
eep_pct = (ref_kurtarilan_kwh / yillik_toplam) * 100
gece_toplam = max(len([x for x in records if x["saat"] >= 22 or x["saat"] <= 6]), 1)
ews_raw = (len(waste_rows) / gece_toplam) * 600 + eep_pct * 2.5
ews_score = int(max(0, min(100, ews_raw)))

@st.dialog("🔍 Metrik Detay & Hesaplama İncelemesi", width="large")
def show_detail(baslik, ana_deger, alt_bilgi, aciklama, formul):
    st.markdown(f"## {baslik}")
    st.success(f"### {ana_deger}")
    st.info(f"**Özet Durum:** {alt_bilgi}")
    st.markdown(f"**Detaylı Açıklama:**\n{aciklama}")
    st.code(formul, language="text")

row1_c1, row1_c2, row1_c3 = st.columns(3)

with row1_c1:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-title">🚨 Enerji İsraf Puanı (EWS)</div>'
        f'<div class="kpi-val">{ews_score} / 100</div>'
        f'<span class="kpi-badge-red">↑ {len(waste_rows)} kritik mesai dışı israf</span></div>',
        unsafe_allow_html=True
    )
    if st.button("🔍 Büyüt & Detay Gör", key="btn_ews", use_container_width=True):
        show_detail(
            "🚨 Enerji İsraf Puanı (EWS)", f"{ews_score} / 100 Puan",
            f"Toplam {len(waste_rows)} adet kritik mesai dışı israf olayı tespit edildi.",
            "EWS skoru, binanın gece ve hafta sonu saatlerindeki anomali sıklığı ile tasarruf potansiyelini 0-100 ölçeğinde birleştirir.",
            f"EWS = (İsraf Sayısı / Gece Kayıtları) * 600 + (EEP % * 2.5) = {ews_score}/100"
        )

with row1_c2:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-title">🌙 Gece İsraf Eşiği (22:00–06:00)</div>'
        f'<div class="kpi-val">{gece_esik:.2f} kWh</div>'
        f'<span class="kpi-badge-green">Gece Ortalaması: {gece_ort:.2f} kWh</span></div>',
        unsafe_allow_html=True
    )
    if st.button("🔍 Büyüt & Detay Gör", key="btn_gece", use_container_width=True):
        show_detail(
            "🌙 Gece İsraf Eşiği", f"{gece_esik:.2f} kWh (Kritik Sınır)",
            f"Gece saatleri ortalama tüketimi: {gece_ort:.2f} kWh",
            "Okul/bina kapalıyken (22:00 - 06:00) gerçekleşen normal baz yükün 2 standart sapma üzeri otomatik israf kabul edilir.",
            f"Gece Eşiği = {gece_ort:.2f} + ({std_carpan} × Standart Sapma) = {gece_esik:.2f} kWh"
        )

with row1_c3:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-title">💡 Yıllık Tasarruf Potansiyeli</div>'
        f'<div class="kpi-val">{ref_kurtarilan_kwh:,.1f} kWh/yıl</div>'
        f'<span class="kpi-badge-green">↑ Seçili {aktif_onlem_sayisi} önlemle %{eep_pct:.1f} kazanç</span></div>',
        unsafe_allow_html=True
    )
    if st.button("🔍 Büyüt & Detay Gör", key="btn_eep", use_container_width=True):
        show_detail(
            "💡 Yıllık Enerji Tasarruf Potansiyeli (EEP)", f"{ref_kurtarilan_kwh:,.1f} kWh / Yıl",
            f"Toplam yıllık bina tüketiminde %{eep_pct:.1f} net verimlilik artışı.",
            "Sol menüden seçtiğiniz eylem planlarının kapalı saatler (gece/hafta sonu) tüketimine uygulanmasıyla kazanılan enerjidir.",
            f"Yıllık Kapalı Tüketim ({yillik_kapali_kwh:,.1f} kWh) × %{secili_tasarruf_orani} = {ref_kurtarilan_kwh:,.1f} kWh/yıl"
        )

st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
row2_c1, row2_c2 = st.columns(2)

with row2_c1:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-title">🌱 Yıllık Önlenebilir Karbon Salımı</div>'
        f'<div class="kpi-val">{ref_kurtarilan_co2:,.1f} kg CO₂ ({ref_kurtarilan_co2/1000:.2f} Ton)</div>'
        f'<span class="kpi-badge-green">🌳 {ref_kurtarilan_agac} yetişkin ağacın yıllık emilimine eşdeğer!</span></div>',
        unsafe_allow_html=True
    )
    if st.button("🔍 Büyüt & Detay Gör", key="btn_co2", use_container_width=True):
        show_detail(
            "🌱 Yıllık Önlenebilir Karbon Salımı",
            f"{ref_kurtarilan_co2:,.1f} kg CO₂ ({ref_kurtarilan_co2/1000:.2f} Ton CO₂)",
            f"Tam {ref_kurtarilan_agac} adet yetişkin ağacın 1 yılda atmosferden temizlediği karbona eşittir.",
            "Türkiye ulusal elektrik şebekesi emisyon faktörü (0.44 kg CO₂/kWh) baz alınarak hesaplanmıştır.",
            f"{ref_kurtarilan_kwh:,.1f} kWh × {co2_factor} kg CO₂/kWh = {ref_kurtarilan_co2:,.1f} kg CO₂"
        )

with row2_c2:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-title">💰 Yıllık Net Bütçe Kazancı</div>'
        f'<div class="kpi-val">₺{ref_kurtarilan_tl:,.0f} / Yıl</div>'
        f'<span class="kpi-badge-green">%{secili_tasarruf_orani} kapalı saat tasarruf senaryosu (Birim: {unit_price} TL/kWh)</span></div>',
        unsafe_allow_html=True
    )
    if st.button("🔍 Büyüt & Detay Gör", key="btn_tl", use_container_width=True):
        show_detail(
            "💰 Yıllık Net Bütçe Kazancı", f"₺{ref_kurtarilan_tl:,.0f} / Yıl",
            "Tek bir okul/kamu binasının yıllık elektrik faturasından doğrudan tasarruf edilen tutardır.",
            "Sol menüde işaretlenen tasarruf adımlarının uygulanmasıyla ek donanım maliyeti olmadan elde edilir.",
            f"{ref_kurtarilan_kwh:,.1f} kWh × {unit_price} TL/kWh = ₺{ref_kurtarilan_tl:,.0f}"
        )

st.markdown("<br>", unsafe_allow_html=True)

if ews_score <= 20:
    karne_notu, karne_yorum = "A+ (Yeşil Öncü Bina)", "Mükemmel enerji disiplini! Eko-kulüp liderlik rozeti aktif."
elif ews_score <= 35:
    karne_notu, karne_yorum = "B (İyi / Geliştirilebilir)", "Genel profil dengeli; gece kaçakları kapatılırsa A+ olabilir."
elif ews_score <= 60:
    karne_notu, karne_yorum = "C (Orta İsraf Riski)", "Mesai dışı baz yük yüksek; zamanlayıcı optimizasyonu önerilir."
else:
    karne_notu, karne_yorum = "D (Yüksek İsraf Alarmı)", "Kritik düzeyde gereksiz tüketim! Teknik müdahale şart."

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📡 Canlı Komuta & İsraf Risk Göstergesi",
    "🧠 Bağlam Filtresi & Eylem Raporu",
    "🎛️ Tasarruf Senaryosu & Ölçekleme Simülatörü",
    "📊 Isı Haritası & Veri Analizi",
    "📚 Veri Kaynağı & Bilimsel Metodoloji"
])

with tab1:
    left_col, right_col = st.columns([1, 2.2])
    with left_col:
        st.markdown(
            f'<div class="grade-card"><div style="font-size:0.85rem; opacity:0.9;">🏆 EKO-KULÜP & BİNA VERİMLİLİK KARNESİ</div>'
            f'<div style="font-size:1.6rem; font-weight:800; margin:4px 0;">{karne_notu}</div>'
            f'<div style="font-size:0.85rem;">{karne_yorum}</div></div>',
            unsafe_allow_html=True
        )
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta", value=ews_score, domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Enerji İsraf Risk Puanı (EWS)", 'font': {'size': 16, 'color': '#cbd5e1'}},
            delta={'reference': 40, 'increasing': {'color': "#ef4444"}, 'decreasing': {'color': "#10b981"}},
            gauge={
                'axis': {'range': [0, 100], 'tickcolor': "#94a3b8"},
                'bar': {'color': "#38bdf8"}, 'bgcolor': "#1e293b",
                'steps': [
                    {'range': [0, 35], 'color': "rgba(16, 185, 129, 0.35)"},
                    {'range': [35, 65], 'color': "rgba(245, 158, 11, 0.35)"},
                    {'range': [65, 100], 'color': "rgba(239, 68, 68, 0.45)"}
                ],
                'threshold': {'line': {'color': "#ef4444", 'width': 4}, 'thickness': 0.75, 'value': ews_score}
            }
        ))
        fig_gauge.update_layout(height=280, margin=dict(l=20, r=20, t=40, b=10), paper_bgcolor="rgba(0,0,0,0)", font={'color': "#f8fafc"})
        st.plotly_chart(fig_gauge, use_container_width=True)

    with right_col:
        st.subheader("📈 Gerçek Tüketim ve Gece İsraf Eşiği (22:00 - 06:00)")
        sample_slice = records[-168:]
        fig_line = go.Figure()
        fig_line.add_trace(go.Scatter(
            x=[x["timestamp"] for x in sample_slice],
            y=[x["consumption_kwh"] for x in sample_slice],
            mode="lines", name="Gerçekleşen Tüketim (kWh)", line=dict(color="#38bdf8", width=2.5)
        ))
        fig_line.add_hline(y=gece_esik, line_dash="dash", line_color="#f59e0b", annotation_text=f"Gece İsraf Eşiği ({gece_esik:.2f} kWh)")
        anomalies = [x for x in sample_slice if "İsraf (" in x["Durum"]]
        fig_line.add_trace(go.Scatter(
            x=[x["timestamp"] for x in anomalies],
            y=[x["consumption_kwh"] for x in anomalies],
            mode="markers", name="Tespit Edilen İsraf Noktası", marker=dict(color="#ef4444", size=10, symbol="diamond")
        ))
        fig_line.update_layout(
            height=290, margin=dict(l=10, r=10, t=20, b=10),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(15, 23, 42, 0.6)",
            font={'color': "#e2e8f0"}, legend=dict(orientation="h", y=1.12),
            xaxis_title="Tarih ve Saat", yaxis_title="Tüketim (kWh)"
        )
        st.plotly_chart(fig_line, use_container_width=True)

        st.subheader("⏰ Hafta İçi ve Hafta Sonu Saatlik Ortalama (kWh)")
        saatler = list(range(24))
        hi_vals, hs_vals = [], []
        for s in saatler:
            v0 = [x["consumption_kwh"] for x in records if x["saat"] == s and x["is_weekend"] == 0]
            v1 = [x["consumption_kwh"] for x in records if x["saat"] == s and x["is_weekend"] == 1]
            hi_vals.append(round(statistics.mean(v0), 2) if v0 else 0.0)
            hs_vals.append(round(statistics.mean(v1), 2) if v1 else 0.0)

        fig_bar = go.Figure(data=[
            go.Bar(name="Hafta İçi", x=saatler, y=hi_vals, marker_color="#38bdf8"),
            go.Bar(name="Hafta Sonu", x=saatler, y=hs_vals, marker_color="#10b981")
        ])
        fig_bar.update_layout(
            barmode="group", height=240, margin=dict(l=10, r=10, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(15, 23, 42, 0.6)",
            font={'color': "#e2e8f0"}, xaxis_title="Günün Saati (00:00 - 23:00)",
            yaxis_title="Ortalama Tüketim (kWh)", legend=dict(orientation="h", y=1.15)
        )
        st.plotly_chart(fig_bar, use_container_width=True)

with tab2:
    st.markdown(
        f'<div class="badge-box"><strong>🛡️ Bağlam Filtresi Aktif:</strong> Toplam <b>{len(records):,}</b> saatlik kayıttan '
        f'<b>{len(context_rows):,}</b> adedi hava sıcaklığı kaynaklı normal artış olarak ayıklandı. '
        f'Müdahale gerektiren <b>{len(waste_rows):,}</b> adet gerçek israf olayı listeleniyor.</div>',
        unsafe_allow_html=True
    )
    col_f, col_dl = st.columns([2.5, 1])
    with col_f:
        secim = st.radio(
            "Görüntülenecek Kayıt Türü:",
            ["🚨 Sadece Gerçek İsraf Vakaları", "❄️☀️ Bağlamsal Artışlar (İsraf Değil)", "📋 Tüm Kayıtlar"],
            horizontal=True
        )
    with col_dl:
        csv_lines = ["Tarih_Saat,Gercek_Tuketim_kWh,Dis_Sicaklik_C,Durum,Neden_Boyle_Oldu,Onerilen_Aksiyon"]
        for r in waste_rows:
            csv_lines.append(f"{r['timestamp']},{r['consumption_kwh']},{r['temperature']},\"{r['Durum']}\",\"{r['Neden Böyle Oldu?']}\",\"{r['Önerilen Aksiyon']}\"")
        csv_bytes = "\n".join(csv_lines).encode("utf-8-sig")
        st.download_button(
            label="📥 Teknik Ekip Eylem Raporu İndir (CSV)",
            data=csv_bytes, file_name="energuard_israf_eylem_raporu.csv",
            mime="text/csv", use_container_width=True
        )

    view_rows = waste_rows if "Gerçek İsraf" in secim else (context_rows if "Bağlamsal" in secim else records)
    html_rows = []
    for r in view_rows[:50]:
        html_rows.append(
            f"<tr>"
            f"<td>{r['timestamp']}</td>"
            f"<td><b>{r['consumption_kwh']:.2f}</b></td>"
            f"<td>{r['expected_kwh']:.2f}</td>"
            f"<td>{r['temperature']:.1f}°C</td>"
            f"<td>{r['Durum']}</td>"
            f"<td>{r['Neden Böyle Oldu?']}</td>"
            f"<td>{r['Önerilen Aksiyon']}</td>"
            f"</tr>"
        )
    table_html = (
        '<div style="max-height: 420px; overflow-y: auto; border: 1px solid #334155; border-radius: 10px;">'
        '<table class="custom-table">'
        '<thead><tr>'
        '<th>Tarih ve Saat</th><th>Gerçek (kWh)</th><th>Beklenen (kWh)</th>'
        '<th>Sıcaklık</th><th>Durum</th><th>Neden Böyle Oldu?</th><th>Önerilen Aksiyon</th>'
        '</tr></thead>'
        f'<tbody>{"".join(html_rows)}</tbody>'
        '</table></div>'
    )
    st.markdown(table_html, unsafe_allow_html=True)

with tab3:
    st.subheader("🎛️ Karar Destek ve Şehir/Kampüs Ölçekleme Simülatörü")
    st.markdown("Sol menüde seçtiğiniz tasarruf önlemlerini veya özel tasarruf oranını seçerek ilçe/şehir genelindeki yıllık etkiyi görün:")
    s_col1, s_col2 = st.columns(2)
    with s_col1:
        default_pct = max(5, min(80, secili_tasarruf_orani if secili_tasarruf_orani > 0 else 20))
        azaltma_yuzdesi = st.slider("🌙 Kapalı Saatlerde Tasarruf Oranı (%)", 5, 80, default_pct, 1)
    with s_col2:
        bina_sayisi = st.slider("🏫 Ölçekleme: Uygulanan Okul / Kamu Binası Sayısı", 1, 250, 1, 1)

    sim_kwh = yillik_kapali_kwh * (azaltma_yuzdesi / 100.0) * bina_sayisi
    sim_tl = sim_kwh * unit_price
    sim_co2 = sim_kwh * co2_factor
    sim_agac = int(sim_co2 / 22)

    st.divider()
    r1, r2, r3, r4 = st.columns(4)
    r1.metric("⚡ Yıllık Kurtarılan Enerji", f"{sim_kwh:,.1f} kWh", f"%{azaltma_yuzdesi} senaryosu x {bina_sayisi} bina")
    r2.metric("💰 Yıllık Maliyet Tasarrufu", f"₺{sim_tl:,.0f}", f"Birim Fiyat: {unit_price} TL/kWh")
    r3.metric("🌍 Engellenen Karbon Salımı", f"{sim_co2:,.1f} kg CO₂", f"{sim_co2/1000:.2f} Ton CO₂")
    r4.metric("🌳 Eşdeğer Yetişkin Ağaç", f"{sim_agac:,} Ağaç", "Yıllık 22 kg CO₂/ağaç")

with tab4:
    st.subheader("🔥 Haftanın Günleri ve Saatlerine Göre Tüketim Isı Haritası")
    gun_sirasi = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
    z_matrix = []
    for g in gun_sirasi:
        row_vals = []
        for s in range(24):
            vals = [x["consumption_kwh"] for x in records if x["gun"] == g and x["saat"] == s]
            row_vals.append(round(statistics.mean(vals), 2) if vals else 0.0)
        z_matrix.append(row_vals)

    fig_heat = go.Figure(data=go.Heatmap(
        z=z_matrix, x=list(range(24)), y=gun_sirasi,
        colorscale="Turbo", colorbar=dict(title="Ortalama kWh")
    ))
    fig_heat.update_layout(
        height=340, margin=dict(l=10, r=10, t=20, b=10),
        paper_bgcolor="rgba(0,0,0,0)", font={'color': "#e2e8f0"},
        xaxis_title="Günün Saati (00:00 - 23:00)", yaxis_title="Haftanın Günü"
    )
    st.plotly_chart(fig_heat, use_container_width=True)

    st.divider()
    st.subheader("📊 Veri Katmanı Keşifsel Analiz Çıktıları")
    g1, g2 = st.columns(2)
    with g1:
        st.image("grafik1_saatlik_profil.png", caption="Grafik 1: Saatlik Tüketim Profili", use_container_width=True)
    with g2:
        st.image("grafik2_sicaklik_tuketim.png", caption="Grafik 2: Sıcaklık - Tüketim Korelasyonu", use_container_width=True)

with tab5:
    st.subheader("📚 Veri Kaynağı, Hesaplama Formülleri ve Bilimsel Referanslar")
    st.markdown(f"**1. Gerçek Veri Seti Kaynağı (Building Data Genome Project 2):** Sistemde kullanılan **{len(records):,} saatlik** gerçek enerji ve meteoroloji kaydı, uluslararası açık bilim veri havuzu olan BDG2 eğitim/kamu binası sayaç verilerinden ayıklanarak temizlenmiştir.")
    st.markdown("- **Zaman Damgası:** Saatlik ölçüm periyodu (2016–2017).")
    st.markdown("- **Tüketim:** Binanın saatlik gerçek elektrik tüketimi (kWh).")
    st.markdown("- **Dış Sıcaklık:** Eş zamanlı yerel meteoroloji istasyonu sıcaklığı (°C).")
    st.markdown("- **Takvim Bağlamı:** Hafta sonu ve resmi tatil etiketleri.")
    st.divider()
    st.markdown("**2. İstatistiksel Anomali ve Bağlam Filtresi Metodolojisi:**")
    st.markdown(f"- **Gece İsraf Eşiği ({gece_esik:.2f} kWh):** Okulun kapalı olduğu 22:00–06:00 saatleri arasındaki ortalama tüketimin ({gece_ort:.2f} kWh) **2 standart sapma (μ + 2σ)** üzeri istatistiksel anomali olarak tanımlanır.")
    st.markdown("- **Bağlam Filtresi:** Dış sıcaklığın 10°C altı veya 27°C üstü olduğu saatlerdeki tüketim artışları *Zorunlu İklimlendirme Yükü* olarak etiketlenir ve yanlış alarm üretmesi engellenir.")
    st.divider()
    st.markdown("**3. Karbon, Maliyet ve Ağaç Eşdeğeri Referans Katsayıları:**")
    st.markdown(f"- **Şebeke Emisyon Faktörü ({co2_factor} kg CO₂/kWh):** T.C. Enerji ve Tabii Kaynaklar Bakanlığı Türkiye Ulusal Elektrik Şebekesi Emisyon Faktörü referans değeri.")
    st.markdown(f"- **Elektrik Birim Fiyatı ({unit_price} TL/kWh):** Kamu/ticarethane ortalama elektrik tarifesi baz alınmıştır.")
    st.markdown("- **Yetişkin Ağaç Eşdeğeri (22 kg CO₂/yıl):** Avrupa Çevre Ajansı (EEA) verilerine göre olgun bir ağacın yıllık ortalama karbon tutma kapasitesi (~21–22 kg CO₂/yıl).")