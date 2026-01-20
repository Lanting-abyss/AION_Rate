import streamlit as st

# === 1. 系統初始化 (System Init) ===
st.set_page_config(page_title="AION 金融戰術審計器", layout="centered")

# CSS 駭客風格注入
st.markdown("""
    <style>
    /* 全域背景歸零 (純黑) */
    .stApp { background-color: #000000; color: #00FF00; font-family: 'Courier New', monospace; }
    
    /* 所有文字強制螢光綠 */
    h1, h2, h3, h4, h5, h6, p, label, span, div, .stMarkdown, .stText, .stMetricValue, .stMetricLabel, div[data-testid="stRadio"] label, div[data-testid="stCaptionContainer"] {
        color: #00FF00 !important;
    }
    
    /* 輸入框與按鈕駭客風 */
    .stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] {
        color: #00FF00 !important; background-color: #111111 !important; border: 1px solid #00FF00 !important;
    }
    div[data-baseweb="select"] > div { background-color: #111111 !important; color: #00FF00 !important; }
    
    /* 隱藏不需要的元件 */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* 底部版權列 */
    .footer {
        position: fixed; left: 0; bottom: 0; width: 100%; background-color: #000000;
        color: #00FF00; text-align: center; border-top: 1px solid #00FF00; padding: 5px; font-size: 12px; z-index: 999;
    }
    </style>
""", unsafe_allow_html=True)

# === 2. 核心運算引擎 (W/E Parser) ===
def parse_crypto_value(text):
    if not isinstance(text, str): return float(text)
    text = text.upper().strip().replace(',', '')
    try:
        if 'E' in text: return float(text.replace('E', '')) * 100_000_000
        elif 'W' in text: return float(text.replace('W', '')) * 10_000
        return float(text)
    except: return 0.0

# === 3. 主戰場介面 ===
st.title("AION 金融戰術審計器")
st.markdown("---")

tax_options = {
    "🟢 賣家全包 (0%)": 1.00,
    "🟡 本服交易 (12%)": 0.88,
    "🟡 跨服-賣家吸10% (12%)": 0.88,
    "🔴 跨服-賣家不包 (22%)": 0.78
}

c1, c2 = st.columns(2)

with c1:
    st.subheader("A. 零售渠道")
    rate_retail_raw = parse_crypto_value(st.text_input("1 TWD 報價 (例如 35000)", value="35000"))
    tax_mode_retail = st.selectbox("交易模式", list(tax_options.keys()), index=0, key="retail_tax")
    rate_retail_real = rate_retail_raw * tax_options[tax_mode_retail]
    
    st.markdown("---")
    st.metric(
        label="真實匯率 (稅後)",
        value=f"1 : {rate_retail_real:,.0f}",
        delta=f"損耗 {(1-tax_options[tax_mode_retail]):.0%}" if tax_options[tax_mode_retail] < 1 else "無損"
    )

with c2:
    st.subheader("B. 大盤渠道")
    bulk_price = parse_crypto_value(st.text_input("大盤總價 (TWD)", value="255"))
    bulk_coin_raw = parse_crypto_value(st.text_input("購買幣量 (W/E)", value="1000W"))
    tax_mode_bulk = st.selectbox("交易模式", list(tax_options.keys()), index=1, key="bulk_tax")
    bulk_coin_net = bulk_coin_raw * tax_options[tax_mode_bulk]
    rate_bulk_real = bulk_coin_net / bulk_price if bulk_price > 0 else 0
    
    st.markdown("---")
    st.metric(
        label="真實匯率 (稅後)",
        value=f"1 : {rate_bulk_real:,.0f}",
        delta=f"損耗 {(1-tax_options[tax_mode_bulk]):.0%}" if tax_options[tax_mode_bulk] < 1 else "無損"
    )

# === 4. 審計結論 ===
st.markdown("---")
st.subheader("⚖️ 戰術審計結論")

if rate_bulk_real > 0 and rate_retail_real > 0:
    if rate_bulk_real > rate_retail_real:
        diff_pct = (rate_bulk_real - rate_retail_real) / rate_retail_real * 100
        amount_diff = rate_bulk_real - rate_retail_real
        st.success(f"✅ 執行建議：走 大盤渠道 (Bulk)")
        st.markdown(f"* **優勢幅度**：**+{diff_pct:.2f}%**\n* **每 1 TWD 多拿**：{amount_diff:,.0f} 基納")
    else:
        diff_pct = (rate_retail_real - rate_bulk_real) / rate_bulk_real * 100
        amount_diff = rate_retail_real - rate_bulk_real
        st.warning(f"⚠️ 執行建議：走 零售渠道 (Retail)")
        st.markdown(f"* **優勢幅度**：**+{diff_pct:.2f}%**\n* **每 1 TWD 多拿**：{amount_diff:,.0f} 基納")
else:
    st.info("等待數據輸入... (支援 1.5E / 3000W 格式)")

st.markdown('<div class="footer">System Architect: 神一 | 金融戰術審計器 V1.0</div>', unsafe_allow_html=True)