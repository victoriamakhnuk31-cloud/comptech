import streamlit as st
import pandas as pd
import numpy as np

# --- БАЗОВІ ФУНКЦІЇ (ТВОЯ ЗБРОЯ) ---
def zmishyvach(Gr, Ck, Ci, Gv):
    Gi = Gv - Gr
    Cv = (Gr * Ck + Gi * Ci) / Gv
    return Gi, Cv

def rozdiluvach(Gk, Xr):
    Gr = Gk * Xr
    Gs = Gk - Gr
    return Gr, Gs

def membrana(Gv, Cv, Xz, Xp):
    Gp = Gv * Xp
    Gk = Gv - Gp
    Cp = Cv * (1 - Xz)
    Ck = (Gv * Cv - Gp * Cp) / Gk
    return Gp, Cp, Gk, Ck

def zmish2(Gr1, Ck1, Gr2, Ck2):
    Gr = Gr1 + Gr2
    Ck = (Gr1 * Ck1 + Gr2 * Ck2) / Gr
    return Gr, Ck

# --- ІНТЕРФЕЙС ---
st.set_page_config(page_title="RO-2022 Total Control", layout="wide")
st.title("🚰 Повний контроль солевмісту RO-2022")

with st.sidebar:
    st.header("⚙️ Вхідні параметри")
    mode = st.radio("Схема установки:", ["Одна ступінь", "Дві ступені"])
    
    Ci = st.number_input("Вихідна вода (Ci), мг/л", value=1500)
    Gv = st.number_input("Потік установки (Gv)", value=100)
    Xz = st.slider("Селективність (Xz)", 0.90, 0.999, 0.99, step=0.001)
    Xp = st.slider("Вихід пермеату (Xp)", 0.05, 0.5, 0.2)
    
    st.divider()
    st.header("🔄 Рециркуляція")
    Xr1 = st.slider("Рецикл 1-ї ступені (Xr1)", 0.0, 0.9, 0.77 if mode == "Одна ступінь" else 0.2)
    if mode == "Дві ступені":
        Xr2 = st.slider("Рецикл 2-ї ступені (Xr2)", 0.0, 0.9, 0.25)

# --- РОЗРАХУНОК ---
if mode == "Одна ступінь":
    Cv = 1.2 * Ci
    for _ in range(100):
        Gp, Cp, Gk, Ck = membrana(Gv, Cv, Xz, Xp)
        Gr, Gs = rozdiluvach(Gk, Xr1)
        Gi, Cv = zmishyvach(Gr, Ck, Ci, Gv)

    st.subheader("📊 Результати: Одна ступінь")
    col1, col2, col3 = st.columns(3)
    col1.metric("Вхід на мембрану (Cv)", f"{Cv:.2f} мг/л")
    col2.metric("Чиста вода (Cp)", f"{Cp:.2f} мг/л")
    col3.metric("Концентрат (Ck)", f"{Ck:.2f} мг/л")

else:  # ДВІ СТУПЕНІ
    Cv1 = 1.1 * Ci
    for _ in range(100):
        # 1-ша ступінь
        Gp1, Cp1, Gk1, Ck1 = membrana(Gv, Cv1, Xz, Xp)
        # 2-га ступінь (пермеат 1-ї ступені — це вхід для 2-ї)
        Gp2, Cp2, Gk2, Ck2 = membrana(Gp1, Cp1, Xz, Xp)
        
        Gr1, Gs1 = rozdiluvach(Gk1, Xr1)
        Gr2, Gs2 = rozdiluvach(Gk2, Xr2)
        
        Grr, Ckk = zmish2(Gr1, Ck1, Gr2, Ck2)
        Gi, Cv1 = zmishyvach(Grr, Ckk, Ci, Gv)

    st.subheader("📊 Результати: Дві ступені")
    
    st.markdown("### 1️⃣ Перша ступінь")
    c1, c2, c3 = st.columns(3)
    c1.metric("Вхід 1 ст. (Cv1)", f"{Cv1:.2f} мг/л")
    c2.metric("Пермеат 1 ст. (Cp1)", f"{Cp1:.2f} мг/л")
    c3.metric("Концентрат 1 ст. (Ck1)", f"{Ck1:.2f} мг/л")
    
    st.markdown("### 2️⃣ Друга ступінь")
    c4, c5, c6 = st.columns(3)
    c4.metric("Вхід 2 ст. (Cp1)", f"{Cp1:.2f} мг/л")
    c5.metric("Фінальна вода (Cp2)", f"{Cp2:.4f} мг/л")
    c6.metric("Концентрат 2 ст. (Ck2)", f"{Ck2:.2f} мг/л")

st.divider()

# --- МАТЕМАТИЧНИЙ БАЛАНС ---
st.subheader("⚖️ Перевірка системи")
if mode == "Одна ступінь":
    LP = Gi * Ci
    RP = Gp * Cp + Gs * Ck
else:
    LP = Gi * Ci
    RP = Gp2 * Cp2 + Gs1 * Ck1 + Gs2 * Ck2

delta = LP - RP
if abs(delta) < 0.1:
    st.success(f"Матбаланс в нормі! Похибка: {delta:.6f}")
else:
    st.warning(f"Є розбіжність в балансі: {delta:.4f}. Перевір параметри рециклу.")

st.info(f"Вхідний потік Gi: {Gi:.2f} | Скид Gs: {(Gs if mode=='Одна ступінь' else Gs1+Gs2):.2f}")
