import streamlit as st
import yfinance as yf
import pandas as pd

# --- CONFIGURACIÓN ---
st.set_page_config(page_title="Radar PRO Ibex", layout="wide")
st.title("📡 Radar IBEX 35 + TradingView")
st.markdown("Haz clic en **'Ver Gráfico'** para abrir TradingView directamente.")

# --- LISTA DE EMPRESAS DEL IBEX 35 ---
TICKERS = [
    "ACX.MC", "ACS.MC", "AENA.MC", "AMS.MC", "MTS.MC", "SAB.MC", "BKT.MC",
    "BBVA.MC", "CABK.MC", "CLNX.MC", "ENG.MC", "ELE.MC", "FER.MC", "FDR.MC", "GRF.MC",
    "IAG.MC", "IBE.MC", "ITX.MC", "IDR.MC", "COL.MC", "MEL.MC", "MRL.MC", "NTGY.MC",
    "RED.MC", "REP.MC", "ROVI.MC", "SAN.MC", "SOL.MC", "TEF.MC", "UNI.MC", "MAP.MC",
    "LOG.MC", "ANA.MC", "SCYR.MC", "PUIG.MC"
]

# --- FUNCIÓN RSI EXACTO ---
def calcular_rsi_exacto(series, period=14):
    delta = series.diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    avg_gain = gain.ewm(alpha=1/period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1/period, min_periods=period, adjust=False).mean()
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

# --- ANÁLISIS ---
def analizar_ticker(simbolo):
    try:
        df = yf.download(simbolo, period="2y", interval="1d", progress=False)
        if len(df) < 200: return None
        
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        # DATOS
        precio = float(df['Close'].iloc[-1])
        sma_50 = float(df['Close'].rolling(window=50).mean().iloc[-1])
        sma_200 = float(df['Close'].rolling(window=200).mean().iloc[-1])
        rsi = float(calcular_rsi_exacto(df['Close']).iloc[-1])
        volumen_hoy = float(df['Volume'].iloc[-1])
        volumen_medio = float(df['Volume'].iloc[-20:].mean())

        # GENERAR ENLACE TRADINGVIEW
        ticker_limpio = simbolo.replace(".MC", "")
        # Enlace directo al gráfico de BME (Bolsa Española)
        link_tv = f"https://es.tradingview.com/chart/?symbol=BME%3A{ticker_limpio}"

        # SEÑALES
        senales = []
        
        # 1. Media 50 (2.5%)
        dist_sma50 = ((precio - sma_50) / sma_50) * 100
        if abs(dist_sma50) < 2.5:
            estado = "Encima" if precio > sma_50 else "Debajo"
            senales.append(f"🔵 Toca Media 50 ({estado})")
            
        # 2. Media 200 (2.5%)
        dist_sma200 = ((precio - sma_200) / sma_200) * 100
        if abs(dist_sma200) < 2.5:
            senales.append("🔴 Toca Media 200")

        # 3. RSI Bajo (<35)
        if rsi < 35:
            senales.append(f"💎 RSI Bajo ({rsi:.0f})")
            
        # 4. Volumen Alto (x1.5)
        ratio_volumen = volumen_hoy / volumen_medio if volumen_medio > 0 else 0
        if ratio_volumen > 1.5:
            senales.append(f"🔊 Volumen Alto (x{ratio_volumen:.1f})")

        if len(senales) > 0:
            return {
                "Ticker": ticker_limpio,
                "Precio": f"{precio:.2f} €",
                "Señales": "  |  ".join(senales),
                "RSI": f"{rsi:.0f}",
                "Enlace": link_tv  # Aquí guardamos la URL
            }
        
        return None

    except Exception:
        return None

# --- INTERFAZ ---
if st.button("🚀 Escanear Mercado"):
    st.info("Analizando Ibex 35... buscando enlaces...")
    barra = st.progress(0)
    resultados = []

    for i, ticker in enumerate(TICKERS):
        datos = analizar_ticker(ticker)
        if datos:
            resultados.append(datos)
        barra.progress((i + 1) / len(TICKERS))

    barra.empty()

    if len(resultados) > 0:
        st.success(f"¡Encontradas {len(resultados)} acciones!")
        
        df_res = pd.DataFrame(resultados)

        # --- AQUÍ ESTÁ LA MAGIA DE LOS ENLACES ---
        st.dataframe(
            df_res,
            column_config={
                "Enlace": st.column_config.LinkColumn(
                    "Gráfico",
                    help="Haz clic para abrir TradingView",
                    validate="^https://",
                    max_chars=100,
                    display_text="Ver Gráfico 📈" # Lo que verás en el botón
                )
            },
            hide_index=True,
        )
    else:
        st.warning("Ninguna acción cumple los requisitos ahora mismo.")