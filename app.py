"""
Sınav Oturma Planı v2 - Kopya Önleme Sistemi (Streamlit)

Yenilikler:
  * Her öğrenci için ayrı risk ayarı (dikkat seviyesi, ek risk, faktör çarpanları)
  * Hazır risk profilleri (Hafif / Orta / Sıkı)
  * Riskli çiftlerin NEDEN riskli olduğunu gösteren döküm
  * Yenilenmiş, daha okunaklı arayüz

Çalıştırma:
    pip install streamlit pandas numpy
    python -m streamlit run sinav_oturma_plani_v2.py
"""

import html
import math
import random

import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Sınav Oturma Planı", page_icon="🪑", layout="wide")

# ----------------------------------------------------------------------
# Görünüm (CSS)
# ----------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,700;9..144,800&family=Inter:wght@400;500;600;700&display=swap');
html, body, .stApp, [class*="st-"] {font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;}
.block-container {padding-top: 1.1rem; max-width: 1320px;}
header[data-testid="stHeader"] {background: transparent;}

/* ---- Hero ---- */
.hero {
    position: relative; overflow: hidden; color: #f7f3e8; border-radius: 26px;
    padding: 38px 44px 32px; margin-bottom: 22px;
    background:
      radial-gradient(900px 320px at 88% -25%, rgba(255,214,150,.30), transparent 60%),
      linear-gradient(120deg, #14302a 0%, #23483c 52%, #3b7461 100%);
    box-shadow: 0 22px 44px -22px rgba(20,48,42,.7);
}
.hero:before {content: ""; position: absolute; right: -70px; bottom: -110px; width: 340px; height: 340px;
    border-radius: 50%; background: rgba(255,255,255,.06);}
.hero:after {content: ""; position: absolute; right: 150px; top: -90px; width: 190px; height: 190px;
    border-radius: 50%; background: rgba(255,214,150,.08);}
.hero .eyebrow {letter-spacing: .22em; font-size: .72rem; text-transform: uppercase; opacity: .72; font-weight: 600;}
.hero h1 {font-family: 'Fraunces', Georgia, serif !important; font-weight: 800; font-size: 2.7rem; line-height: 1.08;
    margin: .4rem 0 .55rem; padding: 0; color: #fbf7ea;}
.hero p {max-width: 660px; opacity: .88; font-size: 1.02rem; margin: 0 0 20px; line-height: 1.5;}
.pills {display: flex; gap: 10px; flex-wrap: wrap; position: relative; z-index: 1;}
.pill {background: rgba(255,255,255,.12); border: 1px solid rgba(255,255,255,.22); border-radius: 999px;
    padding: 8px 18px; font-size: .86rem; backdrop-filter: blur(4px);}
.pill b {font-size: 1.1rem; margin-right: 5px; color: #ffd9a0;}
.pill.bad {background: rgba(214,69,69,.35); border-color: rgba(255,170,160,.6);}

/* ---- Sekmeler ---- */
.stTabs [data-baseweb="tab-list"] {gap: 6px;}
.stTabs [data-baseweb="tab"] {height: 46px; border-radius: 12px 12px 0 0; padding: 0 20px; font-weight: 600;}
.stTabs [aria-selected="true"] {background: rgba(59,116,97,.14); color: #2f6a56;}
.stTabs [data-baseweb="tab-highlight"] {background: #3b7461; height: 3px;}

/* ---- Düğmeler ---- */
.stButton > button {border-radius: 12px; font-weight: 600; transition: all .18s;}
button[kind="primary"], button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(120deg, #b5442c, #dc7a2e) !important; border: none !important; color: #fff !important;
    font-weight: 700 !important; padding: .75rem 1.8rem !important; border-radius: 14px !important;
    box-shadow: 0 12px 24px -12px rgba(181,68,44,.9);
}
button[kind="primary"]:hover, button[data-testid="stBaseButton-primary"]:hover {transform: translateY(-2px); filter: brightness(1.06);}
.stDownloadButton > button {border-radius: 12px; font-weight: 600;}

/* ---- Yan panel ---- */
section[data-testid="stSidebar"] {border-right: 1px solid rgba(59,116,97,.25);}
section[data-testid="stSidebar"] h2 {font-family: 'Fraunces', Georgia, serif; font-weight: 800;}

/* ---- Bilgi kutuları ---- */
.note, .warn {border-radius: 12px; padding: 13px 18px; margin: 8px 0 16px 0; font-size: .92rem; line-height: 1.55;}
.note {background: rgba(59,116,97,.10); border: 1px solid rgba(59,116,97,.28); border-left: 5px solid #3b7461;}
.warn {background: rgba(214,69,69,.10); border: 1px solid rgba(214,69,69,.30); border-left: 5px solid #d64545;}

/* ---- İstatistik kartları ---- */
.statgrid {display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin: 16px 0 8px;}
@media (max-width: 800px) {.statgrid {grid-template-columns: repeat(2, 1fr);}}
.stat {background: #fffdf7; color: #2a2a2a; border: 1px solid #e8e0cc; border-radius: 18px; padding: 16px 20px;
    box-shadow: 0 10px 22px -16px rgba(0,0,0,.45);}
.stat .l {font-size: .72rem; text-transform: uppercase; letter-spacing: .1em; color: #7b725f; font-weight: 700;}
.stat .v {font-family: 'Fraunces', Georgia, serif; font-size: 2.1rem; font-weight: 800; color: #1f3b33; line-height: 1.15;}
.stat.red .v {color: #b5442c;}
.dist {background: #fffdf7; color: #2a2a2a; border: 1px solid #e8e0cc; border-radius: 18px; padding: 16px 20px; margin: 8px 0 16px;}
.dist .row {display: flex; align-items: center; gap: 12px; margin: 7px 0; font-size: .86rem;}
.dist .lab {width: 92px; font-weight: 600;}
.dist .trk {flex: 1; height: 12px; background: #efe9d8; border-radius: 8px; overflow: hidden;}
.dist .trk i {display: block; height: 100%; border-radius: 8px;}
.dist .num {width: 54px; text-align: right; font-weight: 700;}

/* ---- Salon krokisi ---- */
.room {background: linear-gradient(180deg, rgba(59,116,97,.08), rgba(59,116,97,.02));
    border: 1px solid rgba(59,116,97,.28); border-radius: 22px; padding: 20px 20px 24px; margin-bottom: 18px;}
.board {background: linear-gradient(180deg, #33403b, #232b28); color: #efe9d6; text-align: center; border-radius: 10px;
    padding: 10px; margin: 0 auto 18px; width: 68%; font-weight: 700; letter-spacing: .22em; font-size: .78rem;
    box-shadow: inset 0 0 0 3px #7a5c3a, 0 8px 16px -10px rgba(0,0,0,.65);}
.seat {position: relative; border-radius: 14px; border: 1px solid; border-bottom-width: 4px; padding: 10px 10px 11px;
    min-height: 100px; box-sizing: border-box; box-shadow: 0 10px 18px -14px rgba(0,0,0,.55);
    transition: transform .15s, box-shadow .15s;}
.seat:hover {transform: translateY(-3px); box-shadow: 0 16px 24px -14px rgba(0,0,0,.6);}
.seat .top {display: flex; align-items: center; gap: 8px;}
.seat .av {width: 30px; height: 30px; border-radius: 50%; color: #fff; display: flex; align-items: center;
    justify-content: center; font-size: 11px; font-weight: 700; flex-shrink: 0; box-shadow: 0 2px 5px rgba(0,0,0,.25);}
.seat .nm {font-size: 13px; font-weight: 700; line-height: 1.15;}
.seat .mt {font-size: 11.5px; opacity: .82; margin-top: 5px;}
.seat .bd {font-size: 11.5px; font-weight: 700; margin-top: 2px;}
.seat .rbar {height: 4px; border-radius: 3px; background: rgba(0,0,0,.12); margin-top: 6px; overflow: hidden;}
.seat .rbar i {display: block; height: 100%; border-radius: 3px;}
.seat.empty {border: 2px dashed #9bb; background: transparent; color: #889; box-shadow: none;
    display: flex; align-items: center; justify-content: center; font-size: 12px;}
.seat.off {border: 1px dashed #aaa; box-shadow: none; color: #999; display: flex; align-items: center; justify-content: center;
    font-size: 11px; background: repeating-linear-gradient(45deg, #00000008, #00000008 6px, transparent 6px, transparent 12px);}
.rowlab {display: flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 700; opacity: .5;}
.legend {margin: 4px 0 12px;}
.legend span {display: inline-block; margin-right: 16px; font-size: 12.5px;}
.legend i {display: inline-block; width: 12px; height: 12px; border-radius: 4px; margin-right: 5px; vertical-align: -1px;}
</style>
""",
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------
# Sabitler
# ----------------------------------------------------------------------
TEMEL_KOLONLAR = [
    "Ad", "Soyad", "Okul No", "Şube", "Not Ortalaması",
    "Kopya Geçmişi", "Önceki Komşular", "Yakın Arkadaşlar",
]
RISK_KOLONLAR = ["Dikkat Seviyesi", "Ek Risk", "Şube ×", "Numara ×", "Not ×", "Geçmiş ×", "Arkadaş ×"]
RISK_VARSAYILAN = {
    "Dikkat Seviyesi": "Normal", "Ek Risk": 0.0,
    "Şube ×": 1.0, "Numara ×": 1.0, "Not ×": 1.0, "Geçmiş ×": 1.0, "Arkadaş ×": 1.0,
}
DIKKAT = {"Düşük": 0.5, "Normal": 1.0, "Yüksek": 1.5, "Çok Yüksek": 2.0}

ORNEK_OGRENCILER = pd.DataFrame(
    [
        ["Ali", "Yılmaz", "101", "9-A", 85.0, 0, "", "102"],
        ["Ayşe", "Demir", "102", "9-A", 80.0, 0, "", "101"],
        ["Mehmet", "Kaya", "103", "9-A", 45.0, 1, "", ""],
        ["Zeynep", "Çelik", "104", "9-A", 90.0, 0, "", ""],
        ["Can", "Aydın", "201", "9-B", 60.0, 0, "", "202"],
        ["Elif", "Şahin", "202", "9-B", 62.0, 0, "", "201"],
        ["Burak", "Öztürk", "203", "9-B", 38.0, 2, "", ""],
        ["Selin", "Arslan", "204", "9-B", 75.0, 0, "", ""],
        ["Emre", "Koç", "301", "9-C", 55.0, 0, "", ""],
        ["Deniz", "Polat", "302", "9-C", 70.0, 0, "", ""],
        ["Merve", "Güneş", "303", "9-C", 88.0, 0, "", ""],
        ["Kaan", "Tekin", "304", "9-C", 50.0, 1, "", ""],
    ],
    columns=TEMEL_KOLONLAR,
)

ORNEK_SALONLAR = pd.DataFrame(
    [["Salon 1", 3, 4, ""], ["Salon 2", 3, 3, ""]],
    columns=["Salon Adı", "Sıra (Satır) Sayısı", "Sütun Sayısı", "Kullanılmayan Koltuklar"],
)

KOMSU_YONLER = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]

# Genel risk profilleri
PROFILLER = {
    "Hafif": {"w_sube": 2.0, "w_no": 1.5, "no_yakinlik": 3, "w_not": 1.0, "w_gecmis": 4.0,
              "w_on_sira": 0.5, "w_eski": 3.0, "w_arkadas": 5.0, "w_capraz": 0.5},
    "Orta": {"w_sube": 4.0, "w_no": 3.0, "no_yakinlik": 5, "w_not": 2.0, "w_gecmis": 8.0,
             "w_on_sira": 1.5, "w_eski": 6.0, "w_arkadas": 10.0, "w_capraz": 0.7},
    "Sıkı": {"w_sube": 6.0, "w_no": 4.5, "no_yakinlik": 8, "w_not": 3.0, "w_gecmis": 12.0,
             "w_on_sira": 2.5, "w_eski": 9.0, "w_arkadas": 15.0, "w_capraz": 0.9},
}

RENK_SINIFLARI = [  # (üst oran, arka plan, kenar, yazı)
    (0.25, "#DFF3E4", "#2E9E5B", "#14391F"),
    (0.50, "#F4F0CC", "#BFA21A", "#40370A"),
    (0.75, "#FBE3CC", "#E08A2B", "#5A2E07"),
    (9.99, "#F9D6D3", "#D64545", "#5B1412"),
]


# ----------------------------------------------------------------------
# Yardımcı fonksiyonlar
# ----------------------------------------------------------------------
def listeye_cevir(metin):
    if metin is None or (isinstance(metin, float) and math.isnan(metin)):
        return set()
    return {p.strip() for p in str(metin).replace(",", ";").split(";") if p.strip() and p.strip().lower() != "nan"}


def sayiya_cevir(deger):
    try:
        return int(str(deger).strip())
    except (ValueError, TypeError):
        return None


def temiz(deger):
    """nan / None değerlerini boş metne çevirir (isimleri bozmadan)."""
    if deger is None or (isinstance(deger, float) and math.isnan(deger)):
        return ""
    t = str(deger).strip()
    return "" if t.lower() in ("nan", "none") else t


def ondalik(deger, varsayilan):
    try:
        v = float(deger)
        return varsayilan if math.isnan(v) else v
    except (ValueError, TypeError):
        return varsayilan


def kullanilmayan_koltuklari_coz(metin, satir, sutun):
    """'1-3, 2-4' -> {(0,2), (1,3)}  (satır-sütun, 1'den başlar)"""
    sonuc = set()
    if not metin or (isinstance(metin, float) and math.isnan(metin)):
        return sonuc
    for parca in str(metin).replace(";", ",").split(","):
        if "-" not in parca:
            continue
        try:
            r, c = parca.strip().split("-")
            r, c = int(r) - 1, int(c) - 1
            if 0 <= r < satir and 0 <= c < sutun:
                sonuc.add((r, c))
        except ValueError:
            continue
    return sonuc


def ogrencileri_hazirla(df, risk_deposu):
    ogrenciler = []
    for _, row in df.iterrows():
        no = str(row.get("Okul No", "")).strip()
        ad = str(row.get("Ad", "")).strip()
        if not no or no.lower() in ("nan", "none") or not ad or ad.lower() in ("nan", "none"):
            continue
        ayarlar = risk_deposu.get(no, {})

        def al(kolon):
            return ayarlar.get(kolon, RISK_VARSAYILAN[kolon])

        ogrenciler.append(
            {
                "ad": ad,
                "soyad": temiz(row.get("Soyad", "")),
                "no": no,
                "sube": temiz(row.get("Şube", "")),
                "ort": ondalik(row.get("Not Ortalaması", 50), 50.0),
                "kopya": max(int(ondalik(row.get("Kopya Geçmişi", 0), 0)), 0),
                "eski": listeye_cevir(row.get("Önceki Komşular")),
                "arkadas": listeye_cevir(row.get("Yakın Arkadaşlar")),
                "dikkat": DIKKAT.get(al("Dikkat Seviyesi"), 1.0),
                "ek": max(ondalik(al("Ek Risk"), 0.0), 0.0),
                "m_sube": ondalik(al("Şube ×"), 1.0),
                "m_no": ondalik(al("Numara ×"), 1.0),
                "m_not": ondalik(al("Not ×"), 1.0),
                "m_gecmis": ondalik(al("Geçmiş ×"), 1.0),
                "m_ark": ondalik(al("Arkadaş ×"), 1.0),
            }
        )
    return ogrenciler


def cift_risk_detay(a, b, ayar):
    """İki öğrencinin yan yana gelmesinin risk dökümü ve toplamı.

    Her faktörün genel ağırlığı, iki öğrenciden BÜYÜK olan çarpanla çarpılır.
    Faktörlerin toplamı, iki öğrencinin büyük 'dikkat seviyesi' ile çarpılır.
    Ek risk puanları en sonda doğrudan eklenir.
    """
    d = {}
    if a["sube"] and a["sube"] == b["sube"]:
        d["Aynı şube"] = ayar["w_sube"] * max(a["m_sube"], b["m_sube"])
    na, nb = sayiya_cevir(a["no"]), sayiya_cevir(b["no"])
    if na is not None and nb is not None:
        fark = abs(na - nb)
        if fark <= ayar["no_yakinlik"]:
            d["Yakın okul no"] = ayar["w_no"] * (1 - fark / (ayar["no_yakinlik"] + 1)) * max(a["m_no"], b["m_no"])
    nf = min(abs(a["ort"] - b["ort"]), 50) / 50
    if nf > 0:
        d["Not farkı"] = ayar["w_not"] * nf * max(a["m_not"], b["m_not"])
    if a["kopya"] or b["kopya"]:
        d["Kopya geçmişi"] = ayar["w_gecmis"] * min(a["kopya"] + b["kopya"], 4) / 4 * max(a["m_gecmis"], b["m_gecmis"])
    if b["no"] in a["eski"] or a["no"] in b["eski"]:
        d["Önceki komşuluk"] = ayar["w_eski"] * max(a["m_gecmis"], b["m_gecmis"])
    if b["no"] in a["arkadas"] or a["no"] in b["arkadas"]:
        d["Yakın arkadaş"] = ayar["w_arkadas"] * max(a["m_ark"], b["m_ark"])
    carpan = max(a["dikkat"], b["dikkat"])
    d = {k: v * carpan for k, v in d.items() if v > 0}
    ek = a["ek"] + b["ek"]
    if ek > 0:
        d["Ek risk"] = ek
    return d, sum(d.values())


def risk_matrisi(ogrenciler, ayar):
    n = len(ogrenciler)
    M = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            M[i, j] = M[j, i] = cift_risk_detay(ogrenciler[i], ogrenciler[j], ayar)[1]
    return M


def salonu_hazirla(satir, sutun, kullanilmayan):
    koltuklar = [(r, c) for r in range(satir) for c in range(sutun) if (r, c) not in kullanilmayan]
    idx = {k: i for i, k in enumerate(koltuklar)}
    komsular = []
    for (r, c) in koltuklar:
        liste = []
        for dr, dc in KOMSU_YONLER:
            k = (r + dr, c + dc)
            if k in idx:
                liste.append((idx[k], 1.0 if (dr == 0 or dc == 0) else None))
        komsular.append(liste)
    return koltuklar, komsular


def yerlestir(ogrenciler, koltuklar, komsular, risk, ayar, iterasyon, seed):
    """Simulated annealing ile toplam kopya riskini minimize eder."""
    n, S = len(ogrenciler), len(koltuklar)
    rng = random.Random(seed)
    satir_say = max(r for r, _ in koltuklar) + 1 if koltuklar else 1

    komsular_w = [[(j, ayar["w_capraz"] if w is None else w) for j, w in liste] for liste in komsular]

    bireysel = np.zeros((n, S))
    for i, o in enumerate(ogrenciler):
        if o["kopya"] > 0:
            for p, (r, _) in enumerate(koltuklar):
                bireysel[i, p] = ayar["w_on_sira"] * min(o["kopya"], 3) * (r / max(satir_say - 1, 1))

    atama = list(range(n)) + [-1] * (S - n)
    rng.shuffle(atama)

    def yerel(p):
        s = atama[p]
        if s < 0:
            return 0.0
        toplam = bireysel[s, p]
        for (q, w) in komsular_w[p]:
            t = atama[q]
            if t >= 0:
                toplam += w * risk[s, t]
        return toplam

    T0 = max(risk.max(), 1.0)
    T = T0
    soguma = (0.01 / T0) ** (1 / max(iterasyon, 1))
    for _ in range(iterasyon):
        if S < 2:
            break
        i, j = rng.sample(range(S), 2)
        if atama[i] < 0 and atama[j] < 0:
            continue
        once = yerel(i) + yerel(j)
        atama[i], atama[j] = atama[j], atama[i]
        d = yerel(i) + yerel(j) - once
        if d > 0 and rng.random() >= math.exp(-d / max(T, 1e-9)):
            atama[i], atama[j] = atama[j], atama[i]
        T *= soguma

    return atama, [yerel(p) for p in range(S)], komsular_w


def ogrencileri_salonlara_dagit(ogrenciler, kapasiteler, seed):
    rng = random.Random(seed)
    gruplar = {}
    for o in ogrenciler:
        gruplar.setdefault(o["sube"], []).append(o)
    for g in gruplar.values():
        rng.shuffle(g)
    sirali, anahtarlar = [], list(gruplar.keys())
    rng.shuffle(anahtarlar)
    while any(gruplar.values()):
        for k in anahtarlar:
            if gruplar[k]:
                sirali.append(gruplar[k].pop())
    toplam_kap, n = sum(kapasiteler), len(sirali)
    adetler = [int(n * k / toplam_kap) for k in kapasiteler]
    kalan, i = n - sum(adetler), 0
    while kalan > 0:
        k = i % len(adetler)
        if adetler[k] < kapasiteler[k]:
            adetler[k] += 1
            kalan -= 1
        i += 1
    sonuc, bas = [], 0
    for a in adetler:
        sonuc.append(sirali[bas:bas + a])
        bas += a
    return sonuc


def renk_sec(oran):
    for ust, bg, kenar, yazi in RENK_SINIFLARI:
        if oran < ust:
            return bg, kenar, yazi
    return RENK_SINIFLARI[-1][1:]


AVATAR_RENKLERI = ["#3b7461", "#b5442c", "#4a6fa5", "#8a5a9e", "#c28a2b", "#2f8f9d", "#7a6a53", "#a64b6b"]


def avatar_rengi(sube):
    return AVATAR_RENKLERI[sum(ord(ch) for ch in sube) % len(AVATAR_RENKLERI)] if sube else "#777"


def sinif_no(oran):
    for i, (ust, _, _, _) in enumerate(RENK_SINIFLARI):
        if oran < ust:
            return i
    return len(RENK_SINIFLARI) - 1


def salon_html(satir, sutun, koltuklar, atama, ogrenciler, riskler, esik):
    harita = {koltuklar[p]: (atama[p], riskler[p]) for p in range(len(koltuklar))}
    h = ["<div class='room'><div class='board'>TAHTA · ÖĞRETMEN MASASI</div>"]
    h.append(f"<div style='display:grid;grid-template-columns:30px repeat({sutun},minmax(112px,1fr));gap:9px;'>")
    for r in range(satir):
        h.append(f"<div class='rowlab'>{r + 1}</div>")
        for c in range(sutun):
            if (r, c) not in harita:
                h.append("<div class='seat off'>kullanılmıyor</div>")
                continue
            s, risk = harita[(r, c)]
            if s < 0:
                h.append("<div class='seat empty'>boş sıra</div>")
                continue
            o = ogrenciler[s]
            oran = min(risk / esik, 1.0) if esik > 0 else 0
            bg, kenar, yazi = renk_sec(oran)
            bas_harf = html.escape((o["ad"][:1] + o["soyad"][:1]).upper())
            rozet = (" ⚠️" if o["kopya"] > 0 else "") + (" 👁" if o["dikkat"] >= 1.5 else "")
            h.append(
                f"<div class='seat' style='background:{bg};border-color:{kenar};color:{yazi};'>"
                f"<div class='top'><div class='av' style='background:{avatar_rengi(o['sube'])}'>{bas_harf}</div>"
                f"<div class='nm'>{html.escape(o['ad'])} {html.escape(o['soyad'])}{rozet}</div></div>"
                f"<div class='mt'>No {html.escape(o['no'])} · {html.escape(o['sube'])}</div>"
                f"<div class='bd'>risk {risk:.1f}</div>"
                f"<div class='rbar'><i style='width:{max(oran * 100, 4):.0f}%;background:{kenar}'></i></div></div>"
            )
    h.append("</div></div>")
    return "".join(h)


def kapasite_hesapla(df):
    adet, toplam = 0, 0
    for _, row in df.iterrows():
        try:
            satir, sutun = int(row["Sıra (Satır) Sayısı"]), int(row["Sütun Sayısı"])
        except (ValueError, TypeError):
            continue
        kul = kullanilmayan_koltuklari_coz(row.get("Kullanılmayan Koltuklar"), satir, sutun)
        toplam += satir * sutun - len(kul)
        adet += 1
    return adet, toplam


# ----------------------------------------------------------------------
# Oturum durumu ve yan panel
# ----------------------------------------------------------------------
for k, v in PROFILLER["Orta"].items():
    st.session_state.setdefault(k, float(v) if k != "no_yakinlik" else int(v))
st.session_state.setdefault("risk_deposu", {})


def profil_uygula(ad):
    for k, v in PROFILLER[ad].items():
        st.session_state[k] = int(v) if k == "no_yakinlik" else float(v)


with st.sidebar:
    st.header("⚙️ Genel Risk Ayarları")
    st.caption(
        "Buradaki puanlar **tüm sınıf için** geçerlidir. Sadece birbirlerine oranları önemlidir. "
        "Belirli öğrenciler için ayrı ayar yapmak istersen **Öğrenciler** sekmesine bak."
    )
    st.write("Hızlı profil:")
    p1, p2, p3 = st.columns(3)
    p1.button("Hafif", on_click=profil_uygula, args=("Hafif",), use_container_width=True)
    p2.button("Orta", on_click=profil_uygula, args=("Orta",), use_container_width=True)
    p3.button("Sıkı", on_click=profil_uygula, args=("Sıkı",), use_container_width=True)

    with st.expander("Neye ne kadar puan verilsin?", expanded=True):
        st.slider("Aynı şube / sınıf", 0.0, 10.0, step=0.5, key="w_sube",
                  help="Aynı şubeden iki öğrenci yan yana gelirse eklenen ceza puanı.")
        st.slider("Yakın okul numarası", 0.0, 10.0, step=0.5, key="w_no",
                  help="Numaraları birbirine yakın öğrenciler yan yana gelirse eklenen puan.")
        st.slider("Yakın sayılan numara farkı", 1, 20, key="no_yakinlik",
                  help="Puan değil, sınırdır. Numara farkı bundan küçük veya eşitse 'yakın' sayılır.")
        st.slider("Not ortalaması farkı", 0.0, 10.0, step=0.5, key="w_not",
                  help="Not farkı büyüdükçe artan puan (en fazla 50 puanlık fark sayılır).")
        st.slider("Kopya geçmişi", 0.0, 20.0, step=0.5, key="w_gecmis",
                  help="İkisinden birinin kopya geçmişi varsa eklenen puan.")
        st.slider("Önceki sınavda komşu olmuş", 0.0, 20.0, step=0.5, key="w_eski",
                  help="Daha önce yan yana oturmuş çiftlere eklenen puan.")
        st.slider("Yakın arkadaş / şüpheli eşleşme", 0.0, 20.0, step=0.5, key="w_arkadas",
                  help="Tabloda birbirini arkadaş olarak yazdığın çiftlere eklenen puan.")

    with st.expander("Koltuk ve yerleşim ayarları"):
        st.slider("Çapraz komşunun ağırlığı", 0.0, 1.0, step=0.05, key="w_capraz",
                  help="Yan, ön, arka komşu = 1.0. Çapraz komşunun riski bununla çarpılır.")
        st.slider("Kopya geçmişi olanı ön sıraya çek", 0.0, 10.0, step=0.5, key="w_on_sira",
                  help="Kopya geçmişi olan öğrenci arka sıraya oturursa eklenen ceza.")
        iterasyon = st.select_slider("Deneme sayısı", [5_000, 20_000, 50_000, 100_000, 200_000], value=50_000,
                                     help="Yüksek değer daha iyi sonuç verir ama daha yavaştır.")
        seed = st.number_input("Rastgelelik tohumu", value=42, step=1,
                               help="Aynı değer ve aynı veri = aynı plan. Farklı bir plan için değiştir.")
        esik = st.slider("Kırmızı renk eşiği", 1.0, 30.0, 8.0, 0.5,
                         help="Sadece renkleri etkiler. Koltuk riski bu değere ulaşınca kırmızı görünür.")

ayar = {k: st.session_state[k] for k in PROFILLER["Orta"]}

# ----------------------------------------------------------------------
# Üst başlık
# ----------------------------------------------------------------------
hero_ph = st.empty()

sekme1, sekme2, sekme3, sekme4 = st.tabs(["🏫 Salonlar", "👩‍🎓 Öğrenciler", "🪑 Oturma Planı", "📘 Rehber"])

# ----------------------------------------------------------------------
# 1) Salonlar
# ----------------------------------------------------------------------
with sekme1:
    st.subheader("Salonları ayarla")
    st.markdown(
        "<div class='note'>Her salon için <b>sıra (satır)</b> ve <b>sütun</b> sayısını yaz. "
        "Satır 1 tahtaya en yakın sıradır. Bozuk veya kullanılmayan koltukları "
        "<code>satır-sütun</code> biçiminde yaz (örn: <code>1-3, 2-4</code>). "
        "Alt satıra tıklayarak yeni salon ekleyebilirsin.</div>",
        unsafe_allow_html=True,
    )
    salonlar_df = st.data_editor(
        ORNEK_SALONLAR,
        num_rows="dynamic",
        use_container_width=True,
        key="salonlar",
        column_config={
            "Sıra (Satır) Sayısı": st.column_config.NumberColumn(min_value=1, max_value=30, step=1),
            "Sütun Sayısı": st.column_config.NumberColumn(min_value=1, max_value=20, step=1),
        },
    )

# ----------------------------------------------------------------------
# 2) Öğrenciler
# ----------------------------------------------------------------------
with sekme2:
    st.subheader("1) Temel bilgiler")
    st.markdown(
        "<div class='note'>Tabloyu elle doldur ya da CSV yükle. <b>Önceki Komşular</b> ve <b>Yakın Arkadaşlar</b> "
        "sütunlarına okul numaralarını <code>;</code> ile ayırarak yaz. "
        "<b>Kopya Geçmişi</b> = daha önce yakalanma sayısı.</div>",
        unsafe_allow_html=True,
    )
    cu1, cu2 = st.columns(2)
    yuklenen = cu1.file_uploader("Öğrenci listesi (CSV)", type=["csv"])
    gecmis = cu2.file_uploader("Önceki sınavın komşuluk dosyası (isteğe bağlı)", type=["csv"], key="gecmis")

    kaynak = ORNEK_OGRENCILER.copy()
    imza = "ornek"
    if yuklenen is not None:
        try:
            kaynak = pd.read_csv(yuklenen, dtype=str).reindex(columns=TEMEL_KOLONLAR).fillna("")
            kaynak["Not Ortalaması"] = pd.to_numeric(kaynak["Not Ortalaması"], errors="coerce").fillna(50)
            kaynak["Kopya Geçmişi"] = pd.to_numeric(kaynak["Kopya Geçmişi"], errors="coerce").fillna(0).astype(int)
            imza = f"csv_{yuklenen.name}_{yuklenen.size}"
        except Exception as e:
            st.error(f"CSV okunamadı: {e}")
    if gecmis is not None:
        try:
            g = pd.read_csv(gecmis, dtype=str).fillna("")
            sozluk = dict(zip(g["Okul No"], g["Komşular (Okul No)"]))
            kaynak["Önceki Komşular"] = [
                ";".join(sorted(listeye_cevir(eski) | listeye_cevir(sozluk.get(str(no), ""))))
                for eski, no in zip(kaynak["Önceki Komşular"], kaynak["Okul No"])
            ]
            imza += f"_g{gecmis.size}"
            st.success("Geçmiş komşuluk bilgileri öğrencilere eklendi.")
        except Exception as e:
            st.error(f"Geçmiş dosyası okunamadı: {e}")

    ogrenci_df = st.data_editor(
        kaynak,
        num_rows="dynamic",
        use_container_width=True,
        key=f"ogrenciler_{imza}",
        column_config={
            "Not Ortalaması": st.column_config.NumberColumn(min_value=0, max_value=100, step=1),
            "Kopya Geçmişi": st.column_config.NumberColumn(min_value=0, max_value=10, step=1),
        },
    )

    # --- Öğrenci bazlı risk ayarları
    st.subheader("2) Öğrenci bazlı risk ayarları (isteğe bağlı)")
    st.markdown(
        "<div class='note'>Her öğrenci için ayrı ayar yapabilirsin. Boş bırakırsan herkes <b>Normal</b> sayılır.<br>"
        "• <b>Dikkat Seviyesi:</b> Bu öğrencinin tüm komşuluk risklerini çarpar "
        "(Düşük ×0.5, Normal ×1, Yüksek ×1.5, Çok Yüksek ×2).<br>"
        "• <b>Ek Risk:</b> Bu öğrencinin her komşusu için sabit eklenen puan. Yükseldikçe öğrenci "
        "köşelere veya boş sıraların yanına itilir.<br>"
        "• <b>× sütunları:</b> İlgili faktörün genel puanını bu öğrenci için çarpar "
        "(0 = o faktörü yok say, 1 = normal, 2 = iki kat).<br>"
        "İki öğrenci yan yana geldiğinde, ikisinden <b>büyük olan</b> değer kullanılır.</div>",
        unsafe_allow_html=True,
    )

    gecerli = ogrenci_df[["Ad", "Soyad", "Okul No"]].copy()
    gecerli = gecerli[gecerli["Ad"].notna() & gecerli["Okul No"].notna()].astype(str)
    gecerli = gecerli[~gecerli["Ad"].isin(["", "nan", "None"]) & ~gecerli["Okul No"].isin(["", "nan", "None"])]
    gecerli = gecerli.reset_index(drop=True)

    depo = st.session_state["risk_deposu"]
    for kol in RISK_KOLONLAR:
        gecerli[kol] = [depo.get(no, {}).get(kol, RISK_VARSAYILAN[kol]) for no in gecerli["Okul No"]]

    liste_imzasi = str(abs(hash(tuple(gecerli["Okul No"]))))
    risk_df = st.data_editor(
        gecerli,
        hide_index=True,
        num_rows="fixed",
        use_container_width=True,
        key=f"risk_{liste_imzasi}",
        disabled=["Ad", "Soyad", "Okul No"],
        column_config={
            "Dikkat Seviyesi": st.column_config.SelectboxColumn(options=list(DIKKAT.keys()), required=True),
            "Ek Risk": st.column_config.NumberColumn(min_value=0.0, max_value=10.0, step=0.5),
            "Şube ×": st.column_config.NumberColumn(min_value=0.0, max_value=3.0, step=0.1),
            "Numara ×": st.column_config.NumberColumn(min_value=0.0, max_value=3.0, step=0.1),
            "Not ×": st.column_config.NumberColumn(min_value=0.0, max_value=3.0, step=0.1),
            "Geçmiş ×": st.column_config.NumberColumn(
                min_value=0.0, max_value=3.0, step=0.1, help="Kopya geçmişi ve önceki komşuluk faktörlerini çarpar."),
            "Arkadaş ×": st.column_config.NumberColumn(min_value=0.0, max_value=3.0, step=0.1),
        },
    )
    for _, satir_r in risk_df.iterrows():
        depo[str(satir_r["Okul No"])] = {kol: satir_r[kol] for kol in RISK_KOLONLAR}

# ---- Hero (veriler hazır olunca doldurulur)
salon_adet, kapasite = kapasite_hesapla(salonlar_df)
sube_sayisi = len({str(x) for x in ogrenci_df["Şube"].dropna() if str(x).strip()}) if "Şube" in ogrenci_df else 0
yetersiz = kapasite < len(gecerli)
hero_ph.markdown(
    "<div class='hero'><div class='eyebrow'>Akıllı sınav yerleştirme</div>"
    "<h1>Kimin yanına kim oturacak?</h1>"
    "<p>Öğrencileri, çevrelerindeki 8 komşuyla oluşan kopya riski en düşük olacak şekilde yerleştirir. "
    "Salonu, öğrencileri ve risk ayarlarını gir, planı tek tıkla oluştur.</p>"
    "<div class='pills'>"
    f"<div class='pill'><b>{len(gecerli)}</b>öğrenci</div>"
    f"<div class='pill'><b>{sube_sayisi}</b>şube</div>"
    f"<div class='pill'><b>{salon_adet}</b>salon</div>"
    f"<div class='pill {'bad' if yetersiz else ''}'><b>{kapasite}</b>koltuk{' · yetersiz!' if yetersiz else ''}</div>"
    "</div></div>",
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------
# 3) Oturma planı
# ----------------------------------------------------------------------
with sekme3:
    st.subheader("Oturma planını oluştur")
    if st.button("🚀 Planı Oluştur", type="primary"):
        ogrenciler = ogrencileri_hazirla(ogrenci_df, st.session_state["risk_deposu"])
        if not ogrenciler:
            st.error("Geçerli öğrenci bulunamadı.")
            st.stop()
        nolar = [o["no"] for o in ogrenciler]
        if len(nolar) != len(set(nolar)):
            st.warning("Tekrar eden okul numaraları var! Lütfen kontrol et.")

        salonlar = []
        for _, row in salonlar_df.iterrows():
            try:
                ad = str(row["Salon Adı"]).strip() or f"Salon {len(salonlar) + 1}"
                satir, sutun = int(row["Sıra (Satır) Sayısı"]), int(row["Sütun Sayısı"])
            except (ValueError, TypeError):
                continue
            kul = kullanilmayan_koltuklari_coz(row.get("Kullanılmayan Koltuklar"), satir, sutun)
            koltuklar, komsular = salonu_hazirla(satir, sutun, kul)
            if koltuklar:
                salonlar.append({"ad": ad, "satir": satir, "sutun": sutun, "koltuklar": koltuklar, "komsular": komsular})

        toplam_kap = sum(len(s["koltuklar"]) for s in salonlar)
        if toplam_kap < len(ogrenciler):
            st.error(f"Kapasite yetersiz: {len(ogrenciler)} öğrenci, {toplam_kap} koltuk. Salon veya sıra ekle.")
            st.stop()

        with st.spinner("En uygun yerleşim hesaplanıyor..."):
            gruplar = ogrencileri_salonlara_dagit(ogrenciler, [len(s["koltuklar"]) for s in salonlar], int(seed))
            sonuclar = []
            for salon, grup in zip(salonlar, gruplar):
                if not grup:
                    continue
                risk = risk_matrisi(grup, ayar)
                atama, riskler, komsular_w = yerlestir(
                    grup, salon["koltuklar"], salon["komsular"], risk, ayar, int(iterasyon), int(seed)
                )
                sonuclar.append((salon, grup, atama, riskler, komsular_w, risk))
        st.session_state["sonuclar"] = sonuclar
        st.session_state["sonuc_ayar"] = dict(ayar)
        st.session_state["sonuc_esik"] = esik

    sonuclar = st.session_state.get("sonuclar")
    if sonuclar:
        sonuc_ayar = st.session_state["sonuc_ayar"]
        sonuc_esik = st.session_state.get("sonuc_esik", esik)
        tablo, riskli_ciftler = [], []

        st.markdown(
            "<div class='legend'><span><i style='background:#2E9E5B'></i>düşük risk</span>"
            "<span><i style='background:#BFA21A'></i>orta</span>"
            "<span><i style='background:#E08A2B'></i>yüksek</span>"
            "<span><i style='background:#D64545'></i>çok yüksek</span>"
            "<span>⚠️ kopya geçmişi var</span><span>👁 yüksek dikkat</span></div>",
            unsafe_allow_html=True,
        )

        for salon, grup, atama, riskler, komsular_w, risk in sonuclar:
            st.markdown(f"#### 🏫 {salon['ad']} <span style='font-weight:400;opacity:.65;font-size:.9rem'>· {len(grup)} öğrenci / {len(salon['koltuklar'])} koltuk</span>", unsafe_allow_html=True)
            st.markdown(
                salon_html(salon["satir"], salon["sutun"], salon["koltuklar"], atama, grup, riskler, sonuc_esik),
                unsafe_allow_html=True,
            )
            for p, s in enumerate(atama):
                if s < 0:
                    continue
                o = grup[s]
                r, c = salon["koltuklar"][p]
                komsu_nolar = sorted({grup[atama[q]]["no"] for q, _ in komsular_w[p] if atama[q] >= 0})
                tablo.append(
                    {
                        "Salon": salon["ad"], "Sıra (Satır)": r + 1, "Sütun": c + 1,
                        "Ad Soyad": f"{o['ad']} {o['soyad']}", "Okul No": o["no"], "Şube": o["sube"],
                        "Kopya Geçmişi": o["kopya"], "Koltuk Riski": round(riskler[p], 2),
                        "Komşular (Okul No)": ";".join(komsu_nolar),
                    }
                )
                for q, w in komsular_w[p]:
                    t = atama[q]
                    if t >= 0 and t > s:
                        detay, toplam = cift_risk_detay(o, grup[t], sonuc_ayar)
                        if toplam > 0:
                            neden = ", ".join(f"{k} ({v * w:.1f})" for k, v in sorted(detay.items(), key=lambda x: -x[1]))
                            riskli_ciftler.append(
                                (w * toplam, salon["ad"], f"{o['ad']} {o['soyad']} ({o['no']})",
                                 f"{grup[t]['ad']} {grup[t]['soyad']} ({grup[t]['no']})", neden)
                            )
            st.markdown("")

        df_sonuc = pd.DataFrame(tablo).sort_values(["Salon", "Sıra (Satır)", "Sütun"])
        toplam_risk = sum(sum(r) for _, _, _, r, _, _ in sonuclar) / 2

        sinif_sayilari = [0, 0, 0, 0]
        for salon, grup, atama, riskler, komsular_w, risk in sonuclar:
            for p, s_ in enumerate(atama):
                if s_ >= 0:
                    sinif_sayilari[sinif_no(min(riskler[p] / sonuc_esik, 1.0) if sonuc_esik > 0 else 0)] += 1
        st.markdown(
            "<div class='statgrid'>"
            f"<div class='stat'><div class='l'>Yerleşen öğrenci</div><div class='v'>{len(df_sonuc)}</div></div>"
            f"<div class='stat'><div class='l'>Salon</div><div class='v'>{len(sonuclar)}</div></div>"
            f"<div class='stat'><div class='l'>Toplam risk puanı</div><div class='v'>{toplam_risk:.1f}</div></div>"
            f"<div class='stat red'><div class='l'>Kırmızı koltuk</div><div class='v'>{sinif_sayilari[3]}</div></div>"
            "</div>",
            unsafe_allow_html=True,
        )
        etiketler = ["Düşük risk", "Orta", "Yüksek", "Çok yüksek"]
        toplam_koltuk = max(sum(sinif_sayilari), 1)
        satirlar = "".join(
            f"<div class='row'><div class='lab'>{etiketler[i]}</div>"
            f"<div class='trk'><i style='width:{sinif_sayilari[i] / toplam_koltuk * 100:.0f}%;background:{RENK_SINIFLARI[i][2]}'></i></div>"
            f"<div class='num'>{sinif_sayilari[i]}</div></div>"
            for i in range(4)
        )
        st.markdown(f"<div class='dist'><b>Koltuk riski dağılımı</b>{satirlar}</div>", unsafe_allow_html=True)

        st.markdown("#### ⚠️ Hâlâ yan yana kalan en riskli çiftler ve nedenleri")
        riskli = sorted(riskli_ciftler, reverse=True)[:10]
        if riskli:
            st.dataframe(
                pd.DataFrame(riskli, columns=["Risk", "Salon", "Öğrenci 1", "Öğrenci 2", "Neden riskli?"]).round(2),
                use_container_width=True, hide_index=True,
            )
        else:
            st.success("Riskli komşuluk kalmadı.")

        with st.expander("📋 Tam liste", expanded=False):
            st.dataframe(df_sonuc, use_container_width=True, hide_index=True)

        d1, d2 = st.columns(2)
        d1.download_button(
            "⬇️ Oturma planını indir (CSV)",
            df_sonuc.to_csv(index=False).encode("utf-8-sig"),
            "oturma_plani.csv", "text/csv", use_container_width=True,
        )
        d2.download_button(
            "⬇️ Komşuluk geçmişi (sonraki sınav için)",
            df_sonuc[["Okul No", "Komşular (Okul No)"]].to_csv(index=False).encode("utf-8-sig"),
            "komsuluk_gecmisi.csv", "text/csv", use_container_width=True,
        )
    else:
        st.info("Salonları ve öğrencileri ayarladıktan sonra **Planı Oluştur** butonuna bas.")

# ----------------------------------------------------------------------
# 4) Rehber
# ----------------------------------------------------------------------
with sekme4:
    st.subheader("Risk puanı nasıl çalışıyor?")
    st.markdown(
        """
**Temel fikir:** Program her öğrenci çifti için "bunlar yan yana otururlarsa ne kadar riskli?" diye bir **ceza puanı** hesaplar.
Sonra herkesi, toplam ceza puanı en düşük olacak şekilde yerleştirmeye çalışır.

**Puan nereden geliyor?**
1. Sol paneldeki **genel puanlar** (örn. aynı şube = 4). Bunlar herkese aynı uygulanır.
2. **Öğrenci tablosundaki bilgiler** (şube, numara, not, geçmiş, arkadaşlar). Bu bilgiler çiftin hangi faktörlere takıldığını belirler.
3. **Öğrenci bazlı ayarlar** (isteğe bağlı). Belirli bir öğrenci için faktörleri büyütür veya küçültür.

**Önemli:** Puanlar bir olasılık veya yüzde değildir. Sadece faktörlerin birbirine göre önemini gösterir.
Tüm puanları aynı oranda büyütürsen plan değişmez. Ağırlıklar yaklaşık varsayımlardır, okulun deneyimine göre ayarlanmalıdır.

**Komşuluk yönü:** Yan, ön ve arka komşunun riski aynen, çapraz komşunun riski "çapraz ağırlık" ile çarpılarak sayılır.

**Örnek:** Ali ve Ayşe aynı şubede (4) ve numaraları ardışık (≈2.5) ise çift riski ≈ 6.5 olur.
Yan yana otururlarsa 6.5, çaprazda otururlarsa 6.5 × 0.7 ≈ 4.6 puan sayılır.
Ayşe'nin dikkat seviyesi "Yüksek" ise bu çiftin riski 1.5 ile çarpılır (≈ 9.8).

**Sınırlılıklar:** Sistem kopyayı kesin olarak önlemez, riski azaltır. Kopya geçmişi gibi bilgiler kişisel veridir;
dosyaları okul dışına çıkarma. Son karar ve gözetim öğretmendedir.
        """
    )
