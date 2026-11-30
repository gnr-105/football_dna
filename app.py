
   import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import japanize_matplotlib

# ページの基本設定
st.set_page_config(page_title="代表チーム戦術DNA診断", layout="wide")

# 英語国名 → 日本語国名の変換辞書（EURO 2024 全24カ国）
TEAM_NAME_JA = {
    'Albania': 'アルバニア',
    'Austria': 'オーストリア',
    'Belgium': 'ベルギー',
    'Croatia': 'クロアチア',
    'Czech Republic': 'チェコ',
    'Denmark': 'デンマーク',
    'England': 'イングランド',
    'France': 'フランス',
    'Georgia': 'ジョージア',
    'Germany': 'ドイツ',
    'Hungary': 'ハンガリー',
    'Italy': 'イタリア',
    'Netherlands': 'オランダ',
    'Poland': 'ポーランド',
    'Portugal': 'ポルトガル',
    'Romania': 'ルーマニア',
    'Scotland': 'スコットランド',
    'Serbia': 'セルビア',
    'Slovakia': 'スロバキア',
    'Slovenia': 'スロベニア',
    'Spain': 'スペイン',
    'Switzerland': 'スイス',
    'Turkey': 'トルコ',
    'Ukraine': 'ウクライナ'
}

# 英語国名 → 象徴アイコンの変換辞書
TEAM_ICON = {
    'Albania': '🐦‍⬛',
    'Austria': '🎼',
    'Belgium': '😈',
    'Croatia': '🏁',
    'Czech Republic': '🐻‍❄️',
    'Denmark': '⛵',
    'England': '🦁',
    'France': '🐓',
    'Georgia': '⚔️',
    'Germany': '🦅',
    'Hungary': '🐎',
    'Italy': '🏛️',
    'Netherlands': '🌷',
    'Poland': '🕊️',
    'Portugal': '🧭',
    'Romania': '🐺',
    'Scotland': '🐻',
    'Serbia': '🛡️',
    'Slovakia': '⛰️',
    'Slovenia': '🐉',
    'Spain': '🐂',
    'Switzerland': '⌚',
    'Turkey': '🌙',
    'Ukraine': '🌻'
}

# 1. CSVデータの読み込み
@st.cache_data
def load_data():
    df = pd.read_csv('euro2024_dna_master.csv')
    df['team_ja'] = df['team'].map(TEAM_NAME_JA).fillna(df['team'])
    df['icon'] = df['team'].map(TEAM_ICON).fillna('🏳️')
    df['team_display'] = df['icon'] + ' ' + df['team_ja']
    return df

df = load_data()

score_cols = [
    'Score_Possession(%)', 'Score_Dribbles_per_Game', 'Score_xG_per_Shot',
    'Score_Cross_Rate(%)', 'Score_Long_Ball_Rate(%)', 'Score_Def_Line_Height(m)'
]
labels = [
    'ボール支配率', 'ドリブル突破力', '決定機の質(xG)',
    'クロス攻撃率', 'ロングボール率', '守備ライン高さ'
]

# 2. タイトルとタブ切り替え
st.title("⚽ 代表チーム「戦術DNA」診断＆対戦シミュレーター")
st.write("UEFA EURO 2024の全試合データから、各国のプレースタイル分析と対戦シミュレーションを行います。")

tab1, tab2 = st.tabs(["・1カ国 DNA分析", "・2カ国 対戦シミュレーター"])

# 五十音順で並べた表示用リストを作成
df_sorted = df.sort_values('team_ja')
team_display_list = df_sorted['team_display'].tolist()

# ==========================================
# タブ1：1カ国 DNA分析（＋似ている国 TOP3）
# ==========================================
with tab1:
    default_idx = team_display_list.index('🐂 スペイン') if '🐂 スペイン' in team_display_list else 0
    selected_display = st.selectbox("分析したい国を選んでください：", team_display_list, index=default_idx, key="single_team")

    team_data = df[df['team_display'] == selected_display].iloc[0]

    col1, col2 = st.columns([1, 1.2])

    with col1:
        st.subheader(f"{team_data['team_display']} の戦術タイプ")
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
        st.subheader("戦術DNA 6角形チャート")
        values = [team_data[c] for c in score_cols] + [team_data[score_cols[0]]]
        avg_values = [df[c].mean() for c in score_cols] + [df[score_cols[0]].mean()]
        angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
        angles += angles[:1]
        
        fig1, ax1 = plt.subplots(figsize=(5.5, 5.5), subplot_kw=dict(polar=True))
        ax1.set_theta_offset(np.pi / 2)
        ax1.set_theta_direction(-1)
        
        ax1.plot(angles, avg_values, color='gray', linestyle='--', linewidth=1, label='EURO平均')
        # グラフ内の凡例は文字化け防止のため絵文字なしの team_ja を使用
        ax1.plot(angles, values, color='#E63946', linewidth=2.5, label=team_data['team_ja'])
        ax1.fill(angles, values, color='#E63946', alpha=0.25)
        
        ax1.set_thetagrids(np.degrees(angles[:-1]), labels, fontsize=10, fontweight='bold')
        ax1.set_ylim(0, 100)
        ax1.set_yticks([20, 40
