import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ページの基本設定
st.set_page_config(page_title="代表チーム戦術DNA診断", layout="wide")

# 日本語フォントの設定
plt.rcParams['font.sans-serif'] = ['Hiragino Sans', 'Yu Gothic', 'Meiryo', 'MS Gothic', 'sans-serif']

# 1. CSVデータの読み込み
@st.cache_data
def load_data():
    return pd.read_csv('euro2024_dna_master.csv')

df = load_data()

# 2. タイトルと説明文
st.title("⚽ 代表チーム「戦術DNA」診断アプリ（試作版）")
st.write("UEFA EURO 2024の全試合データから、各国のプレースタイルを6角形で可視化します。")
st.divider()

# 3. 国を選ぶプルダウンメニュー
team_list = sorted(df['team'].tolist())
selected_team = st.selectbox("分析したい国を選んでください：", team_list, index=team_list.index('Spain'))

# 選ばれた国のデータを1行取り出す
team_data = df[df['team'] == selected_team].iloc[0]

# 4. 画面を左右2列に分ける
col1, col2 = st.columns([1, 1.2])

with col1:
    st.subheader(f"🏳️ {selected_team} の戦術タイプ")
    st.info(f"**【{team_data['Tactical_Type']}】**\n\n{team_data['Description']}")
    
    st.markdown("#### 📊 主な戦術スタッツ（1試合平均）")
    m1, m2 = st.columns(2)
    m1.metric("ボール支配率", f"{team_data['Possession(%)']:.1f} %")
    m2.metric("守備ラインの高さ", f"{team_data['Def_Line_Height(m)']:.1f} m")
    
    m3, m4 = st.columns(2)
    m3.metric("ロングボール率", f"{team_data['Long_Ball_Rate(%)']:.1f} %")
    m4.metric("クロス攻撃率", f"{team_data['Cross_Rate(%)']:.1f} %")
    
    m5, m6 = st.columns(2)
    m5.metric("ドリブル成功数", f"{team_data['Dribbles_per_Game']:.1f} 回")
    m6.metric("決定機の質 (xG/本)", f"{team_data['xG_per_Shot']:.3f}")

with col2:
    st.subheader("🕸️ 戦術DNA 6角形チャート")
    
    score_cols = [
        'Score_Possession(%)', 'Score_Dribbles_per_Game', 'Score_xG_per_Shot',
        'Score_Cross_Rate(%)', 'Score_Long_Ball_Rate(%)', 'Score_Def_Line_Height(m)'
    ]
    labels = [
        'ボール支配率', 'ドリブル突破力', '決定機の質(xG)',
        'クロス攻撃率', 'ロングボール率', '守備ライン高さ'
    ]
    
    values = [team_data[c] for c in score_cols]
    values += values[:1]
    
    avg_values = [df[c].mean() for c in score_cols]
    avg_values += avg_values[:1]
    
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    angles += angles[:1]
    
    fig, ax = plt.subplots(figsize=(5.5, 5.5), subplot_kw=dict(polar=True))
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    
    ax.plot(angles, avg_values, color='gray', linestyle='--', linewidth=1, label='EURO平均')
    ax.plot(angles, values, color='#E63946', linewidth=2.5, label=selected_team)
    ax.fill(angles, values, color='#E63946', alpha=0.25)
    
    ax.set_thetagrids(np.degrees(angles[:-1]), labels, fontsize=10, fontweight='bold')
    ax.set_ylim(0, 100)
    ax.set_yticks([20, 40, 60, 80, 100])
    ax.set_yticklabels(['20', '40', '60', '80', '100'], fontsize=8, color='gray')
    ax.legend(loc='upper right', bbox_to_anchor=(1.25, 1.1))
    
    st.pyplot(fig)