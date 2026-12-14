import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# --- SAYFA YAPILANDIRMASI ---
st.set_page_config(
    page_title="ENERGUARD AI | Akıllı Enerji & Karbon Komuta Merkezi",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- ULTRA DELUXE ÖZEL CSS (GLASSMORPHISM & NEON VURGULAR) ---
st.markdown("""
<style>
    .main {
        background-color: #0b0f19;
    }
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, rgba(23, 32, 53, 0.9), rgba(15, 23, 42, 0.95));
        border: 1px solid rgba(56, 189, 248, 0.25);
        padding: 18px 20px;
        border-radius: 14px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
    }
    div[data-testid="stMetricLabel"] {
        color: #94a3b8 !important;
        font-size: 0.95rem !important;
        font-weight: 600 !important;
    }
    div[data-testid="stMetricValue"] {
        color: #f8fafc !important;
        font-size: 1.9rem !important;
        font-weight: 800 !important;
    }
    .hero-banner {
        background: linear-gradient(90deg, #0f172a 0%, #1e293b 50%, #064e3b 100%);
        border: 1px solid rgba(16, 185, 129, 0.35);
        border-radius: 16px;
        padding: 24px 28px;
        margin-bottom: 22px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.4);
    }
    .hero-title {
        font-size: 2.1rem;
        font-weight: 800;
        background: -webkit-linear-gradient(45deg, #38bdf8, #34d399);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }
    .hero-sub {
        color: #cbd5e1;
        font-size: 1.02rem;
        margin-top: 6px;
        margin-bottom: 0;
    }
    .badge-box {
        background-color: rgba(16, 185, 129, 0.12);
        border-left: 4px solid #10b981;
        padding: 12px 16px;
        border-radius: 8px;
        color: #e2e8f0;
        margin-bottom: 16px;
    }
</style>
""", unsafe_allow_html=True)

# --- HERO BANNER ---
st.markdown("""
<div class="hero-banner">
    <h1 class="hero-title">⚡ ENERGUARD AI — Yapay Zekâ Destekli Enerji & Karbon Komuta Merkezi</h1>
    <p class="hero-sub">
        COP31 Eylem Gündemi Uyumlu | Bağlam Duyarlı Anomali Tespiti, EWS Risk Skorlaması ve Canlı What-If Tasarruf Simülatörü
    </p>
</div>
""", unsafe_allow_html=True)

# --- YAN MENÜ ---
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/lightning-bolt.png", width=64)
    st.header("🎛️ Kontrol & Veri Paneli")
    uploaded_file = st.file_uploader("📂 Yeni Veri Seti Yükle (CSV)", type=["csv"])
    
    st.divider()
    st.subheader("🔧 Algoritma Hassasiyeti")
    anomaly_threshold = st.slider("İsraf Eşik Çarpanı (Baseline Üstü %)", 10, 50, 20, 5)
    co2_factor = st.slider("Şebeke CO₂ Faktörü (kg CO₂/kWh)", 0.30, 0.65, 0.44, 0.01)
    unit_price = st.number_input("Elektrik Birim Fiyatı (TL/kWh)", min_value=1.0, max_value=15.0, value=4.80, step=0.10)

# --- VERİ YÜKLEME VE DÜZELTİLMİŞ BASELINE ALGORİTMASI ---
@st.cache_data
def load_and_process(file_source, threshold_pct):
    df = pd.read_csv(file_source)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("timestamp").reset_index(drop=True)
    df["hour"] = df["timestamp"].dt.hour
    df["day_name"] = df["timestamp"].dt.day_name()

    # Gerçekçi beklenen tüketim: Saatlik ve hafta sonu durumuna göre %35'lik alt çeyrek (verimli referans)
    baseline = df.groupby(["hour", "is_weekend"])["consumption_kwh"].transform(lambda x: x.quantile(0.35))
    
    # Dış sıcaklık iklimlendirme yükü düzeltmesi
    temp_load = np.where(df["temperature"] < 12, (12 - df["temperature"]) * 0.12, 0) + \
                np.where(df["temperature"] > 25, (df["temperature"] - 25) * 0.15, 0)
    
    df["expected_kwh"] = (baseline + temp_load).round(2)
    df["excess_kwh"] = (df["consumption_kwh"] - df["expected_kwh"]).clip(lower=0).round(2)
    
    mult = 1 + (threshold_pct / 100.0)

    def analyze_row(row):
        ratio = row["consumption_kwh"] / max(row["expected_kwh"], 0.1)
        if ratio <= mult:
            return "✅ Normal Tüketim", "Referans profil ve hava koşulları ile tam uyumlu."
        if row["temperature"] < 8:
            return "❄️ Bağlamsal Artış (İsraf Değil)", f"Soğuk hava ({row['temperature']:.1f}°C) kaynaklı zorunlu ısıtma yükü."
        if row["temperature"] > 28:
            return "☀️ Bağlamsal Artış (İsraf Değil)", f"Sıcak hava ({row['temperature']:.1f}°C) kaynaklı soğutma yükü."
        if row["is_holiday"] == 1:
            return "🚨 Kritik İsraf (Resmi Tatil)", "Resmi tatilde bina kapalıyken yüksek baz yük tüketimi!"
        if row["is_weekend"] == 1:
            return "🚨 Kritik İsraf (Hafta Sonu)", "Hafta sonu mesai dışı saatlerde açık unutulan ekipman şüphesi!"
        if row["hour"] < 7 or row["hour"] > 19:
            return "🔥 Yüksek İsraf (Gece Mesai Dışı)", f"Saat {row['hour']:02d}:00 itibarıyla bina kapalıyken gereksiz enerji çekişi."
        return "⚠️ Orta İsraf Riski", "Hava durumu veya takvimle açıklanamayan operasyonel sapma."

    res = df.apply(analyze_row, axis=1)
    df["Durum"] = [r[0] for r in res]
    df["Neden Böyle Oldu?"] = [r[1] for r in res]
    return df

source = uploaded_file if uploaded_file is not None else "energuard_veri.csv"
df = load_and_process(source, anomaly_threshold)

# --- TEMEL METRİKLER (EWS, EEP, CO2, MALİYET) ---
total_kwh = df["consumption_kwh"].sum()
waste_df = df[df["Durum"].str.contains("İsraf \\(")]
context_df = df[df["Durum"].str.contains("Bağlamsal Artış")]

avoidable_waste_kwh = waste_df["excess_kwh"].sum()
eep_pct = (avoidable_waste_kwh / max(total_kwh, 1)) * 100
ews_score = int(np.clip((eep_pct * 3.2) + (len(waste_df) / max(len(df), 1)) * 60, 0, 100))
avoidable_co2 = avoidable_waste_kwh * co2_factor
financial_loss = avoidable_waste_kwh * unit_price

# --- ÜST KPI KARTLARI ---
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("🚨 EWS Risk Skoru", f"{ews_score} / 100", "Kritik Seviye" if ews_score >= 65 else ("Orta Risk" if ews_score >= 35 else "Düşük Risk"), delta_color="inverse")
c2.metric("⚡ Toplam Tüketim", f"{total_kwh:,.0f} kWh", f"{len(df):,} saatlik kayıt")
c3.metric("💡 Tasarruf Potansiyeli (EEP)", f"%{eep_pct:.1f}", f"{avoidable_waste_kwh:,.1f} kWh önlenebilir")
c4.metric("🌱 Önlenebilir Karbon", f"{avoidable_co2:,.1f} kg CO₂", f"≈ {avoidable_co2/21:.0f} ağaç/yıl")
c5.metric("💸 İsraf Maliyeti", f"₺{financial_loss:,.0f}", "Doğrudan bütçe kaybı", delta_color="inverse")

st.markdown("<br>", unsafe_allow_html=True)

# --- ANA SEKMELER ---
tab1, tab2, tab3, tab4 = st.tabs([
    "📡 Canlı Komuta & EWS Göstergesi",
    "🧠 Bağlam Filtresi & 'Neden Böyle Oldu?'",
    "🎛️ What-If Karbon & Ölçekleme Simülatörü",
    "📊 Keşifsel Veri Analizi (Grafikler)"
])

# === SEKME 1: CANLI KOMUTA & INTERAKTİF GRAFİKLER ===
with tab1:
    left_col, right_col = st.columns([1, 2.2])
    
    with left_col:
        st.subheader("🎯 Energy Waste Score (EWS)")
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=ews_score,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Bina İsraf Risk Endeksi", 'font': {'size': 16, 'color': '#cbd5e1'}},
            delta={'reference': 40, 'increasing': {'color': "#ef4444"}, 'decreasing': {'color': "#10b981"}},
            gauge={
                'axis': {'range': [0, 100], 'tickcolor': "#94a3b8"},
                'bar': {'color': "#38bdf8"},
                'bgcolor': "#1e293b",
                'steps': [
                    {'range': [0, 35], 'color': "rgba(16, 185, 129, 0.35)"},
                    {'range': [35, 65], 'color': "rgba(245, 158, 11, 0.35)"},
                    {'range': [65, 100], 'color': "rgba(239, 68, 68, 0.45)"}
                ],
                'threshold': {'line': {'color': "#ef4444", 'width': 4}, 'thickness': 0.75, 'value': ews_score}
            }
        ))
        fig_gauge.update_layout(height=310, margin=dict(l=20, r=20, t=40, b=10), paper_bgcolor="rgba(0,0,0,0)", font={'color': "#f8fafc"})
        st.plotly_chart(fig_gauge, use_container_width=True)

        # Durum Dağılımı Pasta Grafiği
        durum_sayilari = df["Durum"].value_counts().reset_index()
        durum_sayilari.columns = ["Durum", "Kayıt"]
        fig_pie = px.pie(
            durum_sayilari, values="Kayıt", names="Durum", hole=0.55,
            color_discrete_sequence=["#10b981", "#ef4444", "#f59e0b", "#38bdf8", "#8b5cf6"]
        )
        fig_pie.update_layout(height=270, margin=dict(l=10, r=10, t=20, b=10), paper_bgcolor="rgba(0,0,0,0)", font={'color': "#e2e8f0"}, showlegend=True)
        st.plotly_chart(fig_pie, use_container_width=True)

    with right_col:
        st.subheader("📈 Gerçek Tüketim vs. Yapay Zekâ Referans (Baseline) Eğrisi")
        sample_slice = df.tail(168)  # Son 1 haftalık saatlik pencere
        fig_line = go.Figure()
        fig_line.add_trace(go.Scatter(
            x=sample_slice["timestamp"], y=sample_slice["consumption_kwh"],
            mode="lines", name="Gerçekleşen Tüketim (kWh)",
            line=dict(color="#38bdf8", width=2.5)
        ))
        fig_line.add_trace(go.Scatter(
            x=sample_slice["timestamp"], y=sample_slice["expected_kwh"],
            mode="lines", name="Beklenen Normal Tüketim (Baseline)",
            line=dict(color="#10b981", width=2, dash="dot")
        ))
        anomalies = sample_slice[sample_slice["Durum"].str.contains("İsraf \\(")]
        fig_line.add_trace(go.Scatter(
            x=anomalies["timestamp"], y=anomalies["consumption_kwh"],
            mode="markers", name="Tespit Edilen İsraf Noktası",
            marker=dict(color="#ef4444", size=9, symbol="diamond")
        ))
        fig_line.update_layout(
            height=330, margin=dict(l=10, r=10, t=20, b=10),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(15, 23, 42, 0.6)",
            font={'color': "#e2e8f0"}, legend=dict(orientation="h", y=1.12)
        )
        st.plotly_chart(fig_line, use_container_width=True)

        # Saatlik İsraf Yoğunluğu Bar Grafiği
        st.subheader("⏰ Günün Saatlerine Göre Ortalama İsraf Miktarı (kWh)")
        hourly_waste = df.groupby("hour")["excess_kwh"].mean().reset_index()
        fig_bar = px.bar(
            hourly_waste, x="hour", y="excess_kwh",
            labels={"hour": "Saat (00:00 - 23:00)", "excess_kwh": "Ortalama Fazla Tüketim (kWh)"},
            color="excess_kwh", color_continuous_scale="Reds"
        )
        fig_bar.update_layout(height=250, margin=dict(l=10, r=10, t=10, b=10), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(15, 23, 42, 0.6)", font={'color': "#e2e8f0"})
        st.plotly_chart(fig_bar, use_container_width=True)

# === SEKME 2: BAĞLAM FİLTRESİ & NEDEN BÖYLE OLDU? ===
with tab2:
    st.markdown(f"""
    <div class="badge-box">
        <strong>🛡️ Bağlam Filtresi Aktif:</strong> Sistem, toplam <b>{len(df):,}</b> saatlik kayıttan 
        <b>{len(context_df):,}</b> adedini <i>"Yüksek tüketim ama hava durumu nedeniyle normal (İsraf Değil)"</i> olarak ayıkladı ve 
        yanlış alarm (false positive) üretmesini engelledi. Gerçek müdahale gerektiren <b>{len(waste_df):,}</b> israf olayı listeleniyor.
    </div>
    """, unsafe_allow_html=True)

    secim = st.radio(
        "Görüntülenecek Kayıt Türü:",
        ["🚨 Sadece Gerçek İsraf Vakaları", "❄️☀️ Bağlamsal Artışlar (İsraf Değil)", "📋 Tüm Kayıtlar"],
        horizontal=True
    )

    if "Gerçek İsraf" in secim:
        view_df = waste_df
    elif "Bağlamsal" in secim:
        view_df = context_df
    else:
        view_df = df

    st.dataframe(
        view_df[["timestamp", "consumption_kwh", "expected_kwh", "excess_kwh", "temperature", "Durum", "Neden Böyle Oldu?"]].head(100),
        use_container_width=True,
        height=430
    )

# === SEKME 3: WHAT-IF TASARRUF & ÖLÇEKLEME SİMÜLATÖRÜ ===
with tab3:
    st.subheader("🎛️ Karar Destek & Şehir/Kampüs Ölçekleme Simülatörü")
    st.markdown("Müdahale oranlarını değiştirerek okul, ilçe veya şehir ölçeğinde önlenebilecek karbon ve bütçe etkisini canlı hesaplayın:")

    s_col1, s_col2, s_col3 = st.columns(3)
    with s_col1:
        mesai_disi_kesinti = st.slider("🌙 Gece & Hafta Sonu İsraf Önleme (%)", 0, 100, 75, 5)
    with s_col2:
        hvac_optimizasyon = st.slider("🌡️ Akıllı Termostat / HVAC Optimizasyonu (%)", 0, 50, 20, 5)
    with s_col3:
        bina_sayisi = st.slider("🏫 Ölçekleme: Uygulanan Bina / Okul Sayısı", 1, 250, 25, 1)

    # Hesaplamalar
    sim_kwh = (avoidable_waste_kwh * (mesai_disi_kesinti / 100.0) + (total_kwh * 0.12 * (hvac_optimizasyon / 100.0))) * bina_sayisi
    sim_co2_ton = (sim_kwh * co2_factor) / 1000.0
    sim_tl = sim_kwh * unit_price
    sim_agac = (sim_co2_ton * 1000) / 21.0

    st.divider()
    r1, r2, r3, r4 = st.columns(4)
    r1.metric("⚡ Yıllık Enerji Kazancı", f"{sim_kwh:,.0f} kWh", f"{bina_sayisi} bina toplamı")
    r2.metric("🌍 Önlenen Karbon Salımı", f"{sim_co2_ton:,.2f} Ton CO₂", "COP31 Hedef Katkısı")
    r3.metric("💰 Kamu Bütçesi Tasarrufu", f"₺{sim_tl:,.0f}", "Net elektrik tasarrufu")
    r4.metric("🌳 Eşdeğer Orman Etkisi", f"{sim_agac:,.0f} Ağaç", "Yıllık karbon tutumu")

# === SEKME 4: VERİ ANALİZİ GRAFİKLERİ ===
with tab4:
    st.subheader("📊 Veri Katmanı Keşifsel Analiz Çıktıları")
    g1, g2 = st.columns(2)
    with g1:
        st.image("grafik1_saatlik_profil.png", caption="Grafik 1: Saatlik Tüketim Profili", use_container_width=True)
    with g2:
        st.image("grafik2_sicaklik_tuketim.png", caption="Grafik 2: Sıcaklık - Tüketim Korelasyonu", use_container_width=True)