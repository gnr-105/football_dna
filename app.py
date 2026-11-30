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

# 英語国名 → 国旗アイコンの変換辞書
TEAM_FLAG = {
    'Albania': '🇦🇱',
    'Austria': '🇦🇹',
    'Belgium': '🇧🇪',
    'Croatia': '🇭🇷',
    'Czech Republic': '🇨🇿',
    'Denmark': '🇩🇰',
    'England': '🏴󠁧󠁢󠁥󠁮󠁧󠁿',
    'France': '🇫🇷',
    'Georgia': '🇬🇪',
    'Germany': '🇩🇪',
    'Hungary': '🇭🇺',
    'Italy': '🇮🇹',
    'Netherlands': '🇳🇱',
    'Poland': '🇵🇱',
    'Portugal': '🇵🇹',
    'Romania': '🇷🇴',
    'Scotland': '🏴󠁧󠁢󠁳󠁣󠁴󠁿',
    'Serbia': '🇷🇸',
    'Slovakia': '🇸🇰',
    'Slovenia': '🇸🇮',
    'Spain': '🇪🇸',
    'Switzerland': '🇨🇭',
    'Turkey': '🇹🇷',
    'Ukraine': '🇺🇦'
}

# 1. CSVデータの読み込み
@st.cache_data
def load_data():
    df = pd.read_csv('euro2024_dna_master.csv')
    df['team_ja'] = df['team'].map(TEAM_NAME_JA).fillna(df['team'])
    df['flag'] = df['team'].map(TEAM_FLAG).fillna('🏳️')
    df['team_display'] = df['flag'] + ' ' + df['team_ja']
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

tab1, tab2 = st.tabs(["📊 1カ国 DNA分析", "⚔️ 2カ国 対戦シミュレーター"])

# 五十音順で並べた表示用リストを作成
df_sorted = df.sort_values('team_ja')
team_display_list = df_sorted['team_display'].tolist()

# ==========================================
# タブ1：1カ国 DNA分析（＋似ている国 TOP3）
# ==========================================
with tab1:
    default_idx = team_display_list.index('🇪🇸 スペイン') if '🇪🇸 スペイン' in team_display_list else 0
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
        st.subheader("🕸️ 戦術DNA 6角形チャート")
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
        ax1.set_yticks([20, 40, 60, 80, 100])
        ax1.set_yticklabels(['20', '40', '60', '80', '100'], fontsize=8, color='gray')
        ax1.legend(loc='upper right', bbox_to_anchor=(1.25, 1.1))
        st.pyplot(fig1)

    st.divider()
    st.subheader(f"🤝 {team_data['team_display']} と戦術DNAが似ている国 TOP3")
    st.caption("6角形チャートの形（全6指標のバランス）が近い代表チームを自動計算しています。")

    target_vec = np.array([team_data[c] for c in score_cols])
    sim_records = []
    for _, row in df.iterrows():
        if row['team_display'] == selected_display:
            continue
        other_vec = np.array([row[c] for c in score_cols])
        dist = np.linalg.norm(target_vec - other_vec)
        similarity = np.clip(100 - (dist / 150.0 * 100), 0, 100)
        sim_records.append({
            'team_display': row['team_display'],
            'similarity': similarity,
            'type': row['Tactical_Type']
        })

    top3 = sorted(sim_records, key=lambda x: x['similarity'], reverse=True)[:3]
    sim_cols = st.columns(3)
    medals = ["🥇 1位", "🥈 2位", "🥉 3位"]

    for i, item in enumerate(top3):
        with sim_cols[i]:
            st.metric(label=f"{medals[i]}：{item['team_display']}", value=f"一致度 {item['similarity']:.1f}%")
            st.caption(f"タイプ：{item['type']}")


# ==========================================
# タブ2：2カ国 対戦シミュレーター
# ==========================================
with tab2:
    st.subheader("⚔️ 2カ国 戦術マッチアップ分析")
    st.write("対戦させたい2カ国を選ぶと、6角形の重ね合わせと戦術的な見どころを表示します。")

    sel_col1, sel_col2 = st.columns(2)
    idx_a = team_display_list.index('🇪🇸 スペイン') if '🇪🇸 スペイン' in team_display_list else 0
    idx_b = team_display_list.index('🇨🇿 チェコ') if '🇨🇿 チェコ' in team_display_list else 1

    with sel_col1:
        disp_a = st.selectbox("🔴 チームA（赤）を選択：", team_display_list, index=idx_a, key="sim_team_a")
    with sel_col2:
        disp_b = st.selectbox("🔵 チームB（青）を選択：", team_display_list, index=idx_b, key="sim_team_b")

    if disp_a == disp_b:
        st.warning("別の国同士を選ぶと戦術の違いが比較できます。")

    data_a = df[df['team_display'] == disp_a].iloc[0]
    data_b = df[df['team_display'] == disp_b].iloc[0]

    sim_left, sim_right = st.columns([1.2, 1])

    with sim_left:
        val_a = [data_a[c] for c in score_cols] + [data_a[score_cols[0]]]
        val_b = [data_b[c] for c in score_cols] + [data_b[score_cols[0]]]
        angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
        angles += angles[:1]

        fig2, ax2 = plt.subplots(figsize=(5.5, 5.5), subplot_kw=dict(polar=True))
        ax2.set_theta_offset(np.pi / 2)
        ax2.set_theta_direction(-1)

        # グラフ凡例は文字化け防止のため team_ja を使用
        ax2.plot(angles, val_a, color='#E63946', linewidth=2.5, label=data_a['team_ja'])
        ax2.fill(angles, val_a, color='#E63946', alpha=0.22)

        ax2.plot(angles, val_b, color='#2563EB', linewidth=2.5, label=data_b['team_ja'])
        ax2.fill(angles, val_b, color='#2563EB', alpha=0.22)

        ax2.set_thetagrids(np.degrees(angles[:-1]), labels, fontsize=10, fontweight='bold')
        ax2.set_ylim(0, 100)
        ax2.set_yticks([20, 40, 60, 80, 100])
        ax2.set_yticklabels(['20', '40', '60', '80', '100'], fontsize=8, color='gray')
        ax2.legend(loc='upper right', bbox_to_anchor=(1.25, 1.1))
        st.pyplot(fig2)

    with sim_right:
        st.markdown("#### 🔍 データから見る試合の見どころ")
        highlights = []

        poss_diff = data_a['Score_Possession(%)'] - data_b['Score_Possession(%)']
        if abs(poss_diff) >= 25:
            dom_team = data_a['team_display'] if poss_diff > 0 else data_b['team_display']
            def_team = data_b['team_display'] if poss_diff > 0 else data_a['team_display']
            highlights.append(f"**【矛と盾の構図】** ボールを握って押し込む**{dom_team}**に対し、**{def_team}**が自陣で耐えてカウンターを狙う展開が予想されます。")
        elif data_a['Score_Possession(%)'] >= 65 and data_b['Score_Possession(%)'] >= 65:
            highlights.append(f"**【主導権の奪い合い】** ともにボール保持を好むスタイル同士。中盤での主導権争いとプレス回避の質が勝敗を分けます。")

        if data_a['Score_Def_Line_Height(m)'] >= 70 and data_b['Score_Long_Ball_Rate(%)'] >= 70:
            highlights.append(f"**【ハイラインの裏狙い】** 守備ラインが高い**{data_a['team_display']}**の背後へ、**{data_b['team_display']}**がロングボールを蹴り込んで一発で裏を取れるかが最大の焦点です。")
        elif data_b['Score_Def_Line_Height(m)'] >= 70 and data_a['Score_Long_Ball_Rate(%)'] >= 70:
            highlights.append(f"**【ハイラインの裏狙い】** 守備ラインが高い**{data_b['team_display']}**の背後へ、**{data_a['team_display']}**がロングボールを蹴り込んで一発で裏を取れるかが最大の焦点です。")

        if data_a['Score_Dribbles_per_Game'] >= 75 or data_b['Score_Dribbles_per_Game'] >= 75:
            drib_team = data_a['team_display'] if data_a['Score_Dribbles_per_Game'] >= data_b['Score_Dribbles_per_Game'] else data_b['team_display']
            highlights.append(f"**【個の打開力に注目】** **{drib_team}**のドリブル突破力が非常に高く、1対1の局面で守備ブロックをこじ開けられるかが鍵になります。")

        if data_a['Score_Cross_Rate(%)'] >= 75 or data_b['Score_Cross_Rate(%)'] >= 75:
            cross_team = data_a['team_display'] if data_a['Score_Cross_Rate(%)'] >= data_b['Score_Cross_Rate(%)'] else data_b['team_display']
            highlights.append(f"**【サイドからの空中戦】** **{cross_team}**がサイドからクロスを多用するスタイルのため、ゴール前の高さと跳ね返しの攻防が増える試合になります。")

        if not highlights:
            highlights.append("**【互角の戦術戦】** 極端なスタイルの偏りが少ないため、セットプレーや一瞬の決定機（シュートの質）をモノにした方が勝利に近づきます。")

        for h in highlights:
            st.success(h)

        st.markdown("#### 📋 戦術タイプ ＆ スタッツ比較")
        comp_df = pd.DataFrame({
            '指標': ['戦術タイプ', 'ボール支配率', '守備ライン高さ', 'ロングボール率', 'クロス攻撃率', 'ドリブル成功数', '決定機の質(xG)'],
            f'🔴 {data_a["team_display"]}': [
                data_a['Tactical_Type'],
                f"{data_a['Possession(%)']:.1f}%",
                f"{data_a['Def_Line_Height(m)']:.1f}m",
                f"{data_a['Long_Ball_Rate(%)']:.1f}%",
                f"{data_a['Cross_Rate(%)']:.1f}%",
                f"{data_a['Dribbles_per_Game']:.1f}回",
                f"{data_a['xG_per_Shot']:.3f}"
            ],
            f'🔵 {data_b["team_display"]}': [
                data_b['Tactical_Type'],
                f"{data_b['Possession(%)']:.1f}%",
                f"{data_b['Def_Line_Height(m)']:.1f}m",
                f"{data_b['Long_Ball_Rate(%)']:.1f}%",
                f"{data_b['Cross_Rate(%)']:.1f}%",
                f"{data_b['Dribbles_per_Game']:.1f}回",
                f"{data_b['xG_per_Shot']:.3f}"
            ]
        })
        st.dataframe(comp_df, hide_index=True, use_container_width=True)
