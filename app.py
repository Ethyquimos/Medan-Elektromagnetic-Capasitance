# -*- coding: utf-8 -*-
"""
SIMULASI KAPASITANSI SALURAN TRANSMISI
Analisis Kapasitansi dan Charging Current pada Kawat Sejajar dan Kabel Koaksial

Proyek Akhir Medan Elektromagnetik (Hayt & Buck, Bab 6)
Pendidikan Teknik Elektro - Fakultas Teknik - Universitas Negeri Jakarta - Kelompok 4

Jalankan dengan:  streamlit run app.py
"""

import math

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# =============================================================================
# 1. KONSTANTA & KONFIGURASI
# =============================================================================
EPS0 = 8.854e-12  # permitivitas ruang hampa (F/m)

NAVY = "#0B1F3A"
ELECTRIC = "#1E6BFF"
ORANGE = "#F5A524"
GRAY = "#6B7685"
LIGHT = "#F4F6FA"
BORDER = "#E3E8F0"
FONT = "Inter, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"

# Nama halaman (dipakai sebagai opsi navigasi sekaligus kunci router)
P_HOME = "⌂  Beranda"
P_PAR = "∥  Kawat Sejajar"
P_COX = "◎  Kabel Koaksial"
P_CMP = "⇄  Perbandingan"
PAGE_ORDER = [P_HOME, P_PAR, P_COX, P_CMP]

st.set_page_config(
    page_title="Simulasi Kapasitansi Saluran Transmisi",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =============================================================================
# 2. GAYA (CSS) - clean engineering dashboard
# =============================================================================
st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stMarkdown, button, input, textarea {{ font-family: {FONT}; }}
.block-container {{ padding-top: 2.2rem; padding-bottom: 2.5rem; max-width: 1200px; }}
#MainMenu, footer {{ visibility: hidden; }}
[data-testid="stSidebar"] {{ border-right: 1px solid {BORDER}; }}
[data-testid="stSidebar"] .block-container {{ padding-top: 1.5rem; }}

/* header halaman */
.pagehead {{ border-bottom: 1px solid {BORDER}; padding-bottom: .8rem; margin-bottom: .6rem; }}
.pagehead .crumb {{ color: {GRAY}; font-size: .72rem; letter-spacing: .09em; text-transform: uppercase; font-weight: 500; }}
.pagehead .ttl {{ color: {NAVY}; font-size: 1.5rem; font-weight: 650; margin-top: .15rem; line-height: 1.25; }}
.pagehead .sub {{ color: {GRAY}; font-size: .88rem; margin-top: .15rem; }}

/* judul seksi bernomor */
.sec {{ display: flex; align-items: center; gap: .6rem; color: {NAVY}; font-weight: 600; font-size: .98rem; margin: 1.7rem 0 .65rem 0; }}
.sec span {{ background: {NAVY}; color: white; min-width: 22px; height: 22px; border-radius: 6px;
             text-align: center; font-size: .72rem; line-height: 22px; font-weight: 600; }}

/* kartu hasil */
.card {{ background: white; border: 1px solid {BORDER}; border-radius: 12px; padding: .8rem 1rem; }}
.card .lbl {{ color: {GRAY}; font-size: .72rem; text-transform: uppercase; letter-spacing: .06em; font-weight: 500; }}
.card .val {{ color: {NAVY}; font-size: 1.4rem; font-weight: 650; margin-top: .2rem; }}
.card .sub {{ color: {GRAY}; font-size: .74rem; margin-top: .1rem; font-family: ui-monospace, Menlo, Consolas, monospace; }}
.card.accent {{ border-top: 3px solid {ELECTRIC}; }}

/* kartu fitur beranda */
.fcard .ico {{ width: 46px; height: 46px; border-radius: 10px; background: {LIGHT};
               display: flex; align-items: center; justify-content: center; margin-bottom: .7rem; }}
.fcard .ct {{ color: {NAVY}; font-weight: 600; font-size: 1.02rem; }}
.fcard .cd {{ color: {GRAY}; font-size: .86rem; margin: .25rem 0 .7rem 0; min-height: 2.6em; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ border-radius: 12px; }}

.svgbox {{ background: white; border: 1px solid {BORDER}; border-radius: 12px; padding: .4rem; }}
.svgbox svg {{ width: 100%; height: auto; }}
.minilbl {{ color: {NAVY}; font-weight: 600; font-size: .9rem; margin-bottom: .3rem; }}
.brand {{ color: {NAVY}; font-weight: 700; font-size: 1.05rem; line-height: 1.2; }}
.brand small {{ display: block; color: {GRAY}; font-weight: 400; font-size: .72rem; margin-top: .2rem; }}
.sidefoot {{ color: {GRAY}; font-size: .72rem; line-height: 1.5; }}
</style>
""",
    unsafe_allow_html=True,
)

# =============================================================================
# 3. FUNGSI FISIKA (semua dalam satuan SI) - TIDAK DIUBAH
# =============================================================================
def cap_per_length(model, p):
    """Kapasitansi per satuan panjang C' (F/m).
    parallel : C' = pi*eps / arccosh(D / 2r)
    coaxial  : C' = 2*pi*eps / ln(b / a)
    Mendukung nilai skalar maupun array NumPy.
    """
    eps = EPS0 * p["er"]
    if model == "parallel":
        return np.pi * eps / np.arccosh(p["D"] / (2.0 * p["r"]))
    return 2.0 * np.pi * eps / np.log(p["b"] / p["a"])


def total_cap(model, p):
    """Kapasitansi total C = C' x L (F)."""
    return cap_per_length(model, p) * p["L"]


def charging_current(model, p):
    """Arus pengisian Ic = 2*pi*f*C*V (A, nilai rms jika V rms)."""
    return 2.0 * np.pi * p["f"] * total_cap(model, p) * p["V"]


def sci(x, unit="", digits=4):
    """Notasi ilmiah, mis. 6.0123e-12 F/m."""
    return f"{x:.{digits}e} {unit}".strip()


def eng(x, unit):
    """Format dengan awalan SI (pF, nF, uF, mA, A, kA ...)."""
    if x == 0 or not np.isfinite(x):
        return f"{x} {unit}"
    prefixes = [(1e9, "G"), (1e6, "M"), (1e3, "k"), (1, ""), (1e-3, "m"),
                (1e-6, "µ"), (1e-9, "n"), (1e-12, "p"), (1e-15, "f")]
    for f, s in prefixes:
        if abs(x) >= f:
            return f"{x / f:.4g} {s}{unit}"
    return sci(x, unit)


# =============================================================================
# 4. KOMPONEN UI UMUM
# =============================================================================
def card(label, value, sub="", accent=False):
    cls = "card accent" if accent else "card"
    return (f'<div class="{cls}"><div class="lbl">{label}</div>'
            f'<div class="val">{value}</div><div class="sub">{sub}</div></div>')


def page_header(title, sub=""):
    st.markdown(
        f'<div class="pagehead"><div class="crumb">Simulasi Kapasitansi Saluran Transmisi</div>'
        f'<div class="ttl">{title}</div>' + (f'<div class="sub">{sub}</div>' if sub else "") + '</div>',
        unsafe_allow_html=True)


def section(n, title):
    st.markdown(f'<div class="sec"><span>{n}</span>{title}</div>', unsafe_allow_html=True)


def navigate(page):
    """Callback navigasi (dipakai tombol di Beranda)."""
    st.session_state["nav"] = page


# Ikon teknis sederhana (SVG garis) untuk kartu fitur
def _icon(inner):
    return (f'<svg width="30" height="30" viewBox="0 0 32 32" fill="none" stroke="{ELECTRIC}" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">{inner}</svg>')


ICONS = {
    "parallel": _icon('<circle cx="9" cy="16" r="5"/><circle cx="23" cy="16" r="5"/><path d="M14 16h4" stroke-dasharray="1.5 2.5"/>'),
    "coax": _icon('<circle cx="16" cy="16" r="13"/><circle cx="16" cy="16" r="7"/><circle cx="16" cy="16" r="2" fill="#1E6BFF"/>'),
    "field": _icon('<circle cx="6" cy="16" r="3"/><circle cx="26" cy="16" r="3"/><path d="M9 14c5-7 9-7 14 0M9 18c5 7 9 7 14 0M9 16h14"/>'),
    "compare": _icon('<path d="M5 27V15M13 27V6M21 27V19M29 27V11" /><path d="M3 27h28"/>'),
}


# =============================================================================
# 5. VISUALISASI SVG (geometri penampang)
# =============================================================================
def svg_parallel(r_m, D_m):
    """SVG dua kawat sejajar (penampang). Skala mengikuti r dan D."""
    W, H, cy = 760, 320, 165
    s = 480.0 / (D_m + 2 * r_m)          # piksel per meter
    rp = max(r_m * s, 7.0)                # jari-jari piksel (minimal agar terlihat)
    dp = D_m * s
    x1, x2 = 380 - dp / 2, 380 + dp / 2
    tiny = r_m * s < 7.0
    el = []
    el.append(f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="Arial, sans-serif">')
    el.append('<defs><marker id="ar" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">'
              f'<path d="M0,0 L6,3 L0,6 z" fill="{ORANGE}"/></marker></defs>')
    el.append(f'<rect width="{W}" height="{H}" fill="#FFFFFF" rx="10"/>')
    # garis medan listrik (kurva sederhana dari konduktor + ke konduktor -)
    for phi in (-62, -42, -22, 0, 22, 42, 62):
        a = np.radians(phi)
        sx, sy = x1 + rp * np.cos(a), cy + rp * np.sin(a)
        ex, ey = x2 - rp * np.cos(a), cy + rp * np.sin(a)
        bulge = np.sin(a) * dp * 0.55
        el.append(f'<path d="M{sx:.1f},{sy:.1f} Q{(x1+x2)/2:.1f},{cy+bulge*1.0:.1f} {ex:.1f},{ey:.1f}" '
                  f'fill="none" stroke="{ORANGE}" stroke-width="1.6" stroke-dasharray="5 3" marker-end="url(#ar)"/>')
    # konduktor
    el.append(f'<circle cx="{x1:.1f}" cy="{cy}" r="{rp:.1f}" fill="{ELECTRIC}" stroke="{NAVY}" stroke-width="2"/>')
    el.append(f'<circle cx="{x2:.1f}" cy="{cy}" r="{rp:.1f}" fill="#7A8699" stroke="{NAVY}" stroke-width="2"/>')
    el.append(f'<text x="{x1:.1f}" y="{cy+4}" text-anchor="middle" font-size="13" fill="white" font-weight="bold">+</text>')
    el.append(f'<text x="{x2:.1f}" y="{cy+4}" text-anchor="middle" font-size="13" fill="white" font-weight="bold">−</text>')
    # jari-jari r
    el.append(f'<line x1="{x1:.1f}" y1="{cy}" x2="{x1 - rp*0.7071:.1f}" y2="{cy - rp*0.7071:.1f}" stroke="{NAVY}" stroke-width="1.5"/>')
    el.append(f'<text x="{x1 - rp - 6:.1f}" y="{cy - rp - 8:.1f}" text-anchor="end" font-size="13" fill="{NAVY}">r = {r_m*1000:.4g} mm</text>')
    # jarak D
    yd = cy + max(rp, 60) + 40
    yd = min(yd, H - 55)
    el.append(f'<line x1="{x1:.1f}" y1="{yd}" x2="{x2:.1f}" y2="{yd}" stroke="{NAVY}" stroke-width="1.5"/>')
    for x in (x1, x2):
        el.append(f'<line x1="{x:.1f}" y1="{cy + rp:.1f}" x2="{x:.1f}" y2="{yd + 6}" stroke="{GRAY}" stroke-width="1" stroke-dasharray="3 3"/>')
    el.append(f'<text x="380" y="{yd + 20}" text-anchor="middle" font-size="14" fill="{NAVY}" font-weight="bold">D = {D_m*1000:.4g} mm (jarak antar pusat)</text>')
    # label
    el.append(f'<text x="{x1:.1f}" y="30" text-anchor="middle" font-size="13" fill="{ELECTRIC}" font-weight="bold">Konduktor 1 (+V/2)</text>')
    el.append(f'<text x="{x2:.1f}" y="30" text-anchor="middle" font-size="13" fill="#4D586B" font-weight="bold">Konduktor 2 (−V/2)</text>')
    el.append(f'<text x="380" y="{H-8}" text-anchor="middle" font-size="11" fill="{GRAY}">Garis oranye = ilustrasi garis medan listrik (E) dari + ke −'
              f'{" | jari-jari digambar dengan ukuran minimum agar terlihat" if tiny else ""}</text>')
    el.append('</svg>')
    return "".join(el)


def svg_coax(a_m, b_m):
    """SVG penampang kabel koaksial. Skala mengikuti perbandingan a : b."""
    W, H, cx, cy = 760, 320, 380, 150
    R = 118.0                              # piksel untuk jari-jari b
    ap = max(a_m / b_m * R, 6.0)
    tiny = a_m / b_m * R < 6.0
    shell = 16.0                           # tebal selubung (ilustrasi)
    el = []
    el.append(f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="Arial, sans-serif">')
    el.append(f'<rect width="{W}" height="{H}" fill="#FFFFFF" rx="10"/>')
    el.append(f'<circle cx="{cx}" cy="{cy}" r="{R + shell}" fill="#7A8699" stroke="{NAVY}" stroke-width="2"/>')
    el.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="#CFE0FF" stroke="{NAVY}" stroke-width="2"/>')
    # garis medan radial
    for k in range(16):
        t = 2 * np.pi * k / 16
        el.append(f'<line x1="{cx + ap*np.cos(t):.1f}" y1="{cy + ap*np.sin(t):.1f}" '
                  f'x2="{cx + R*np.cos(t):.1f}" y2="{cy + R*np.sin(t):.1f}" stroke="{ORANGE}" stroke-width="1.3" stroke-dasharray="4 3"/>')
    el.append(f'<circle cx="{cx}" cy="{cy}" r="{ap:.1f}" fill="{ELECTRIC}" stroke="{NAVY}" stroke-width="2"/>')
    # ukuran a dan b
    el.append(f'<line x1="{cx}" y1="{cy}" x2="{cx + ap:.1f}" y2="{cy}" stroke="white" stroke-width="2"/>')
    el.append(f'<text x="{cx + ap/2:.1f}" y="{cy - 5}" text-anchor="middle" font-size="12" fill="white" font-weight="bold">a</text>')
    el.append(f'<line x1="{cx}" y1="{cy}" x2="{cx + R*np.cos(-0.9):.1f}" y2="{cy + R*np.sin(-0.9):.1f}" stroke="{NAVY}" stroke-width="1.5"/>')
    el.append(f'<text x="{cx + R*np.cos(-0.9)*0.6 + 8:.1f}" y="{cy + R*np.sin(-0.9)*0.6 - 4:.1f}" font-size="13" fill="{NAVY}" font-weight="bold">b</text>')
    # label bagian
    lx = cx + R + shell + 30
    el.append(f'<line x1="{cx + R + shell*0.5:.1f}" y1="{cy - 70}" x2="{lx - 5}" y2="{cy - 70}" stroke="{GRAY}"/>')
    el.append(f'<text x="{lx}" y="{cy - 66}" font-size="13" fill="{NAVY}">Selubung konduktor luar</text>')
    el.append(f'<line x1="{cx + R*0.8:.1f}" y1="{cy + 10}" x2="{lx - 5}" y2="{cy + 10}" stroke="{GRAY}"/>')
    el.append(f'<text x="{lx}" y="{cy + 14}" font-size="13" fill="{NAVY}">Dielektrik (isolasi)</text>')
    el.append(f'<line x1="{cx + ap*0.7:.1f}" y1="{cy + ap*0.7:.1f}" x2="{lx - 5}" y2="{cy + 80}" stroke="{GRAY}"/>')
    el.append(f'<text x="{lx}" y="{cy + 84}" font-size="13" fill="{NAVY}">Konduktor inti</text>')
    el.append(f'<text x="30" y="40" font-size="14" fill="{NAVY}" font-weight="bold">a = {a_m*1000:.4g} mm</text>')
    el.append(f'<text x="30" y="62" font-size="14" fill="{NAVY}" font-weight="bold">b = {b_m*1000:.4g} mm</text>')
    el.append(f'<text x="30" y="84" font-size="12" fill="{GRAY}">b/a = {b_m/a_m:.4g}</text>')
    el.append(f'<text x="380" y="{H-8}" text-anchor="middle" font-size="11" fill="{GRAY}">Garis oranye = ilustrasi garis medan listrik radial; tebal selubung hanya ilustrasi'
              f'{" | a digambar minimum agar terlihat" if tiny else ""}</text>')
    el.append('</svg>')
    return "".join(el)


def show_svg(svg):
    st.markdown(f'<div class="svgbox">{svg}</div>', unsafe_allow_html=True)


# =============================================================================
# 6. VISUALISASI MEDAN LISTRIK & EKIPOTENSIAL (Plotly, solusi analitik)
# =============================================================================
def _field_layout(fig, hx, hy):
    fig.update_layout(
        template="plotly_white", height=480, margin=dict(l=10, r=10, t=10, b=10),
        font=dict(family=FONT), showlegend=False,
        xaxis=dict(title="x (mm)", range=[-hx * 1e3, hx * 1e3], zeroline=False),
        yaxis=dict(title="y (mm)", range=[-hy * 1e3, hy * 1e3], zeroline=False, scaleanchor="x", scaleratio=1),
    )
    return fig


def _contour(xs, ys, z, name):
    return go.Contour(
        x=xs * 1e3, y=ys * 1e3, z=z, ncontours=14, connectgaps=False,
        contours=dict(coloring="lines", showlabels=False), line=dict(width=1.5),
        colorscale=[[0, "#8FA3C0"], [0.5, "#4C7DE0"], [1, ELECTRIC]],
        colorbar=dict(title=name, thickness=12, len=0.8),
        hovertemplate="x=%{x:.3g} mm<br>y=%{y:.3g} mm<br>φ=%{z:.4g} V<extra></extra>",
    )


def field_fig(model, p):
    """Peta ekipotensial (kontur) dan garis medan listrik (oranye) dari solusi analitik.

    Kawat sejajar : konduktor 1 (+V/2) di x = -D/2, konduktor 2 (-V/2) di x = +D/2.
                    Model dua muatan garis di x = ∓c, c = sqrt((D/2)^2 - r^2):
                    phi = V/(4 arccosh(D/2r)) * ln( ((x-c)^2+y^2) / ((x+c)^2+y^2) )
    Koaksial      : phi(rho) = V ln(b/rho) / ln(b/a),  E radial.
    """
    fig = go.Figure()
    if model == "parallel":
        r, D, V = p["r"], p["D"], p["V"]
        c = math.sqrt(D * D / 4.0 - r * r)
        K = V / (4.0 * math.acosh(D / (2.0 * r)))
        hx, hy = D + r, 0.6 * D + r
        xs, ys = np.linspace(-hx, hx, 241), np.linspace(-hy, hy, 181)
        X, Y = np.meshgrid(xs, ys)
        A = (X - c) ** 2 + Y ** 2
        B = (X + c) ** 2 + Y ** 2
        Z = K * (np.log(A) - np.log(B))
        inside = (np.hypot(X + D / 2, Y) < r) | (np.hypot(X - D / 2, Y) < r)
        Z = np.where(inside, np.nan, Z)
        fig.add_trace(_contour(xs, ys, Z, "φ (V)"))

        def efield(x, y):
            a = (x - c) ** 2 + y ** 2
            b = (x + c) ** 2 + y ** 2
            ex = -K * (2 * (x - c) / a - 2 * (x + c) / b)
            ey = -K * (2 * y / a - 2 * y / b)
            return ex, ey

        # garis medan: integrasi RK2 dari permukaan konduktor + sampai konduktor - / batas
        for k in range(18):
            t = 2 * math.pi * (k + 0.5) / 18
            x, y = -D / 2 + 1.002 * r * math.cos(t), 1.002 * r * math.sin(t)
            xp, yp = [x * 1e3], [y * 1e3]
            for _ in range(2500):
                d1, d2 = math.hypot(x + D / 2, y), math.hypot(x - D / 2, y)
                h = max(min(0.15 * min(d1, d2), D / 300.0), D / 5000.0)
                ex, ey = efield(x, y)
                m = math.hypot(ex, ey)
                if m == 0 or not math.isfinite(m):
                    break
                xm, ym = x + 0.5 * h * ex / m, y + 0.5 * h * ey / m
                ex, ey = efield(xm, ym)
                m = math.hypot(ex, ey)
                if m == 0 or not math.isfinite(m):
                    break
                x, y = x + h * ex / m, y + h * ey / m
                xp.append(x * 1e3)
                yp.append(y * 1e3)
                if math.hypot(x - D / 2, y) <= r or abs(x) > hx or abs(y) > hy:
                    break
            fig.add_trace(go.Scatter(x=xp, y=yp, mode="lines", line=dict(color=ORANGE, width=1.4), hoverinfo="skip"))
        for xc, col in ((-D / 2, ELECTRIC), (D / 2, "#7A8699")):
            fig.add_shape(type="circle", xref="x", yref="y", x0=(xc - r) * 1e3, x1=(xc + r) * 1e3,
                          y0=-r * 1e3, y1=r * 1e3, fillcolor=col, line=dict(color=NAVY, width=1.5))
        return _field_layout(fig, hx, hy)

    # --- koaksial ---
    a, b, V = p["a"], p["b"], p["V"]
    hx = hy = 1.08 * b
    xs, ys = np.linspace(-hx, hx, 241), np.linspace(-hy, hy, 241)
    X, Y = np.meshgrid(xs, ys)
    rho = np.hypot(X, Y)
    Z = np.where((rho < a) | (rho > b), np.nan, V * np.log(b / np.maximum(rho, 1e-12)) / math.log(b / a))
    fig.add_trace(_contour(xs, ys, Z, "φ (V)"))
    for k in range(20):                      # garis medan radial a -> b
        t = 2 * math.pi * k / 20
        fig.add_trace(go.Scatter(x=[a * math.cos(t) * 1e3, b * math.cos(t) * 1e3],
                                 y=[a * math.sin(t) * 1e3, b * math.sin(t) * 1e3],
                                 mode="lines", line=dict(color=ORANGE, width=1.2), hoverinfo="skip"))
    fig.add_shape(type="circle", xref="x", yref="y", x0=-a * 1e3, x1=a * 1e3, y0=-a * 1e3, y1=a * 1e3,
                  fillcolor=ELECTRIC, line=dict(color=NAVY, width=1.5))
    fig.add_shape(type="circle", xref="x", yref="y", x0=-b * 1e3, x1=b * 1e3, y0=-b * 1e3, y1=b * 1e3,
                  line=dict(color=NAVY, width=2.5))
    return _field_layout(fig, hx, hy)


def viz_section(model, p):
    """Bagian 3 halaman simulasi: medan listrik/ekipotensial + geometri penampang."""
    t1, t2 = st.tabs(["Medan listrik & ekipotensial", "Geometri penampang"])
    with t1:
        if p["V"] <= 0:
            st.info("Tegangan V = 0 V sehingga tidak ada medan listrik untuk digambarkan.")
        else:
            st.plotly_chart(field_fig(model, p))
            st.caption("Kontur biru = ekipotensial (V); garis oranye = garis medan listrik E. "
                       "Solusi analitik model ideal; kontur dan medan mengikuti parameter input.")
    with t2:
        show_svg(svg_parallel(p["r"], p["D"]) if model == "parallel" else svg_coax(p["a"], p["b"]))


# =============================================================================
# 7. GRAFIK ANALISIS (Plotly) - logika tidak diubah
# =============================================================================
def make_fig(x, y, xt, yt, title, x0, y0):
    """Grafik garis + penanda titik operasi (parameter saat ini)."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=y, mode="lines", name="Hasil perhitungan",
                             line=dict(color=ELECTRIC, width=3)))
    fig.add_trace(go.Scatter(x=[x0], y=[y0], mode="markers", name="Parameter saat ini",
                             marker=dict(color=ORANGE, size=12, line=dict(color=NAVY, width=2))))
    fig.update_layout(title=dict(text=title, font=dict(size=14)), xaxis_title=xt, yaxis_title=yt,
                      template="plotly_white", height=380, margin=dict(l=10, r=10, t=50, b=10),
                      font=dict(family=FONT), legend=dict(orientation="h", y=-0.22), hovermode="x unified")
    return fig


def graphs(model, p):
    """Lima grafik analisis untuk model terpilih (semua dihitung dari persamaan)."""
    par = model == "parallel"
    k_far = "D" if par else "b"       # parameter jarak / jari-jari luar
    k_rad = "r" if par else "a"       # parameter jari-jari konduktor (dalam)
    n = 200

    def vary(key, arr):
        q = dict(p)
        q[key] = arr
        return q

    tabs = st.tabs(["Jarak/Jari-jari luar → C", "Jari-jari konduktor → C",
                    "Panjang → C total", "Frekuensi → Ic", "Tegangan → Ic"])

    # --- 1. jarak D (atau b) terhadap kapasitansi ---
    with tabs[0]:
        if par:
            x = np.linspace(2.02 * p["r"], max(6 * p["D"], 4 * p["r"]), n)
            name, xt = "Jarak antar pusat D (mm)", "D (mm)"
        else:
            x = np.linspace(1.02 * p["a"], max(5 * p["b"], 2 * p["a"]), n)
            name, xt = "Jari-jari dalam selubung b (mm)", "b (mm)"
        y = total_cap(model, vary(k_far, x)) * 1e9
        st.plotly_chart(make_fig(x * 1e3, y, xt, "C total (nF)", f"{name} terhadap kapasitansi total",
                                 p[k_far] * 1e3, total_cap(model, p) * 1e9))
        st.caption("Semakin besar " + ("D" if par else "b") + ", argumen " +
                   ("arccosh(D/2r)" if par else "ln(b/a)") +
                   " bertambah sehingga penyebut membesar dan C menurun (hubungan tidak linear). "
                   "Medan listrik harus 'menjangkau' jarak yang lebih jauh sehingga kemampuan menyimpan muatan per volt berkurang.")

    # --- 2. jari-jari konduktor ---
    with tabs[1]:
        if par:
            hi = min(0.98 * p["D"] / 2, 6 * p["r"])
            lo = max(0.05 * p["r"], 1e-5)
            xt, name = "r (mm)", "Jari-jari konduktor r"
        else:
            hi = min(0.98 * p["b"], 6 * p["a"])
            lo = max(0.05 * p["a"], 1e-5)
            xt, name = "a (mm)", "Jari-jari konduktor inti a"
        if hi <= lo:
            hi = lo * 1.5
        x = np.linspace(lo, hi, n)
        y = total_cap(model, vary(k_rad, x)) * 1e9
        st.plotly_chart(make_fig(x * 1e3, y, xt, "C total (nF)", f"{name} terhadap kapasitansi total",
                                 p[k_rad] * 1e3, total_cap(model, p) * 1e9))
        st.caption("Konduktor yang lebih besar mengecilkan " + ("arccosh(D/2r)" if par else "ln(b/a)") +
                   ", sehingga C naik. Konduktor lebih tebal berarti permukaan lebih luas dan celah dielektrik efektif lebih sempit.")

    # --- 3. panjang saluran ---
    with tabs[2]:
        x = np.linspace(0.05 * p["L"], 2.0 * p["L"], n)
        y = total_cap(model, vary("L", x)) * 1e9
        st.plotly_chart(make_fig(x / 1e3, y, "L (km)", "C total (nF)", "Panjang saluran terhadap kapasitansi total",
                                 p["L"] / 1e3, total_cap(model, p) * 1e9))
        st.caption("Karena C = C′ × L dan C′ konstan untuk geometri tetap, hubungannya linear: panjang dua kali lipat → kapasitansi total dua kali lipat.")

    # --- 4. frekuensi vs Ic ---
    with tabs[3]:
        x = np.linspace(1.0, max(2 * p["f"], 100.0), n)
        y = charging_current(model, vary("f", x))
        st.plotly_chart(make_fig(x, y, "f (Hz)", "Ic (A)", "Frekuensi terhadap arus pengisian",
                                 p["f"], charging_current(model, p)))
        st.caption("Ic = 2πfCV sehingga arus pengisian sebanding dengan frekuensi (reaktansi kapasitif Xc = 1/2πfC mengecil saat f naik).")

    # --- 5. tegangan vs Ic ---
    with tabs[4]:
        x = np.linspace(0.0, 2 * p["V"], n)
        y = charging_current(model, vary("V", x))
        st.plotly_chart(make_fig(x / 1e3, y, "V (kV)", "Ic (A)", "Tegangan terhadap arus pengisian",
                                 p["V"] / 1e3, charging_current(model, p)))
        st.caption("Ic = 2πfCV sehingga arus pengisian sebanding dengan tegangan untuk C dan f tetap (model linear, tanpa efek korona/rugi dielektrik).")


# =============================================================================
# 8. INPUT + VALIDASI - key widget & logika tidak diubah
# =============================================================================
def inputs_parallel(prefix="par", show_common=True, defaults=None):
    """Input kawat sejajar (dikonversi ke SI). Mengembalikan (dict, daftar_error)."""
    d = dict(r=10.0, D=1000.0, L=10.0, er=1.0006, V=110000.0, f=50.0)
    if defaults:
        d.update(defaults)
    c = st.columns(3)
    r = c[0].number_input("Jari-jari konduktor r (mm)", 0.01, 1000.0, d["r"], 0.5, key=f"{prefix}_r", format="%.3f")
    D = c[1].number_input("Jarak antar pusat D (mm)", 0.1, 100000.0, d["D"], 10.0, key=f"{prefix}_D", format="%.3f")
    er = c[2].number_input("Permitivitas relatif εr", 1.0, 100.0, d["er"], 0.1, key=f"{prefix}_er", format="%.4f")
    L = V = f = None
    if show_common:
        c2 = st.columns(3)
        L = c2[0].number_input("Panjang saluran L (km)", 0.001, 10000.0, d["L"], 1.0, key=f"{prefix}_L", format="%.3f")
        V = c2[1].number_input("Tegangan AC V (V)", 0.0, 2e6, d["V"], 1000.0, key=f"{prefix}_V", format="%.1f")
        f = c2[2].number_input("Frekuensi f (Hz)", 0.1, 100000.0, d["f"], 10.0, key=f"{prefix}_f", format="%.2f")
    err = []
    if D <= 2 * r:
        err.append(f"Syarat geometri tidak terpenuhi: D harus lebih besar dari 2r (D = {D:g} mm, 2r = {2*r:g} mm). "
                   "Jika tidak, konduktor saling bersentuhan/tumpang tindih dan arccosh(D/2r) tidak terdefinisi.")
    p = dict(r=r / 1e3, D=D / 1e3, er=er)
    if show_common:
        p.update(L=L * 1e3, V=V, f=f)
    return p, err


def inputs_coax(prefix="cox", show_common=True, defaults=None):
    d = dict(a=5.0, b=15.0, L=5.0, er=2.3, V=20000.0, f=50.0)
    if defaults:
        d.update(defaults)
    c = st.columns(3)
    a = c[0].number_input("Jari-jari konduktor dalam a (mm)", 0.01, 1000.0, d["a"], 0.5, key=f"{prefix}_a", format="%.3f")
    b = c[1].number_input("Jari-jari dalam konduktor luar b (mm)", 0.02, 2000.0, d["b"], 0.5, key=f"{prefix}_b", format="%.3f")
    er = c[2].number_input("Permitivitas relatif isolasi εr", 1.0, 100.0, d["er"], 0.1, key=f"{prefix}_er", format="%.4f")
    L = V = f = None
    if show_common:
        c2 = st.columns(3)
        L = c2[0].number_input("Panjang kabel L (km)", 0.001, 10000.0, d["L"], 1.0, key=f"{prefix}_L", format="%.3f")
        V = c2[1].number_input("Tegangan AC V (V)", 0.0, 2e6, d["V"], 1000.0, key=f"{prefix}_V", format="%.1f")
        f = c2[2].number_input("Frekuensi f (Hz)", 0.1, 100000.0, d["f"], 10.0, key=f"{prefix}_f", format="%.2f")
    err = []
    if b <= a:
        err.append(f"Syarat geometri tidak terpenuhi: b harus lebih besar dari a (a = {a:g} mm, b = {b:g} mm). "
                   "Jika b ≤ a, ln(b/a) ≤ 0 sehingga kapasitansi tidak bermakna fisik.")
    p = dict(a=a / 1e3, b=b / 1e3, er=er)
    if show_common:
        p.update(L=L * 1e3, V=V, f=f)
    return p, err


def show_errors(err):
    for e in err:
        st.error(e)
    if err:
        st.stop()


# =============================================================================
# 9. HASIL: KARTU & TABEL
# =============================================================================
def result_cards(model, p):
    cpl = cap_per_length(model, p)
    ct = total_cap(model, p)
    ic = charging_current(model, p)
    xc = 1.0 / (2 * np.pi * p["f"] * ct) if ct > 0 else float("inf")
    c = st.columns(4)
    c[0].markdown(card("C′ per satuan panjang", eng(cpl, "F/m"), sci(cpl, "F/m")), unsafe_allow_html=True)
    c[1].markdown(card("C total", eng(ct, "F"), sci(ct, "F")), unsafe_allow_html=True)
    c[2].markdown(card("Arus pengisian Ic", eng(ic, "A"), sci(ic, "A"), accent=True), unsafe_allow_html=True)
    c[3].markdown(card("Reaktansi kapasitif Xc", eng(xc, "Ω"), "Xc = 1 / (2πfC)"), unsafe_allow_html=True)
    return cpl, ct, ic


def result_table(model, p, cpl, ct, ic):
    if model == "parallel":
        geo = [("Jari-jari konduktor r", f"{p['r']*1e3:g} mm"), ("Jarak antar pusat D", f"{p['D']*1e3:g} mm"),
               ("D / 2r", f"{p['D']/(2*p['r']):.5g}"), ("arccosh(D/2r)", f"{np.arccosh(p['D']/(2*p['r'])):.6g}")]
    else:
        geo = [("Jari-jari konduktor dalam a", f"{p['a']*1e3:g} mm"), ("Jari-jari dalam konduktor luar b", f"{p['b']*1e3:g} mm"),
               ("b / a", f"{p['b']/p['a']:.5g}"), ("ln(b/a)", f"{np.log(p['b']/p['a']):.6g}")]
    params = geo + [("Permitivitas relatif εr", f"{p['er']:g}"), ("ε = ε0·εr", sci(EPS0 * p["er"], "F/m")),
                    ("Panjang L", f"{p['L']/1e3:g} km"), ("Tegangan V", f"{p['V']:g} V"), ("Frekuensi f", f"{p['f']:g} Hz")]
    xc = 1.0 / (2 * np.pi * p["f"] * ct) if ct > 0 else float("inf")
    results = [("C′", sci(cpl, "F/m")), ("C total", sci(ct, "F")), ("Xc = 1/(2πfC)", sci(xc, "Ω")), ("Ic = 2πfCV", sci(ic, "A"))]
    c1, c2 = st.columns([1.35, 1])
    with c1:
        st.markdown('<div class="minilbl">Parameter dan besaran turunan</div>', unsafe_allow_html=True)
        st.dataframe(pd.DataFrame(params, columns=["Besaran", "Nilai"]), hide_index=True)
    with c2:
        st.markdown('<div class="minilbl">Hasil (SI)</div>', unsafe_allow_html=True)
        st.dataframe(pd.DataFrame(results, columns=["Besaran", "Nilai"]), hide_index=True)


# =============================================================================
# 10. EXPANDER ASUMSI & PERSAMAAN (menggantikan halaman Teori)
# =============================================================================
def model_expander(model):
    with st.expander("Model, persamaan, dan asumsi", expanded=False):
        st.markdown("Dengan ε = ε₀·εr, ε₀ = 8,854 × 10⁻¹² F/m, dan semua perhitungan dalam satuan SI.")
        if model == "parallel":
            st.latex(r"C' = \frac{\pi\varepsilon}{\cosh^{-1}\!\left(\dfrac{D}{2r}\right)}\ \text{(F/m)},\quad D>2r")
        else:
            st.latex(r"C' = \frac{2\pi\varepsilon}{\ln(b/a)}\ \text{(F/m)},\quad b>a")
        st.latex(r"C = C'\,L,\qquad X_C=\frac{1}{2\pi f C},\qquad I_c = 2\pi f\,C\,V")
        common = (
            "- Hasil adalah **simulasi analitik**, bukan pengukuran eksperimen.\n"
            "- Konduktor silindris lurus, panjang, dianggap konduktor sempurna; efek ujung diabaikan.\n"
            "- Dielektrik homogen, isotropik, linear, tanpa rugi; tanpa korona.\n"
            "- V adalah tegangan rms antarkonduktor; C dianggap tetap terhadap f dan V.\n")
        if model == "parallel":
            extra = (
                "- Dua konduktor identik; kapasitansi dihitung **antar kedua konduktor**. Pengaruh tanah, kawat tanah, "
                "dan fasa lain tidak dimodelkan. Pada saluran tiga fasa nyata, kapasitansi ke netral dan arus pengisian per fasa "
                "dihitung dengan model berbeda.\n"
                "- Persamaan arccosh bersifat eksak untuk dua silinder sejajar; untuk D ≫ r mendekati C′ ≈ πε / ln(D/r). "
                "Pada D/r < 10 efek kedekatan (distribusi muatan tidak merata) sudah tercakup dalam bentuk arccosh.\n"
                "- Peta medan memakai model dua muatan garis pada x = ∓√((D/2)² − r²).\n")
        else:
            extra = (
                "- Selubung luar silinder konsentris; panjang kabel jauh lebih besar dari b.\n"
                "- Tebal selubung pada gambar geometri hanya ilustrasi. Peta medan: E radial, φ(ρ) = V·ln(b/ρ)/ln(b/a).\n")
        st.markdown(common + extra)


# =============================================================================
# 11. HALAMAN-HALAMAN
# =============================================================================
def page_home():
    page_header("Dashboard", "Pilih modul simulasi")

    def feature(col, icon, title, desc, buttons):
        with col:
            with st.container(border=True):
                st.markdown(f'<div class="fcard"><div class="ico">{ICONS[icon]}</div>'
                            f'<div class="ct">{title}</div><div class="cd">{desc}</div></div>',
                            unsafe_allow_html=True)
                bc = st.columns(len(buttons))
                for i, (label, target, key) in enumerate(buttons):
                    bc[i].button(label, key=key, on_click=navigate, args=(target,))

    row1 = st.columns(2)
    feature(row1[0], "parallel", "Parallel Wire Simulation",
            "Kapasitansi, arus pengisian, dan reaktansi dua konduktor sejajar pada saluran udara.",
            [("Buka simulasi", P_PAR, "home_par")])
    feature(row1[1], "coax", "Coaxial Cable Simulation",
            "Kapasitansi dan arus pengisian kabel koaksial bawah tanah dengan isolasi dielektrik.",
            [("Buka simulasi", P_COX, "home_cox")])
    st.write("")
    row2 = st.columns(2)
    feature(row2[0], "field", "Electric Field Visualization",
            "Peta ekipotensial dan garis medan listrik yang mengikuti parameter geometri.",
            [("Kawat sejajar", P_PAR, "home_fld_par"), ("Koaksial", P_COX, "home_fld_cox")])
    feature(row2[1], "compare", "Model Comparison",
            "Bandingkan kapasitansi dan arus pengisian kedua konfigurasi dengan L, V, f yang sama.",
            [("Buka perbandingan", P_CMP, "home_cmp")])


def page_parallel():
    page_header("Simulasi Kawat Sejajar (Parallel Wire)",
                "Dua konduktor sejajar dalam dielektrik homogen · C′ = πε / arccosh(D/2r)")
    model_expander("parallel")

    section(1, "Parameter input")
    with st.container(border=True):
        p, err = inputs_parallel("par")
    show_errors(err)
    if p["D"] < 3 * p["r"]:
        st.warning("D hanya sedikit lebih besar dari 2r (konduktor sangat berdekatan); model tetap valid secara matematis, "
                   "tetapi nilai kapasitansi sangat sensitif terhadap D.")

    section(2, "Hasil perhitungan utama")
    cpl, ct, ic = result_cards("parallel", p)

    section(3, "Visualisasi medan listrik")
    viz_section("parallel", p)

    section(4, "Rincian perhitungan")
    result_table("parallel", p, cpl, ct, ic)

    section(5, "Grafik analisis")
    graphs("parallel", p)


def page_coax():
    page_header("Simulasi Kabel Koaksial (Coaxial Cable)",
                "Konduktor inti dan selubung konsentris · C′ = 2πε / ln(b/a)")
    model_expander("coaxial")

    section(1, "Parameter input")
    with st.container(border=True):
        p, err = inputs_coax("cox")
    show_errors(err)

    section(2, "Hasil perhitungan utama")
    cpl, ct, ic = result_cards("coaxial", p)

    section(3, "Visualisasi medan listrik")
    viz_section("coaxial", p)

    section(4, "Rincian perhitungan")
    result_table("coaxial", p, cpl, ct, ic)

    section(5, "Grafik analisis")
    graphs("coaxial", p)


def page_compare():
    page_header("Perbandingan (Comparison)",
                "Kawat sejajar vs kabel koaksial dengan panjang, tegangan, dan frekuensi yang sama")
    with st.expander("Asumsi perbandingan", expanded=False):
        st.markdown(
            "- Keduanya model ideal analitik (bukan pengukuran): dielektrik homogen tanpa rugi, efek ujung diabaikan.\n"
            "- V pada kawat sejajar adalah tegangan antarkonduktor; pada koaksial adalah tegangan inti terhadap selubung.\n"
            "- Kesimpulan hanya berlaku untuk nilai parameter yang dimasukkan; tidak ada konfigurasi yang selalu lebih besar.")

    section(1, "Parameter input")
    with st.container(border=True):
        st.markdown('<div class="minilbl">Parameter bersama</div>', unsafe_allow_html=True)
        c0 = st.columns(3)
        L = c0[0].number_input("Panjang L (km) — sama untuk keduanya", 0.001, 10000.0, 5.0, 1.0, key="cmp_L", format="%.3f")
        V = c0[1].number_input("Tegangan AC V (V)", 0.0, 2e6, 20000.0, 1000.0, key="cmp_V", format="%.1f")
        f = c0[2].number_input("Frekuensi f (Hz)", 0.1, 100000.0, 50.0, 10.0, key="cmp_f", format="%.2f")
    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.markdown('<div class="minilbl">Kawat sejajar</div>', unsafe_allow_html=True)
            pp, e1 = inputs_parallel("cmpp", show_common=False, defaults=dict(r=10.0, D=500.0, er=1.0006))
    with col2:
        with st.container(border=True):
            st.markdown('<div class="minilbl">Kabel koaksial</div>', unsafe_allow_html=True)
            pc, e2 = inputs_coax("cmpc", show_common=False, defaults=dict(a=5.0, b=15.0, er=2.3))
    show_errors(e1 + e2)
    for p in (pp, pc):
        p.update(L=L * 1e3, V=V, f=f)

    cp, cc = cap_per_length("parallel", pp), cap_per_length("coaxial", pc)
    tp, tc = total_cap("parallel", pp), total_cap("coaxial", pc)
    ip, ic = charging_current("parallel", pp), charging_current("coaxial", pc)

    section(2, "Perbandingan hasil")
    k = st.columns(4)
    k[0].markdown(card("C total · kawat sejajar", eng(tp, "F"), sci(tp, "F")), unsafe_allow_html=True)
    k[1].markdown(card("C total · koaksial", eng(tc, "F"), sci(tc, "F")), unsafe_allow_html=True)
    k[2].markdown(card("Ic · kawat sejajar", eng(ip, "A"), sci(ip, "A"), accent=True), unsafe_allow_html=True)
    k[3].markdown(card("Ic · koaksial", eng(ic, "A"), sci(ic, "A"), accent=True), unsafe_allow_html=True)
    st.write("")
    df = pd.DataFrame({
        "Jenis penghantar": ["Kawat sejajar", "Kabel koaksial"],
        "C′ (F/m)": [sci(cp), sci(cc)],
        "C total (F)": [sci(tp), sci(tc)],
        "Arus pengisian Ic (A)": [sci(ip), sci(ic)],
        "Parameter geometris": [
            f"r = {pp['r']*1e3:g} mm, D = {pp['D']*1e3:g} mm, εr = {pp['er']:g}",
            f"a = {pc['a']*1e3:g} mm, b = {pc['b']*1e3:g} mm, εr = {pc['er']:g}"],
    })
    st.dataframe(df, hide_index=True)

    section(3, "Grafik perbandingan")
    fig = go.Figure()
    fig.add_bar(x=["Kawat sejajar", "Kabel koaksial"], y=[tp * 1e9, tc * 1e9], marker_color=[ELECTRIC, NAVY],
                text=[eng(tp, "F"), eng(tc, "F")], textposition="outside")
    fig.update_layout(title=dict(text="Kapasitansi total", font=dict(size=14)), yaxis_title="C total (nF)",
                      template="plotly_white", height=340, margin=dict(l=10, r=10, t=50, b=10), font=dict(family=FONT))
    fig2 = go.Figure()
    fig2.add_bar(x=["Kawat sejajar", "Kabel koaksial"], y=[ip, ic], marker_color=[ELECTRIC, NAVY],
                 text=[eng(ip, "A"), eng(ic, "A")], textposition="outside")
    fig2.update_layout(title=dict(text="Arus pengisian", font=dict(size=14)), yaxis_title="Ic (A)",
                       template="plotly_white", height=340, margin=dict(l=10, r=10, t=50, b=10), font=dict(family=FONT))
    g1, g2 = st.columns(2)
    g1.plotly_chart(fig)
    g2.plotly_chart(fig2)

    # kesimpulan otomatis (mengikuti nilai, tanpa klaim umum)
    section(4, "Kesimpulan otomatis")
    if np.isclose(tp, tc, rtol=1e-3):
        txt = (f"Dengan parameter yang dimasukkan, kedua konfigurasi memiliki kapasitansi total yang hampir sama "
               f"(≈ {eng(tp, 'F')}).")
    else:
        big, small = ("kawat sejajar", "kabel koaksial") if tp > tc else ("kabel koaksial", "kawat sejajar")
        ratio = max(tp, tc) / min(tp, tc)
        txt = (f"Dengan parameter yang dimasukkan, **{big}** menghasilkan kapasitansi total lebih besar daripada **{small}** "
               f"(rasio ≈ {ratio:.3g}×; {eng(max(tp, tc), 'F')} berbanding {eng(min(tp, tc), 'F')}). "
               f"Arus pengisian mengikuti: {eng(ip, 'A')} (kawat sejajar) dan {eng(ic, 'A')} (koaksial) pada V = {V:g} V dan f = {f:g} Hz.")
    st.info(txt)
    st.caption("Kesimpulan hanya berlaku untuk nilai parameter di atas. Mengubah r, D, a, b, atau εr dapat membalik urutannya.")


# =============================================================================
# 12. MAIN: SIDEBAR & ROUTER
# =============================================================================
PAGES = {P_HOME: page_home, P_PAR: page_parallel, P_COX: page_coax, P_CMP: page_compare}

st.session_state.setdefault("nav", P_HOME)
if st.session_state["nav"] not in PAGES:      # jaga-jaga bila state lama tidak cocok
    st.session_state["nav"] = P_HOME

with st.sidebar:
    st.markdown('<div class="brand">Kapasitansi Saluran<small>Transmission Line Capacitance Simulator</small></div>',
                unsafe_allow_html=True)
    st.write("")
    st.radio("Navigasi", PAGE_ORDER, key="nav", label_visibility="collapsed")
    st.write("")
    st.markdown(
        '<div class="sidefoot">Medan Elektromagnetik<br>Pendidikan Teknik Elektro · Fakultas Teknik<br>'
        'Universitas Negeri Jakarta · Kelompok 4</div>', unsafe_allow_html=True)

PAGES[st.session_state["nav"]]()
st.caption("Simulasi analitik model ideal (Hayt & Buck, Bab 6) — bukan hasil pengukuran eksperimen langsung.")
