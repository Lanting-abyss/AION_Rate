import streamlit as st

# === 1. 系統初始化 ===
st.set_page_config(page_title="AION 金融戰術審計器 V1.1", layout="centered")

# CSS 駭客風格
st.markdown("""
    <style>
    .stApp { background-color: #000000; color: #00FF00; font-family: 'Courier New', monospace; }
    h1, h2, h3, h4, h5, h6, p, label, span, div, .stMarkdown, .stText, .stMetricValue, .stMetricLabel, div[data-testid="stRadio"] label, div[data-testid="stCaptionContainer"] {
        color: #00FF00 !important;
    }
    .stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] {
        color: #00FF00 !important; background-color: #111111 !important; border: 1px solid #00FF00 !important;
    }
    div[data-baseweb="select"] > div { background-color: #111111 !important; color: #00FF00 !important; }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .footer {
        position: fixed; left: 0; bottom: 0; width: 100%; background-color: #000000;
        color: #00FF00; text-align: center; border-top: 1px solid #00FF00; padding: 5px; font-size: 12px; z-index: 999;
    }
    </style>
""", unsafe_allow_html=True)

# === 2. 運算引擎 ===
def parse_crypto_value(text):
    if not isinstance(text, str): return float(text)
    text = text.upper().strip().replace(',', '')
    try:
        if 'E' in text: return float(text.replace('E', '')) * 100_000_000
        elif 'W' in text: return float(text.replace('W', '')) * 10_000
        return float(text)
    except: return 0.0

# === 3. 主戰場介面 ===
st.title("AION 金融戰術審計器 V1.1")
st.markdown("---")

tax_options = {
    "🟢 賣家全包 (0%)": 1.00,
    "🟡 本服交易 (12%)": 0.88,
    "🟡 跨服-賣家吸10% (12%)": 0.88,
    "🔴 跨服-賣家不包 (22%)": 0.78
}

c1, c2 = st.columns(2)

# === 左側：零售渠道 (新增逆算功能) ===
with c1:
    st.subheader("A. 零售報價逆算")
    
    # 輸入區
    rate_retail_raw = parse_crypto_value(st.text_input("1 TWD 匯率 (例如 39000)", value="39000"))
    target_amount_str = st.text_input("預計購買量 (例如 1000W)", value="1000W")
    target_amount = parse_crypto_value(target_amount_str)
    
    tax_mode_retail = st.selectbox("交易模式", list(tax_options.keys()), index=0, key="retail_tax")
    
    # 核心計算
    if rate_retail_raw > 0:
        # 逆算成本：目標幣量 / 匯率
        cost_twd = target_amount / rate_retail_raw
        
        # 計算實拿 (稅後)
        net_receive = target_amount * tax_options[tax_mode_retail]
        
        st.markdown("---")
        # 顯示結果：需要多少台幣
        st.metric(
            label=f"購買 {target_amount_str} 所需現金",
            value=f"${cost_twd:,.0f} TWD",
            delta=f"實拿: {net_receive:,.0f} (稅後)" if tax_options[tax_mode_retail] < 1 else "實拿: 無損"
        )
        
        # 真實匯率供比對用
        rate_retail_real = rate_retail_raw * tax_options[tax_mode_retail]
    else:
        st.error("匯率不能為 0")
        rate_retail_real = 0

# === 右側：大盤渠道 ===
with c2:
    st.subheader("B. 大盤渠道比價")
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
        # 計算同樣花這一筆錢，大盤能多拿多少
        extra_coin = (cost_twd * rate_bulk_real) - (cost_twd * rate_retail_real)
        
        st.success(f"✅ 執行建議：走 大盤渠道 (Bulk)")
        st.markdown(f"""
        * **優勢幅度**：**+{diff_pct:.2f}%**
        * **若改買大盤，預算 ${cost_twd:,.0f} 可多拿**：{extra_coin:,.0f} 基納
        """)
    else:
        diff_pct = (rate_retail_real - rate_bulk_real) / rate_bulk_real * 100
        st.warning(f"⚠️ 執行建議：走 零售渠道 (Retail)")
        st.markdown(f"* **優勢幅度**：**+{diff_pct:.2f}%**")
else:
    st.info("等待數據輸入...")

st.markdown('<div class="footer">System Architect: 神一 | 金融戰術審計器 V1.1</div>', unsafe_allow_html=True)
