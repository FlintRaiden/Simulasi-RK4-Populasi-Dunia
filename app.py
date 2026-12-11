"""Simulator Digital: Pertumbuhan Populasi Dunia dengan Metode Runge-Kutta Orde 4 (RK4).

Model logistik: dP/dt = r * P * (1 - P / K), P dalam miliar jiwa, t = tahun sejak 1951.
Nilai awal parameter dibaca dari model_params.json (hasil tuning di notebook_simulasi.ipynb).
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from matplotlib.figure import Figure

BASE = Path(__file__).parent   # path relatif terhadap app.py, bukan direktori kerja
DATA_PATH = BASE / "World_Population_Growth.csv"
MODEL_PATH = BASE / "model_params.json"


@st.cache_data
def muat_data():
    df = pd.read_csv(DATA_PATH, thousands=",")
    return pd.DataFrame({"Tahun": df["Year"], "P": df["Population"] / 1e9})


@st.cache_data
def muat_model():
    with open(MODEL_PATH) as f:
        return json.load(f)


def model_logistik(t, P, r, K):
    return r * P * (1 - P / K)


def rk4_solver(f, t0, y0, h, durasi, params):
    """RK4 manual (tanpa scipy.integrate). Return: array t, array y."""
    n = int(np.ceil(durasi / h - 1e-9))   # cukup langkah untuk menutup durasi
    t = t0 + h * np.arange(n + 1)
    y = np.zeros(n + 1)
    y[0] = y0
    for i in range(n):
        k1 = f(t[i], y[i], *params)
        k2 = f(t[i] + h / 2, y[i] + h * k1 / 2, *params)
        k3 = f(t[i] + h / 2, y[i] + h * k2 / 2, *params)
        k4 = f(t[i] + h, y[i] + h * k3, *params)
        y[i + 1] = y[i] + (h / 6) * (k1 + 2 * k2 + 2 * k3 + k4)
    return t, y


def hitung_rmse(data, t0, t, y):
    """RMSE pada tahun-tahun data yang tercakup simulasi (interpolasi linear)."""
    d = data[data["Tahun"] <= t0 + t[-1]]
    y_sim = np.interp(d["Tahun"] - t0, t, y)
    return float(np.sqrt(np.mean((d["P"].values - y_sim) ** 2))), len(d)


st.set_page_config(page_title="Simulasi Populasi Dunia - RK4", layout="wide")
st.title("Simulasi Pertumbuhan Populasi Dunia (Runge-Kutta Orde 4)")
st.caption("Model logistik: dP/dt = r P (1 - P/K) | Data: World_Population_Growth.csv (1951-2023)")

for berkas in (DATA_PATH, MODEL_PATH):
    if not berkas.exists():
        st.error(f"File {berkas.name} tidak ditemukan. Pastikan ikut di-commit ke repositori "
                 "(model_params.json dihasilkan oleh notebook_simulasi.ipynb).")
        st.stop()

data = muat_data()
m = muat_model()
T0, P0 = m["tahun_awal"], m["P0"]
T_DATA = m["tahun_akhir_data"]

with st.sidebar:
    st.header("Parameter")
    r = st.slider("Laju pertumbuhan intrinsik r (per tahun)", 0.005, 0.080, float(m["r"]), 0.0001, format="%.4f")
    K = st.slider("Daya dukung K (miliar jiwa)", 8.0, 25.0, float(m["K"]), 0.05)
    h = st.select_slider("Step size h (tahun)", options=[0.1, 0.25, 0.5, 1.0, 2.0, 5.0], value=1.0)
    t_akhir = st.slider("Tahun akhir simulasi (>2023 = proyeksi)", T_DATA, 2100, T_DATA)
    st.caption(f"Nilai awal dari data: P({T0}) = {P0:.3f} miliar jiwa")
    st.caption(f"Parameter default dari notebook: r = {m['r']}, K = {m['K']} (RMSE {m['rmse_miliar']})")

t_sim, y_sim = rk4_solver(model_logistik, 0, P0, h, t_akhir - T0, (r, K))
rmse, n = hitung_rmse(data, T0, t_sim, y_sim)

c1, c2, c3 = st.columns(3)
c1.metric("RMSE (miliar jiwa)", f"{rmse:.4f}")
c2.metric("RMSE (juta jiwa)", f"{rmse * 1000:.1f}")
c3.metric(f"Populasi simulasi {t_akhir} (miliar)", f"{np.interp(t_akhir - T0, t_sim, y_sim):.3f}")

fig = Figure(figsize=(10, 4.5))   # tanpa pyplot: aman untuk banyak pengunjung
ax = fig.subplots()
ax.scatter(data["Tahun"], data["P"], s=18, color="tab:blue", label="Data Asli")
ax.plot(T0 + t_sim, y_sim, color="tab:red", lw=2, label=f"Simulasi RK4 (h={h})")
ax.axhline(K, color="gray", linestyle=":", label=f"K = {K:.2f}")
ax.set_xlabel("Tahun")
ax.set_ylabel("Populasi (miliar jiwa)")
ax.legend()
ax.grid(True, alpha=0.3)
st.pyplot(fig)

if t_akhir > T_DATA:
    st.info("Bagian setelah 2023 adalah ekstrapolasi model, bukan proyeksi demografi resmi. RMSE hanya dihitung pada tahun yang punya data.")

with st.expander("Tabel hasil simulasi"):
    st.dataframe(pd.DataFrame({"Tahun": T0 + t_sim, "P simulasi (miliar)": y_sim}))
