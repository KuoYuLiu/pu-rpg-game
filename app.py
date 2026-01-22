import streamlit as st
import pandas as pd
import plotly.express as px
import time
import random

# --- 1. 遊戲參數與 CSS 設定 ---
st.set_page_config(
    page_title="靜宜傳說：天賦覺醒 V7",
    page_icon="⚔️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    /* 全局深色主題 */
    .stApp {
        background: linear-gradient(180deg, #1e272e 0%, #000000 100%);
        color: #d2dae2;
    }
    
    /* 手機版面優化 */
    .block-container {
        padding-top: 1rem;
        padding-bottom: 5rem;
        padding-left: 0.5rem;
        padding-right: 0.5rem;
    }

    /* 數值儀表板 */
    .stat-box {
        background: rgba(47, 54, 64, 0.8);
        border: 1px solid #718093;
        border-radius: 8px;
        padding: 5px;
        text-align: center;
        font-size: 0.8em;
        color: #dcdde1;
    }
    .stat-val {
        font-size: 1.1em;
        font-weight: bold;
        color: #00d2d3;
    }

    /* 怪物卡片 */
    .monster-card {
        border: 2px solid #ff6b6b;
        background: linear-gradient(135deg, #2d3436 0%, #000000 74%);
        padding: 15px;
        border-radius: 12px;
        text-align: center;
        margin-bottom: 15px;
        box-shadow: 0 4px 20px rgba(255, 107, 107, 0.2);
    }
    
    /* 技能按鈕：強調直覺與速度感 */
    .stButton>button {
        background: linear-gradient(180deg, #353b48 0%, #1e272e 100%);
        color: #f5f6fa;
        border: 1px solid #7f8fa6;
        height: auto;
        min-height: 60px;
        white-space: normal;
        font-size: 15px; 
        font-weight: bold;
        border-radius: 12px;
        width: 100%;
        touch-action: manipulation;
        box-shadow: 0 4px 0px #2f3640;
        transition: all 0.1s;
    }
    .stButton>button:active {
        transform: translateY(4px);
        box-shadow: 0 0 0 #2f3640;
    }
    .stButton>button:hover {
        background: #0097e6;
        border-color: #00a8ff;
    }
    
    /* 推薦學系卡片 */
    .dept-card {
        background-color: rgba(255,255,255,0.08);
        border-left: 5px solid #00d2d3;
        padding: 10px;
        margin-bottom: 10px;
        border-radius: 5px;
    }
    
    /* 戰鬥日誌 */
    .battle-log {
        background-color: rgba(0,0,0,0.8);
        border: 1px solid #333;
        padding: 10px;
        height: 120px;
        overflow-y: auto;
        font-family: 'Courier New', monospace;
        font-size: 12px;
        margin-top: 10px;
        border-radius: 5px;
    }
    
    .log-dmg { color: #ff6b6b; }
    .log-heal { color: #1dd1a1; }
    .log-sys { color: #54a0ff; }
    .log-loot { color: #feca57; }
    .log-skill { color: #48dbfb; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# --- 2. 資料庫：學院、學系與技能 ---

# 靜宜大學系所資料
# 定義每個學院底下的具體學系
DEPARTMENTS = {
    "外語學院": ["英國語文學系", "西班牙語文學系", "日本語文學系"],
    "人文暨社會科學院": ["中國文學系", "社會工作與兒童少年福利學系", "台灣文學系", "法律學系", "生態人文學系", "大眾傳播學系"],
    "理學院": ["財務工程學系", "應用化學系", "食品營養學系", "化粧品科學系"],
    "管理學院": ["行銷與數位經營管理學系", "國際企業學系", "會計學系", "觀光事業學系", "財務金融學系"],
    "資訊學院": ["資訊工程學系", "資訊管理學系", "人工智慧應用學系", "資料科學暨大數據分析與應用學系"],
    "國際學院": ["寰宇管理學士學位學程", "寰宇外語教育學士學位學程", "智慧媒體與創新科技應用學士學位學程"]
}

CLASSES = {
    "外語學院": {"name": "吟遊詩人", "color": "#ffa801", "icon": "🗣️"},
    "人文暨社會科學院": {"name": "聖騎士", "color": "#ef5777", "icon": "🛡️"},
    "理學院": {"name": "煉金術士", "color": "#0be881", "icon": "⚗️"},
    "管理學院": {"name": "商業領主", "color": "#ff3f34", "icon": "⚖️"},
    "資訊學院": {"name": "虛空行者", "color": "#4bcffa", "icon": "💻"},
    "國際學院": {"name": "時空遊俠", "color": "#a55eea", "icon": "🌍"}
}

# 擴充後的直覺式技能庫 (Intuitive Skill Pool)
# 設計邏輯：讓選項更有「遊戲感」，但背後強烈對應該領域的思維模式
SKILL_LIBRARY = {
    "外語學院": [
        "🗣️ 異種語言破譯", "📜 古文明溝通術", "🎭 絕對魅惑之聲", "🌉 跨文化連結", "🦄 心靈感應", 
        "🌪️ 巴別塔詠唱", "🎻 戰場協奏曲", "🏳️ 和平外交協議"
    ],
    "人文暨社會科學院": [
        "⚖️ 絕對正義審判", "🛡️ 弱者守護光環", "🤝 群眾集結號令", "🕵️‍♂️ 社會結構洞察", "📜 歷史洪流借力", 
        "❤️ 同理心靈鏈結", "🌿 生態平衡結界", "📢 真理傳播擴音"
    ],
    "理學院": [
        "⚗️ 賢者之石煉成", "🧬 基因序列重組", "⚛️ 絕對零度凍結", "📊 機率波動預測", "🧪 強酸腐蝕噴霧", 
        "🔭 宇宙真理觀測", "💥 元素連鎖爆破", "🥗 營養能量轉化"
    ],
    "管理學院": [
        "💰 資本運作風暴", "📉 風險轉嫁護盾", "♟️ 絕對賽局佈局", "💎 價值最大化", "📊 藍海策略斬擊", 
        "🤝 契約強制執行", "🌪️ 市場壟斷力場", "🏰 資源帝國建立"
    ],
    "資訊學院": [
        "💻 原始碼覆寫", "⚡ 位元風暴斬擊", "🤖 AI 自動化防禦", "👾 系統漏洞駭入", "☁️ 雲端數據轟炸", 
        "🔒 絕對防火牆", "🕸️ 演算法羅網", "🕶️ 虛擬實境幻術"
    ],
    "國際學院": [
        "🌍 全球視野衛星", "🚀 異次元空間跳躍", "🗺️ 萬國適應體質", "🌪️ 文化融合漩渦", "🛫 跨界移動光速", 
        "👽 外星外交豁免", "🌐 網際網路穿梭", "🗽 自由意志光環"
    ]
}

LOOT_TABLE = [
    {"name": "⚔️ 勇者長劍", "type": "stat", "stat": "atk", "val": 3, "desc": "攻+3"},
    {"name": "🛡️ 秘銀盾牌", "type": "stat", "stat": "def", "val": 2, "desc": "防+2"},
    {"name": "👢 疾風之靴", "type": "stat", "stat": "eva", "val": 4, "desc": "閃+4%"},
    {"name": "🏺 吸血鬼之牙", "type": "stat", "stat": "leech", "val": 5, "desc": "吸血+5"},
    {"name": "💊 治療藥劑", "type": "active", "effect": "heal", "val": 60, "desc": "回60HP"},
    {"name": "💣 破壞手雷", "type": "active", "effect": "damage", "val": 100, "desc": "傷100"},
    {"name": "📜 知識卷軸", "type": "active", "effect": "xp", "val": 60, "desc": "+60EXP"},
    {"name": "💧 生命之水", "type": "revive", "desc": "復活"}
]

MONSTERS = [
    {"name": "迷惘史萊姆", "base_hp": 80, "base_atk": 12, "xp": 30},
    {"name": "焦慮哥布林", "base_hp": 120, "base_atk": 16, "xp": 45},
    {"name": "期中考魔狼", "base_hp": 160, "base_atk": 20, "xp": 60},
    {"name": "專題魔像", "base_hp": 220, "base_atk": 25, "xp": 80},
    {"name": "畢業守門人", "base_hp": 320, "base_atk": 30, "xp": 100},
    {"name": "未來的恐懼龍", "base_hp": 500, "base_atk": 35, "xp": 200}
]

# --- 3. 核心邏輯 ---

def generate_round_options():
    """隨機抽取3個帥氣招式，從快速直覺選擇中探索性向"""
    selected_colleges = random.sample(list(SKILL_LIBRARY.keys()), 3)
    options = []
    for col in selected_colleges:
        skill_name = random.choice(SKILL_LIBRARY[col])
        options.append({"college": col, "label": skill_name})
    st.session_state.current_options = options

def apply_stat_loot(item):
    if item['type'] == 'stat':
        st.session_state.stats[item['stat']] += item['val']

def gain_exp(amount):
    st.session_state.exp += amount
    add_log(f"<span class='log-sys'>✨ 獲得 {amount} EXP</span>")
    while st.session_state.exp >= st.session_state.next_level_exp:
        st.session_state.exp -= st.session_state.next_level_exp
        st.session_state.player_level += 1
        st.session_state.next_level_exp = int(st.session_state.next_level_exp * 1.4)
        
        # 升級獎勵
        st.session_state.max_hp += 30
        st.session_state.player_hp = st.session_state.max_hp
        st.session_state.stats['atk'] += 4
        st.session_state.stats['def'] += 2
        add_log(f"<span class='log-loot'>🎉 LEVEL UP! 等級提升至 Lv.{st.session_state.player_level}</span>")

def init_game():
    st.session_state.game_state = 'battle'
    st.session_state.player_level = 1
    st.session_state.exp = 0
    st.session_state.next_level_exp = 50
    st.session_state.player_hp = 150
    st.session_state.max_hp = 150
    st.session_state.stats = {"def": 3, "eva": 5, "atk": 5, "leech": 0}
    
    st.session_state.stage_level = 0
    raw_monsters = random.choices(MONSTERS, k=6)
    st.session_state.monster_path = []
    for i, mon in enumerate(raw_monsters):
        scale = 1 + (i * 0.25)
        new_mon = mon.copy()
        new_mon['hp'] = int(mon['base_hp'] * scale)
        new_mon['atk'] = int(mon['base_atk'] * scale)
        new_mon['max_hp'] = new_mon['hp']
        st.session_state.monster_path.append(new_mon)

    st.session_state.current_monster = st.session_state.monster_path[0]
    st.session_state.scores = {k: 0 for k in CLASSES.keys()}
    st.session_state.inventory = []
    st.session_state.log = ["<span class='log-sys'>系統: 靈魂連結建立... 戰鬥開始！</span>"]
    
    # --- 初始背包福利 (2瓶水 + 裝備) ---
    st.session_state.inventory.append({"name": "💧 生命之水", "type": "revive", "desc": "復活"})
    st.session_state.inventory.append({"name": "💧 生命之水", "type": "revive", "desc": "復活"})
    st.session_state.inventory.append({"name": "💊 治療藥劑", "type": "active", "effect": "heal", "val": 60, "desc": "回血"})
    starter_gear = random.choice([l for l in LOOT_TABLE if l['type'] == 'stat'])
    st.session_state.inventory.append(starter_gear)
    apply_stat_loot(starter_gear)
    
    generate_round_options()

def add_log(msg):
    st.session_state.log.insert(0, msg)

def use_item(index):
    item = st.session_state.inventory[index]
    if item['type'] == 'active':
        if item['effect'] == 'heal':
            recover = item['val']
            st.session_state.player_hp = min(st.session_state.player_hp + recover, st.session_state.max_hp)
            add_log(f"<span class='log-heal'>🥤 飲用{item['name']}，HP恢復 {recover}</span>")
        elif item['effect'] == 'damage':
            dmg = item['val']
            st.session_state.current_monster['hp'] -= dmg
            add_log(f"<span class='log-dmg'>💣 投擲{item['name']}，造成 {dmg} 傷害</span>")
        elif item['effect'] == 'xp':
            gain_exp(item['val'])
        st.session_state.inventory.pop(index)

def combat_turn(college):
    monster = st.session_state.current_monster
    skill_label = [opt['label'] for opt in st.session_state.current_options if opt['college'] == college][0]
    
    # 玩家攻擊
    base_dmg = random.randint(35, 50)
    total_dmg = base_dmg + st.session_state.stats['atk']
    # 爆擊判定
    if random.random() < 0.15:
        total_dmg = int(total_dmg * 1.5)
        crit_msg = " (CRITICAL!)"
    else:
        crit_msg = ""
        
    monster['hp'] -= total_dmg
    st.session_state.scores[college] += 1
    add_log(f"<span class='log-skill'>⚔️ 發動 {skill_label}!</span> {total_dmg}{crit_msg} 傷害")
    
    # 吸血
    if st.session_state.stats['leech'] > 0:
        heal = st.session_state.stats['leech']
        st.session_state.player_hp = min(st.session_state.player_hp + heal, st.session_state.max_hp)

    # 怪物反擊
    if monster['hp'] > 0:
        if random.randint(1, 100) <= st.session_state.stats['eva']:
            add_log(f"<span class='log-sys'>⚡ 殘影閃避！你躲過了攻擊！</span>")
        else:
            final_dmg = max(1, monster['atk'] - st.session_state.stats['def'])
            st.session_state.player_hp -= final_dmg
            add_log(f"<span class='log-dmg'>👾 {monster['name']}反擊! 受到 {final_dmg} 傷害</span>")

    generate_round_options()

def check_monster_death():
    monster = st.session_state.current_monster
    st.session_state.stage_level += 1
    add_log(f"<span class='log-loot'>✨ 擊敗 {monster['name']}！</span>")
    gain_exp(monster['xp'])
    
    # 掉寶 (高機率)
    if random.random() < 0.8:
        loot = random.choice(LOOT_TABLE)
        st.session_state.inventory.append(loot)
        if loot['type'] == 'stat':
            apply_stat_loot(loot)
            add_log(f"<span class='log-loot'>🎁 獲得裝備: {loot['name']} (屬性提升)</span>")
        else:
            add_log(f"<span class='log-loot'>🎁 獲得道具: {loot['name']}</span>")
            
    if st.session_state.stage_level >= len(st.session_state.monster_path):
        st.session_state.game_state = 'result'
        st.session_state.result_type = 'victory'
    else:
        st.session_state.current_monster = st.session_state.monster_path[st.session_state.stage_level]
        generate_round_options()

def try_revive():
    revive_idx = -1
    for i, item in enumerate(st.session_state.inventory):
        if item['type'] == 'revive':
            revive_idx = i
            break
            
    if revive_idx != -1:
        st.session_state.inventory.pop(revive_idx)
        st.session_state.player_hp = int(st.session_state.max_hp * 0.7)
        add_log(f"<span class='log-sys'>💧 生命之水發動! 復活!</span>")
    else:
        st.session_state.game_state = 'result'
        st.session_state.result_type = 'defeat'

# --- 4. 介面渲染 ---

if 'game_state' not in st.session_state:
    st.session_state.game_state = 'intro'

# [State: Intro]
if st.session_state.game_state == 'intro':
    st.title("⚔️ 靜宜傳說：天賦覺醒")
    st.markdown("### Gamified Aptitude Test RPG")
    st.info("💡 **玩法說明**：\n請憑「直覺」選擇最帥氣或最想使用的招式來攻擊怪物。你的戰鬥風格將揭示你潛在的命定學系。")
    name = st.text_input("輸入你的冒險代號", "天選之人")
    if st.button("拔劍覺醒 (Start)", type="primary", use_container_width=True):
        st.session_state.user_name = name
        init_game()
        st.rerun()

# [State: Battle]
elif st.session_state.game_state == 'battle':
    
    if st.session_state.current_monster['hp'] <= 0:
        check_monster_death()
        st.rerun()
    if st.session_state.player_hp <= 0:
        try_revive()
        st.rerun()

    # --- UI: 數值儀表板 ---
    c1, c2, c3 = st.columns(3)
    with c1: st.markdown(f"<div class='stat-box'>Lv.<br><span class='stat-val'>{st.session_state.player_level}</span></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='stat-box'>HP<br><span class='stat-val'>{st.session_state.player_hp}</span></div>", unsafe_allow_html=True)
    with c3: 
        revive_count = sum(1 for i in st.session_state.inventory if i['type'] == 'revive')
        st.markdown(f"<div class='stat-box'>生命水<br><span class='stat-val'>{revive_count}</span></div>", unsafe_allow_html=True)
    
    c4, c5, c6 = st.columns(3)
    with c4: st.markdown(f"<div class='stat-box'>ATK<br><span class='stat-val'>{st.session_state.stats['atk']}</span></div>", unsafe_allow_html=True)
    with c5: st.markdown(f"<div class='stat-box'>DEF<br><span class='stat-val'>{st.session_state.stats['def']}</span></div>", unsafe_allow_html=True)
    with c6: st.markdown(f"<div class='stat-box'>EVA<br><span class='stat-val'>{st.session_state.stats['eva']}%</span></div>", unsafe_allow_html=True)

    # --- UI: 怪物 ---
    mon = st.session_state.current_monster
    st.markdown(f"""
    <div class='monster-card'>
        <h3>👾 {mon['name']}</h3>
        <div style="background:#333; height:12px; border-radius:6px; margin: 8px 0;">
            <div style="width:{min(100, max(0, (mon['hp']/mon['max_hp'])*100))}%; background:#ff4757; height:100%; border-radius:6px; transition: width 0.3s;"></div>
        </div>
        <small>HP: {mon['hp']} / {mon['max_hp']} | 攻: {mon['atk']}</small>
    </div>
    """, unsafe_allow_html=True)

    # --- UI: 招式按鈕 ---
    st.markdown("##### ⚡ 直覺選擇你的招式")
    if 'current_options' in st.session_state:
        cols = st.columns(3)
        for idx, opt in enumerate(st.session_state.current_options):
            with cols[idx]:
                if st.button(f"{opt['label']}", key=f"btn_{opt['label']}", use_container_width=True):
                    combat_turn(opt['college'])
                    st.rerun()

    # --- UI: 背包 & 日誌 ---
    with st.expander("🎒 物品與戰報", expanded=True):
        xp_pct = min(1.0, st.session_state.exp / st.session_state.next_level_exp)
        st.progress(xp_pct, text=f"EXP: {st.session_state.exp}/{st.session_state.next_level_exp}")
        
        inv_items = [i for i in st.session_state.inventory if i['type'] == 'active']
        if inv_items:
            icols = st.columns(4)
            for i, item in enumerate(st.session_state.inventory):
                if item['type'] == 'active':
                    with icols[i % 4]:
                        if st.button(f"{item['name']}", key=f"inv_{i}", on_click=use_item, args=(i,), help=item['desc'], use_container_width=True):
                            pass
        else:
            st.caption("背包無主動道具")

        log_html = "<br>".join(st.session_state.log)
        st.markdown(f"<div class='battle-log'>{log_html}</div>", unsafe_allow_html=True)

# [State: Result]
elif st.session_state.game_state == 'result':
    scores = st.session_state.scores
    
    # 找出最高分學院
    if sum(scores.values()) == 0:
        best_college = list(CLASSES.keys())[0] # 預設
    else:
        # 排序分數 (高到低)
        sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        best_college = sorted_scores[0][0]
        second_college = sorted_scores[1][0] if len(sorted_scores) > 1 else None

    cls_data = CLASSES[best_college]

    if st.session_state.result_type == 'victory':
        st.balloons()
        st.title("🏆 傳說達成")
        msg = "你的戰鬥風格揭示了你的天賦！"
    else:
        st.error("☠️ 戰鬥結束")
        msg = "雖然倒下，但你的靈魂光芒已無法隱藏。"

    st.markdown(f"""
    <div style="background: rgba(255,255,255,0.05); padding: 20px; border-radius: 12px; text-align: center;">
        <h3>你的靈魂職業：<span style="color: {cls_data['color']}">{cls_data['name']}</span></h3>
        <p>核心歸屬學院：<strong>{best_college}</strong></p>
    </div>
    """, unsafe_allow_html=True)

    # 雷達圖
    df = pd.DataFrame(dict(r=list(scores.values()), theta=list(scores.keys())))
    fig = px.line_polar(df, r='r', theta='theta', line_close=True)
    fig.update_traces(fill='toself', line_color=cls_data['color'])
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white", size=12),
        margin=dict(l=40, r=40, t=20, b=20),
        polar=dict(
            bgcolor="rgba(0,0,0,0.5)",
            radialaxis=dict(visible=True, showticklabels=False)
        )
    )
    st.plotly_chart(fig, use_container_width=True)

    # --- 關鍵更新：精準學系推薦 ---
    st.markdown("### 🔮 靈魂共鳴學系推薦 (Top 3)")
    st.caption("根據你的戰鬥選擇，系統演算出最適合你的具體學系：")

    # 推薦邏輯：
    # 1. 優先推薦第一名學院的所有科系
    # 2. 如果第一名學院科系很多，隨機挑選 3 個 (模擬推薦)
    # 3. 如果想更精準，可以加入第二名學院的科系
    
    recom_depts = []
    # 先拿第一名學院的系
    recom_depts.extend([{"dept": d, "col": best_college} for d in DEPARTMENTS[best_college]])
    
    # 為了多樣性，如果第二名分數很接近 (>第一名分數的一半)，也混入第二名的系
    if second_college and scores[second_college] > scores[best_college] * 0.6:
        recom_depts.extend([{"dept": d, "col": second_college} for d in DEPARTMENTS[second_college]])
    
    # 隨機挑選 3 個展示 (但在這裡為了固定體驗，我們先取前3個或混和)
    # 更好的做法是：如果有混入第二名，隨機洗牌後取前3
    random.shuffle(recom_depts)
    final_recom = recom_depts[:3]

    for item in final_recom:
        st.markdown(f"""
        <div class="dept-card">
            <h4 style="margin:0; color: #00d2d3;">{item['dept']}</h4>
            <small style="color: #aaa;">所屬：{item['col']}</small>
        </div>
        """, unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.link_button("🏫 前往招生網查看", "https://adms.pu.edu.tw/", use_container_width=True)
    with c2:
        if st.button("🔄 繼承意志 (Restart)", use_container_width=True):
            st.session_state.game_state = 'intro'
            st.rerun()