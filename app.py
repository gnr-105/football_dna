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

# 2. タイトルと説明文
st.title("⚽ 代表チーム「戦術DNA」診断アプリ")
st.write("UEFA EURO 2024の全試合データから、各国のプレースタイルを6角形で可視化します。")
st.divider()

# 3. 国を選ぶプルダウンメニュー（五十音順）
df_sorted = df.sort_values('team_ja')
team_display_list = df_sorted['team_display'].tolist()
default_idx = team_display_list.index('🐂 スペイン') if '🐂 スペイン' in team_display_list else 0
selected_display = st.selectbox("分析したい国を選んでください：", team_display_list, index=default_idx)

# 選ばれた国のデータを1行取り出す
team_data = df[df['team_display'] == selected_display].iloc[0]

score_cols = [
    'Score_Possession(%)', 'Score_Dribbles_per_Game', 'Score_xG_per_Shot',
    'Score_Cross_Rate(%)', 'Score_Long_Ball_Rate(%)', 'Score_Def_Line_Height(m)'
]
labels = [
    'ボール支配率', 'ドリブル突破力', '決定機の質(xG)',
    'クロス攻撃率', 'ロングボール率', '守備ライン高さ'
]

# 4. 画面を左右2列に分ける（上段：戦術タイプ・スタッツ / 6角形チャート）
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
    st.subheader("🕸️ 戦術DNA 6角形チャート")
    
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
    # グラフ内の凡例は文字化け防止のため絵文字なしの team_ja を使用
    ax.plot(angles, values, color='#E63946', linewidth=2.5, label=team_data['team_ja'])
    ax.fill(angles, values, color='#E63946', alpha=0.25)
    
    ax.set_thetagrids(np.degrees(angles[:-1]), labels, fontsize=10, fontweight='bold')
    ax.set_ylim(0, 100)
    ax.set_yticks([20, 40, 60, 80, 100])
    ax.set_yticklabels(['20', '40', '60', '80', '100'], fontsize=8, color='gray')
    ax.legend(loc='upper right', bbox_to_anchor=(1.25, 1.1))
    
    st.pyplot(fig)

# 5. 似ている戦術の国 TOP3（そっくり度ランキング）
st.divider()
st.subheader(f"🤝 {team_data['team_display']} と戦術DNAが似ている国 TOP3")
st.caption("6角形チャートの形（全6指標のバランス）が近い代表チームを自動計算しています。")

# 選択した国の6指標ベクトル
target_vec = np.array([team_data[c] for c in score_cols])

# 他の全カ国との距離を計算して一致度（%）を算出
sim_records = []
for _, row in df.iterrows():
    if row['team_display'] == selected_display:
        continue
    other_vec = np.array([row[c] for c in score_cols])
    # 6次元のユークリッド距離から一致度（0〜100%）へ変換
    dist = np.linalg.norm(target_vec - other_vec)
    similarity = np.clip(100 - (dist / 150.0 * 100), 0, 100)
    sim_records.append({
        'team_display': row['team_display'],
        'similarity': similarity,
        'type': row['Tactical_Type']
    })

# 一致度が高い順に並べ替えて上位3カ国を取得
top3 = sorted(sim_records, key=lambda x: x['similarity'], reverse=True)[:3]

# 3列のカード形式で表示
sim_cols = st.columns(3)
medals = ["🥇 1位", "🥈 2位", "🥉 3位"]

for i, item in enumerate(top3):
    with sim_cols[i]:
        st.metric(
            label=f"{medals[i]}：{item['team_display']}",
            value=f"一致度 {item['similarity']:.1f}%"
        )
        st.caption(f"タイプ：{item['type']}")
