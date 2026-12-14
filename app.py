import json
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Chiến Tranh Hiện Đại RTS - Phe Xanh Dương",
    page_icon="⚔️",
    layout="wide",
)

MAX_POP = 50
CENTER_CP_INCOME_PER_SEC = 12
PREP_DURATION = 20.0

DIFFICULTY_CONFIG = {
    "Dễ": {
        "spawn_interval": 5.0,
        "max_enemies": 14,
        "max_enemy_tanks": 1,
        "enemy_hp_mult": 0.85,
        "enemy_spd_mult": 1.45,
        "batch_min": 1,
        "batch_max": 2,
        "heavy_chance": 0.10,
        "desc": "Nhịp độ chậm, địch ít xe tăng — phù hợp làm quen chiến thuật."
    },
    "Thường": {
        "spawn_interval": 3.2,
        "max_enemies": 22,
        "max_enemy_tanks": 2,
        "enemy_hp_mult": 1.0,
        "enemy_spd_mult": 1.65,
        "batch_min": 2,
        "batch_max": 3,
        "heavy_chance": 0.18,
        "desc": "Cân bằng giữa phòng thủ cứ điểm và tổ chức phản công."
    },
    "Khó": {
        "spawn_interval": 2.2,
        "max_enemies": 30,
        "max_enemy_tanks": 3,
        "enemy_hp_mult": 1.2,
        "enemy_spd_mult": 1.75,
        "batch_min": 2,
        "batch_max": 4,
        "heavy_chance": 0.24,
        "desc": "Địch tấn công dồn dập, có giới hạn số Xe Tăng để đội hình đa dạng hơn."
    },
}

UNIT_CONFIG = [
    {"key": "1", "id": "Tho_Mo", "name": "Thợ Mỏ", "cost": 60, "pop": 1, "cd": 1.2, "hp": 70, "spd": 2.9, "rng": 0, "vision": 165, "dmg": 0, "rate": 99, "r": 11, "color": "#0284C7", "accent": "#FACC15", "canHide": True},
    {"key": "2", "id": "Bo_Binh", "name": "Bộ Binh", "cost": 50, "pop": 1, "cd": 1.0, "hp": 100, "spd": 3.1, "rng": 125, "vision": 175, "dmg": 15, "rate": 0.6, "r": 11, "color": "#2B6CB0", "accent": "#63B3ED", "canHide": True},
    {"key": "3", "id": "UAV", "name": "UAV Trinh Sát", "cost": 70, "pop": 1, "cd": 1.5, "hp": 50, "spd": 5.6, "rng": 0, "vision": 300, "dmg": 0, "rate": 99, "r": 12, "color": "#1A365D", "accent": "#00E5FF", "canHide": False},
    {"key": "4", "id": "RPG", "name": "Chống Tăng", "cost": 80, "pop": 1, "cd": 2.0, "hp": 85, "spd": 2.7, "rng": 165, "vision": 185, "dmg": 25, "rate": 2.4, "r": 11, "color": "#2C5282", "accent": "#4299E1", "canHide": True},
    {"key": "5", "id": "Ban_Tia", "name": "Bắn Tỉa", "cost": 100, "pop": 2, "cd": 2.5, "hp": 60, "spd": 2.8, "rng": 265, "vision": 235, "dmg": 75, "rate": 2.8, "r": 11, "color": "#2B6CB0", "accent": "#90CDF4", "canHide": True},
    {"key": "6", "id": "Phao_Binh", "name": "Pháo Binh", "cost": 150, "pop": 2, "cd": 2.6, "hp": 115, "spd": 2.35, "rng": 295, "vision": 220, "dmg": 40, "rate": 1.45, "r": 14, "color": "#1E40AF", "accent": "#7DD3FC", "canHide": False},
    {"key": "7", "id": "Xe_Tang", "name": "Xe Tăng", "cost": 200, "pop": 4, "cd": 4.0, "hp": 400, "spd": 2.0, "rng": 195, "vision": 190, "dmg": 60, "rate": 2.1, "r": 19, "color": "#1D4ED8", "accent": "#60A5FA", "canHide": False},
    {"key": "8", "id": "MLRS", "name": "Pháo MLRS", "cost": 250, "pop": 5, "cd": 5.0, "hp": 140, "spd": 1.85, "rng": 355, "vision": 170, "dmg": 35, "rate": 4.5, "r": 17, "color": "#1E3A8A", "accent": "#38BDF8", "canHide": False},
]

if "matches" not in st.session_state:
    st.session_state.matches = []

with st.sidebar:
    st.title("🎖️ Bộ Tư Lệnh Phe Xanh")
    st.caption("Mục tiêu: Phá hủy **Nhà Chính Địch** ở cuối bản đồ để giành chiến thắng!")

    difficulty = st.radio(
        "Chọn chế độ chơi:",
        options=["Dễ", "Thường", "Khó"],
        index=1,
        horizontal=True,
    )
    diff_cfg = DIFFICULTY_CONFIG[difficulty]
    st.info(f"**Chế độ {difficulty}:** {diff_cfg['desc']}")

    st.markdown(
        f"**Điều khiển chuột:**\n"
        "- **Kéo chuột trái:** Quét chọn quân\n"
        "- **Bấm chuột phải:** Chọn đích đến cho quân\n"
        "- **Bấm chuột trái (khi đang chọn quân):** Hủy chọn quân\n\n"
        f"**Kinh tế & Quân số (Tối đa {MAX_POP}):**\n"
        "- **Thợ Mỏ:** đào Mỏ Vàng (`+$80`/chuyến)\n"
        "- **Trụ Thủ 2 bên:** tự động khai hỏa và có thể phá hủy\n"
        "- **Cứ Điểm Trung Tâm:** giữ vững để nhận `+$12/s`\n"
        "- Thợ Mỏ / Bộ Binh / UAV / Chống Tăng: `1` quân\n"
        "- Bắn Tỉa / Pháo Binh: `2` quân | Xe Tăng: `4` quân | MLRS: `5` quân"
    )

    st.divider()
    st.subheader("Ghi nhận kết quả ván")
    kills_input = st.number_input("Số địch đã hạ", min_value=0, max_value=999, value=0)
    result_input = st.selectbox("Kết quả trận", ["Thắng", "Thua"])
    if st.button("Lưu lượt chơi", use_container_width=True):
        st.session_state.matches.append({"mode": difficulty, "result": result_input, "kills": int(kills_input)})
        st.success("Đã lưu kết quả!")

    if st.session_state.matches:
        st.write("**Lịch sử gần đây:**")
        for idx, m in enumerate(reversed(st.session_state.matches[-5:]), start=1):
            st.write(f"- #{idx} [{m['mode']}]: **{m['result']}** ({m['kills']} địch)")

st.markdown(f"### ⚔️ Chiến Tranh Hiện Đại — Chế Độ: **{difficulty}**")

unit_json = json.dumps(UNIT_CONFIG)
diff_json = json.dumps(diff_cfg)

html_game = f"""
<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; user-select: none; }}
  body {{
    background: transparent;
    color: #eef2f6;
    font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
  }}
  .wrap {{
    position: relative;
    width: 1160px;
    max-width: 100%;
    background: #141b24;
    border: 2px solid #253344;
    border-radius: 10px;
    overflow: hidden;
    box-shadow: 0 8px 32px rgba(0,0,0,0.5);
  }}
  .hud {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 9px 14px;
    background: #0f1620;
    border-bottom: 1px solid #1e293b;
    font-weight: 700;
    font-size: 13px;
  }}
  .hud-left {{ display: flex; gap: 14px; flex-wrap: wrap; align-items: center; }}
  .money {{ color: #FACC15; }}
  .pop {{ color: #93C5FD; }}
  .hq-hp {{ color: #38BDF8; }}
  .enemy-hq {{ color: #F87171; }}
  .kills {{ color: #F59E0B; }}
  .phase-badge {{
    padding: 2px 8px;
    border-radius: 5px;
    font-size: 12px;
    background: #1e3a8a;
    color: #93C5FD;
    border: 1px solid #3b82f6;
  }}
  .phase-badge.combat {{
    background: #7f1d1d;
    color: #fca5a5;
    border-color: #ef4444;
  }}
  button.reset {{
    background: #1e293b;
    color: #fff;
    border: 1px solid #334155;
    padding: 4px 10px;
    border-radius: 6px;
    cursor: pointer;
    font-weight: 600;
  }}
  button.reset:hover {{ background: #2b3a50; }}
  canvas {{ display: block; width: 100%; height: auto; background: #222e36; cursor: crosshair; }}
  .cmd-strip {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 7px 10px;
    background: #111822;
    border-top: 1px solid #1e293b;
    gap: 10px;
    flex-wrap: wrap;
  }}
  .cmd-buttons {{ display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }}
  .cmd-btn {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 12px;
    border-radius: 7px;
    border: 1.5px solid #334155;
    background: #1a2536;
    color: #e2e8f0;
    font-size: 12.5px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.1s;
  }}
  .cmd-btn:hover {{ filter: brightness(1.12); }}
  .cmd-btn.attack {{
    border-color: #ef4444;
    background: #2b161b;
    color: #fca5a5;
  }}
  .cmd-btn.attack.active {{
    background: #991b1b;
    color: #ffffff;
    box-shadow: 0 0 10px rgba(239, 68, 68, 0.45);
  }}
  .cmd-btn.defend {{
    border-color: #38bdf8;
    background: #13283d;
    color: #bae6fd;
  }}
  .cmd-btn.defend.active {{
    background: #0369a1;
    color: #ffffff;
    box-shadow: 0 0 10px rgba(56, 189, 248, 0.45);
  }}
  .cmd-btn.hq-guard {{
    border-color: #34d399;
    background: #102a25;
    color: #a7f3d0;
  }}
  .cmd-btn.hq-guard:hover {{
    background: #065f46;
    color: #ffffff;
  }}
  .cmd-hint {{
    font-size: 11.5px;
    color: #94a3b8;
  }}
  .bar {{
    display: grid;
    grid-template-columns: repeat(8, 1fr);
    gap: 6px;
    padding: 9px;
    background: #0f1620;
    border-top: 1px solid #1e293b;
  }}
  .ubtn {{
    position: relative;
    background: #152232;
    border: 1.5px solid #254163;
    border-radius: 8px;
    padding: 7px 4px;
    color: #fff;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 2px;
    overflow: hidden;
    transition: all 0.1s;
  }}
  .ubtn:hover {{ background: #1c334e; border-color: #3b82f6; }}
  .ubtn.disabled {{ opacity: 0.4; cursor: not-allowed; border-color: #1a2a3a; }}
  .utop {{ width: 100%; display: flex; justify-content: space-between; font-size: 10px; color: #94a3b8; }}
  .uname {{ font-size: 12px; font-weight: 700; color: #93C5FD; }}
  .ucost {{ font-size: 11.5px; font-weight: 700; color: #FACC15; }}
  .cd {{
    position: absolute; inset: 0; background: rgba(10,18,30,0.78);
    display: none; align-items: center; justify-content: center;
    font-weight: 800; font-size: 14px; color: #60A5FA;
  }}
  .overlay-end {{
    position: absolute;
    inset: 0;
    background: rgba(9, 13, 22, 0.84);
    display: none;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 14px;
    z-index: 20;
    text-align: center;
    padding: 20px;
  }}
  .overlay-end h2 {{ font-size: 32px; letter-spacing: 1px; }}
  .overlay-end p {{ font-size: 15px; color: #cbd5e1; }}
  .overlay-end button {{
    background: #2563eb;
    color: #fff;
    border: none;
    padding: 10px 22px;
    border-radius: 8px;
    font-size: 15px;
    font-weight: 700;
    cursor: pointer;
  }}
  .overlay-end button:hover {{ background: #1d4ed8; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="hud">
    <div class="hud-left">
      <div class="phase-badge" id="phaseBadge">CHUẨN BỊ: 20.0s</div>
      <div class="money">VÀNG: $<span id="money">200</span> (<span id="centerIncome">+0/s</span>)</div>
      <div class="pop">QUÂN SỐ: <span id="pop">0</span> / {MAX_POP}</div>
      <div class="hq-hp">NHÀ CHÍNH TA: <span id="blueHqHp">2500</span></div>
      <div class="enemy-hq">NHÀ CHÍNH ĐỊCH: <span id="redHqHp">2500</span></div>
      <div class="kills">ĐÃ HẠ: <span id="kills">0</span></div>
    </div>
    <button class="reset" onclick="resetGame()">Chơi lại</button>
  </div>

  <div style="position: relative;">
    <canvas id="c" width="1160" height="620"></canvas>
    <div class="overlay-end" id="endOverlay">
      <h2 id="endTitle">CHIẾN THẮNG!</h2>
      <p id="endSubtitle">Nhà chính địch đã bị phá hủy hoàn toàn.</p>
      <button onclick="resetGame()">Chơi trận mới</button>
    </div>
  </div>

  <div class="cmd-strip">
    <div class="cmd-buttons">
      <button class="cmd-btn attack" id="btnAttack" onclick="setStanceForSelected('attack')">
        <span>⚔️ Tấn Công [A]</span>
      </button>
      <button class="cmd-btn defend" id="btnDefend" onclick="setStanceForSelected('defend')">
        <span>🛡️ Phòng Thủ [D]</span>
      </button>
      <button class="cmd-btn hq-guard" id="btnGuardHq" onclick="orderSelectedToDefendHQ()">
        <span>🏠 Thủ Nhà Chính [H]</span>
      </button>
    </div>
    <div class="cmd-hint" id="stanceStatus">
      Trụ thủ 2 bên có thể phá hủy • Kéo chuột trái để chọn • Chuột phải chọn đích • Chuột trái hủy chọn
    </div>
  </div>
  <div class="bar" id="bar"></div>
</div>

<script>
const UNIT_DEFS = {unit_json};
const DIFF = {diff_json};
const MAX_POP = {MAX_POP};
const CENTER_INCOME = {CENTER_CP_INCOME_PER_SEC};
const PREP_DURATION = {PREP_DURATION};

const ENEMY_NAMES = {{
  "Bo_Binh": "Bộ Binh Địch",
  "RPG": "Chống Tăng Địch",
  "Xe_Tang": "Xe Tăng Địch",
  "MLRS": "Pháo MLRS Địch",
  "Tho_Mo_Dich": "Thợ Mỏ Địch"
}};

const MAX_ENEMY_MINERS = 3;

const canvas = document.getElementById("c");
const ctx = canvas.getContext("2d");

const fogCanvas = document.createElement("canvas");
fogCanvas.width = canvas.width;
fogCanvas.height = canvas.height;
const fogCtx = fogCanvas.getContext("2d");

let money = 200, enemyGold = 200, kills = 0, prepTimer = PREP_DURATION, centerIncomeTimer = 0, enemyTimer = 0;
let units = [], enemies = [], enemyMiners = [], towers = [], bullets = [], explosions = [], strongholds = [], hideSpots = [], goldMines = [];
let blueHQ = null, redHQ = null;
let gameOver = false;
let cooldowns = {{}}, dragBox = null;
let mousePos = {{ x: -999, y: -999 }};
let hoveredUnit = null;

const bar = document.getElementById("bar");
UNIT_DEFS.forEach(def => {{
  cooldowns[def.id] = 0;
  const btn = document.createElement("button");
  btn.className = "ubtn";
  btn.id = "btn_" + def.id;
  btn.innerHTML = `
    <div class="utop"><span>[${{def.key}}] • ${{def.pop}}q</span><span>${{def.cd}}s</span></div>
    <div class="uname">${{def.name}}</div>
    <div class="ucost">$${{def.cost}}</div>
    <div class="cd" id="cd_${{def.id}}"></div>
  `;
  btn.onclick = () => buyUnit(def.id);
  bar.appendChild(btn);
}});

function getUsedPop() {{
  return units.reduce((sum, u) => sum + (u.pop || 1), 0);
}}

function initMapFeatures() {{
  const w = canvas.width;
  const h = canvas.height;
  const hpMult = DIFF.enemy_hp_mult || 1.0;

  blueHQ = {{
    id: "HQ_BLUE",
    name: "Nhà Chính Phe Xanh",
    isEnemy: false,
    x: 80,
    y: h / 2,
    r: 36,
    hp: 2500,
    maxHp: 2500,
    vision: 250
  }};

  redHQ = {{
    id: "HQ_RED",
    name: "Nhà Chính Phe Đỏ",
    isEnemy: true,
    x: w - 80,
    y: h / 2,
    r: 36,
    hp: 2500,
    maxHp: 2500
  }};

  const redTowerHp = Math.round(650 * hpMult);
  const redTowerDmg = Math.round(28 * hpMult);

  towers = [
    {{ id: "TOWER_BLUE_TOP", name: "Trụ Thủ Bắc (Ta)", isEnemy: false, isTower: true, x: 175, y: h / 2 - 115, r: 20, hp: 650, maxHp: 650, rng: 215, dmg: 28, rate: 1.1, fireCd: 0.4, angle: 0 }},
    {{ id: "TOWER_BLUE_BOT", name: "Trụ Thủ Nam (Ta)", isEnemy: false, isTower: true, x: 175, y: h / 2 + 115, r: 20, hp: 650, maxHp: 650, rng: 215, dmg: 28, rate: 1.1, fireCd: 0.4, angle: 0 }},
    {{ id: "TOWER_RED_TOP",  name: "Trụ Thủ Bắc (Địch)", isEnemy: true,  isTower: true, x: w - 175, y: h / 2 - 115, r: 20, hp: redTowerHp, maxHp: redTowerHp, rng: 215, dmg: redTowerDmg, rate: 1.15, fireCd: 0.4, angle: Math.PI }},
    {{ id: "TOWER_RED_BOT",  name: "Trụ Thủ Nam (Địch)", isEnemy: true,  isTower: true, x: w - 175, y: h / 2 + 115, r: 20, hp: redTowerHp, maxHp: redTowerHp, rng: 215, dmg: redTowerDmg, rate: 1.15, fireCd: 0.4, angle: Math.PI }}
  ];

  strongholds = [
    {{ id: "CP_NORTH", name: "Tiền Đồn Bắc", x: Math.round(w * 0.34), y: Math.round(h * 0.22), r: 42, progress: 0, owner: "neutral" }},
    {{ id: "CP_MID",   name: "Cứ Điểm Trung Tâm (+$12/s)", x: Math.round(w * 0.50), y: Math.round(h * 0.50), r: 54, progress: 0, owner: "neutral" }},
    {{ id: "CP_SOUTH", name: "Tiền Đồn Nam", x: Math.round(w * 0.66), y: Math.round(h * 0.78), r: 42, progress: 0, owner: "neutral" }}
  ];

  goldMines = [
    {{ id: "GOLD_BLUE_1", name: "Mỏ Vàng Tây Bắc", x: 185, y: 155, r: 22, goldLeft: 6000, maxGold: 6000 }},
    {{ id: "GOLD_BLUE_2", name: "Mỏ Vàng Tây Nam", x: 185, y: h - 155, r: 22, goldLeft: 6000, maxGold: 6000 }},
    {{ id: "GOLD_RED_1",  name: "Mỏ Vàng Đông Bắc", x: w - 185, y: 155, r: 22, goldLeft: 6000, maxGold: 6000 }},
    {{ id: "GOLD_RED_2",  name: "Mỏ Vàng Đông Nam", x: w - 185, y: h - 155, r: 22, goldLeft: 6000, maxGold: 6000 }}
  ];

  hideSpots = [
    {{ x: 300, y: Math.round(h * 0.50), r: 42 }},
    {{ x: w - 300, y: Math.round(h * 0.50), r: 42 }},
    {{ x: Math.round(w * 0.50), y: 135, r: 40 }},
    {{ x: Math.round(w * 0.50), y: h - 135, r: 40 }}
  ];
}}

function makeFriendlyUnit(def, x, y) {{
  return {{
    ...def,
    maxHp: def.hp,
    isEnemy: false,
    x,
    y,
    angle: 0,
    selected: false,
    stance: "defend",
    hidden: false,
    targetX: null,
    targetY: null,
    fireCd: 0,
    idleTime: 0,
    carryGold: 0,
    mineTimer: 0,
    assignedMineId: null
  }};
}}

function spawnEnemyMiner() {{
  if (enemyMiners.length >= MAX_ENEMY_MINERS) return;
  const spdMult = DIFF.enemy_spd_mult || 1.65;
  enemyMiners.push({{
    id: "Tho_Mo_Dich",
    name: ENEMY_NAMES["Tho_Mo_Dich"],
    isEnemy: true,
    isMiner: true,
    canHide: true,
    hidden: false,
    x: canvas.width - 135 + (Math.random() - 0.5) * 25,
    y: canvas.height / 2 + (Math.random() - 0.5) * 80,
    angle: Math.PI,
    hp: 70,
    maxHp: 70,
    spd: +(1.75 * spdMult * 0.65).toFixed(2),
    r: 11,
    carryGold: 0,
    mineTimer: 0,
    assignedMineId: null
  }});
}}

function ensureEnemyMiners() {{
  while (enemyMiners.length < MAX_ENEMY_MINERS) {{
    spawnEnemyMiner();
  }}
}}

function getCombatSpawnPos() {{
  const sx = 232 + (Math.random() - 0.5) * 28;
  const sy = canvas.height / 2 + (Math.random() - 0.5) * 150;
  return {{ x: sx, y: sy }};
}}

function buyUnit(id) {{
  if (gameOver) return;
  const def = UNIT_DEFS.find(u => u.id === id);
  if (!def || cooldowns[id] > 0 || money < def.cost) return;
  if (getUsedPop() + def.pop > MAX_POP) return;

  money -= def.cost;
  cooldowns[id] = def.cd;

  if (id === "Tho_Mo") {{
    units.push(makeFriendlyUnit(
      def,
      132 + (Math.random() - 0.5) * 24,
      canvas.height / 2 + (Math.random() - 0.5) * 70
    ));
  }} else {{
    const pos = getCombatSpawnPos();
    units.push(makeFriendlyUnit(def, pos.x, pos.y));
  }}
}}

function setStanceForSelected(stance) {{
  const selected = units.filter(u => u.selected && u.id !== "Tho_Mo");
  if (selected.length === 0) return;
  selected.forEach((u, idx) => {{
    u.stance = stance;
    if (stance === "defend") {{
      u.targetX = null;
      u.targetY = null;
    }} else if (stance === "attack") {{
      const spreadY = (idx - (selected.length - 1) / 2) * 26;
      u.targetX = redHQ.x - 45;
      u.targetY = Math.max(70, Math.min(canvas.height - 70, redHQ.y + spreadY));
    }}
  }});
  syncStanceButtons();
}}

function orderSelectedToDefendHQ() {{
  const selected = units.filter(u => u.selected && u.id !== "Tho_Mo");
  if (selected.length === 0) return;

  selected.forEach((u, idx) => {{
    const angle = (idx / Math.max(1, selected.length)) * Math.PI * 2;
    const radius = 56 + (idx % 2) * 16;
    u.stance = "defend";
    u.targetX = Math.max(36, Math.min(canvas.width - 36, blueHQ.x + Math.cos(angle) * radius));
    u.targetY = Math.max(36, Math.min(canvas.height - 36, blueHQ.y + Math.sin(angle) * radius));
  }});

  syncStanceButtons();
  document.getElementById("stanceStatus").textContent = `Đã lệnh ${{selected.length}} đơn vị quay về thủ Nhà Chính Xanh`;
}}

function syncStanceButtons() {{
  const btnAtk = document.getElementById("btnAttack");
  const btnDef = document.getElementById("btnDefend");
  const statusEl = document.getElementById("stanceStatus");
  const selected = units.filter(u => u.selected);

  btnAtk.classList.remove("active");
  btnDef.classList.remove("active");

  if (selected.length === 0) {{
    statusEl.textContent = "Trụ thủ 2 bên có thể phá hủy • Kéo chuột trái để chọn • Chuột phải chọn đích • Chuột trái hủy chọn";
    return;
  }}

  const combatSel = selected.filter(u => u.id !== "Tho_Mo");
  const actionHint = "Bấm chuột phải chọn đích đến • Bấm chuột trái để hủy chọn";

  if (combatSel.length === 0) {{
    statusEl.textContent = `Đã chọn Thợ Mỏ • ${{actionHint}}`;
    return;
  }}

  const atkCount = combatSel.filter(u => u.stance === "attack").length;
  const defCount = combatSel.filter(u => u.stance === "defend").length;

  if (atkCount > 0 && defCount === 0) {{
    btnAtk.classList.add("active");
    statusEl.textContent = `Đã chọn ${{combatSel.length}} đơn vị [TẤN CÔNG] • ${{actionHint}}`;
  }} else if (defCount > 0 && atkCount === 0) {{
    btnDef.classList.add("active");
    statusEl.textContent = `Đã chọn ${{combatSel.length}} đơn vị [PHÒNG THỦ] • ${{actionHint}}`;
  }} else {{
    statusEl.textContent = `Đã chọn ${{combatSel.length}} đơn vị hỗn hợp • ${{actionHint}}`;
  }}
}}

function spawnEnemy(type = "Bo_Binh") {{
  if (enemies.length >= DIFF.max_enemies) return;
  const activeTanks = enemies.filter(e => e.id === "Xe_Tang").length;
  const maxTanks = DIFF.max_enemy_tanks || 3;
  if (type === "Xe_Tang" && activeTanks >= maxTanks) {{
    type = Math.random() < 0.5 ? "RPG" : "Bo_Binh";
  }}

  const isTank = type === "Xe_Tang";
  const isArtillery = type === "MLRS";
  const isRpg = type === "RPG";
  const hpMult = DIFF.enemy_hp_mult;
  const spdMult = DIFF.enemy_spd_mult || 1.65;

  const baseHp = isTank ? 320 : (isArtillery ? 130 : (isRpg ? 80 : 85));
  const scaledHp = Math.round(baseHp * hpMult);
  const baseSpd = isTank ? 1.15 : (isArtillery ? 1.15 : (isRpg ? 1.65 : 1.85));

  enemies.push({{
    id: type,
    name: ENEMY_NAMES[type] || "Quân Địch",
    isEnemy: true,
    canHide: !isTank && !isArtillery,
    hidden: false,
    x: canvas.width - 125 - Math.random() * 35,
    y: 80 + Math.random() * (canvas.height - 160),
    angle: Math.PI,
    hp: scaledHp,
    maxHp: scaledHp,
    spd: +(baseSpd * spdMult * 0.65).toFixed(2),
    rng: isArtillery ? 325 : (isTank ? 185 : (isRpg ? 165 : 130)),
    dmg: isTank ? 45 : (isArtillery ? 30 : (isRpg ? 35 : 12)),
    rate: isTank ? 2.3 : (isArtillery ? 4.2 : (isRpg ? 2.5 : 0.95)),
    r: isTank ? 17 : (isArtillery ? 15 : 11),
    fireCd: 0.4 + Math.random() * 0.6,
    guardingHq: false
  }});
}}

function spawnEnemyWave() {{
  spawnEnemyMiner();

  const available = DIFF.max_enemies - enemies.length;
  if (available <= 0) return;

  const span = DIFF.batch_max - DIFF.batch_min + 1;
  const desiredBatch = DIFF.batch_min + Math.floor(Math.random() * span);
  const batchSize = Math.min(available, desiredBatch);

  for (let i = 0; i < batchSize; i++) {{
    const roll = Math.random();
    if (roll < DIFF.heavy_chance) {{
      spawnEnemy(Math.random() < 0.55 ? "Xe_Tang" : "MLRS");
    }} else if (roll < DIFF.heavy_chance + 0.30) {{
      spawnEnemy("RPG");
    }} else {{
      spawnEnemy("Bo_Binh");
    }}
  }}
}}

function updateEnemyHqDefense() {{
  const threatNearRedHQ = units.some(u => Math.hypot(u.x - redHQ.x, u.y - redHQ.y) <= 320);
  if (!threatNearRedHQ) {{
    enemies.forEach(en => en.guardingHq = false);
    return;
  }}

  enemies.forEach((en, idx) => {{
    if (idx % 2 === 0 || Math.hypot(en.x - redHQ.x, en.y - redHQ.y) <= 260) {{
      en.guardingHq = true;
    }}
  }});
}}

function endGame(playerWon) {{
  if (gameOver) return;
  gameOver = true;
  const overlay = document.getElementById("endOverlay");
  const title = document.getElementById("endTitle");
  const sub = document.getElementById("endSubtitle");

  overlay.style.display = "flex";
  if (playerWon) {{
    title.textContent = "🏆 CHIẾN THẮNG!";
    title.style.color = "#38BDF8";
    sub.textContent = `Nhà Chính Phe Đỏ đã bị phá hủy! Tổng địch tiêu diệt: ${{kills}}.`;
  }} else {{
    title.textContent = "💥 THẤT BẠI!";
    title.style.color = "#F87171";
    sub.textContent = `Nhà Chính Phe Xanh đã bị phá hủy! Tổng địch tiêu diệt: ${{kills}}.`;
  }}
}}

function resetGame() {{
  money = 200;
  enemyGold = 200;
  kills = 0;
  prepTimer = PREP_DURATION;
  centerIncomeTimer = 0;
  enemyTimer = 0;
  gameOver = false;
  units = [];
  enemies = [];
  enemyMiners = [];
  towers = [];
  bullets = [];
  explosions = [];
  dragBox = null;
  hoveredUnit = null;
  document.getElementById("endOverlay").style.display = "none";
  UNIT_DEFS.forEach(d => cooldowns[d.id] = 0);
  initMapFeatures();

  const minerDef = UNIT_DEFS.find(u => u.id === "Tho_Mo");
  const infDef = UNIT_DEFS.find(u => u.id === "Bo_Binh");
  units.push(makeFriendlyUnit(minerDef, 132, canvas.height / 2));
  units.push(makeFriendlyUnit(infDef, 232, canvas.height / 2 - 42));
  units.push(makeFriendlyUnit(infDef, 232, canvas.height / 2 + 42));

  ensureEnemyMiners();
  syncStanceButtons();
}}

window.addEventListener("keydown", e => {{
  const def = UNIT_DEFS.find(u => u.key === e.key);
  if (def) {{
    buyUnit(def.id);
    return;
  }}
  const k = e.key.toLowerCase();
  if (k === "a") setStanceForSelected("attack");
  if (k === "d") setStanceForSelected("defend");
  if (k === "h") orderSelectedToDefendHQ();
}});

canvas.addEventListener("contextmenu", e => e.preventDefault());

canvas.addEventListener("mousedown", e => {{
  if (gameOver) return;
  const rect = canvas.getBoundingClientRect();
  const scaleX = canvas.width / rect.width;
  const scaleY = canvas.height / rect.height;
  const mx = (e.clientX - rect.left) * scaleX;
  const my = (e.clientY - rect.top) * scaleY;

  if (e.button === 2) {{
    if (units.some(u => u.selected)) {{
      issueMove(mx, my);
      syncStanceButtons();
    }}
    return;
  }}

  if (e.button === 0) {{
    dragBox = {{ startX: mx, startY: my, curX: mx, curY: my }};
  }}
}});

canvas.addEventListener("mousemove", e => {{
  const rect = canvas.getBoundingClientRect();
  const scaleX = canvas.width / rect.width;
  const scaleY = canvas.height / rect.height;
  mousePos.x = (e.clientX - rect.left) * scaleX;
  mousePos.y = (e.clientY - rect.top) * scaleY;

  if (dragBox) {{
    dragBox.curX = mousePos.x;
    dragBox.curY = mousePos.y;
  }}
}});

canvas.addEventListener("mouseleave", () => {{
  mousePos.x = -999;
  mousePos.y = -999;
  hoveredUnit = null;
}});

canvas.addEventListener("mouseup", e => {{
  if (!dragBox || e.button !== 0 || gameOver) return;
  const x1 = Math.min(dragBox.startX, dragBox.curX), y1 = Math.min(dragBox.startY, dragBox.curY);
  const x2 = Math.max(dragBox.startX, dragBox.curX), y2 = Math.max(dragBox.startY, dragBox.curY);

  if (Math.hypot(x2 - x1, y2 - y1) > 8) {{
    if (!e.shiftKey) units.forEach(u => u.selected = false);
    units.forEach(u => {{
      if (u.x >= x1 && u.x <= x2 && u.y >= y1 && u.y <= y2) u.selected = true;
    }});
  }} else {{
    const clicked = [...units].reverse().find(u => Math.hypot(u.x - x1, u.y - y1) <= u.r + 6);
    if (clicked) {{
      if (!e.shiftKey) units.forEach(u => u.selected = false);
      clicked.selected = true;
    }} else if (units.some(u => u.selected)) {{
      units.forEach(u => u.selected = false);
    }}
  }}
  dragBox = null;
  syncStanceButtons();
}});

function issueMove(tx, ty) {{
  const sel = units.filter(u => u.selected);
  sel.forEach((u, i) => {{
    const ang = i * 1.1, rad = Math.min(28, sel.length * 4);
    u.targetX = tx + Math.cos(ang) * rad;
    u.targetY = ty + Math.sin(ang) * rad;
    if (u.id === "Tho_Mo") {{
      const nearMine = goldMines.find(m => m.goldLeft > 0 && Math.hypot(m.x - tx, m.y - ty) <= m.r + 45);
      u.assignedMineId = nearMine ? nearMine.id : null;
    }}
  }});
}}

function dist(a, b) {{ return Math.hypot(a.x - b.x, a.y - b.y); }}

function isInsideHideSpot(x, y) {{
  return hideSpots.some(h => Math.hypot(x - h.x, y - h.y) <= h.r);
}}

function isRevealedToPlayer(x, y) {{
  if (Math.hypot(x - blueHQ.x, y - blueHQ.y) <= blueHQ.vision) return true;
  for (const t of towers) {{
    if (!t.isEnemy && Math.hypot(x - t.x, y - t.y) <= t.rng + 35) return true;
  }}
  for (const cp of strongholds) {{
    if (cp.owner === "player" && Math.hypot(x - cp.x, y - cp.y) <= cp.r + 105) return true;
  }}
  for (const u of units) {{
    if (Math.hypot(x - u.x, y - u.y) <= u.vision) return true;
  }}
  return false;
}}

function isUnitVisibleToEnemy(u) {{
  if (!u.hidden) return true;
  const allRed = [...enemies, ...enemyMiners, ...towers.filter(t => t.isEnemy)];
  return allRed.some(en => dist(en, u) <= 55);
}}

function isEnemyVisibleToPlayer(en) {{
  if (!isRevealedToPlayer(en.x, en.y)) return false;
  if (!en.hidden) return true;
  return units.some(u => dist(u, en) <= (u.id === "UAV" ? 140 : 65));
}}

function updateStealthStates() {{
  units.forEach(u => {{
    u.hidden = u.canHide && isInsideHideSpot(u.x, u.y);
  }});
  enemies.forEach(en => {{
    en.hidden = en.canHide && isInsideHideSpot(en.x, en.y);
  }});
  enemyMiners.forEach(m => {{
    m.hidden = m.canHide && isInsideHideSpot(m.x, m.y);
  }});
}}

function updateStrongholds(dt) {{
  strongholds.forEach(cp => {{
    const blueIn = units.filter(u => Math.hypot(u.x - cp.x, u.y - cp.y) <= cp.r);
    const redIn = enemies.filter(en => Math.hypot(en.x - cp.x, en.y - cp.y) <= cp.r);

    if (blueIn.length > 0 && redIn.length === 0) {{
      cp.progress = Math.min(100, cp.progress + dt * 22);
    }} else if (redIn.length > 0 && blueIn.length === 0) {{
      cp.progress = Math.max(-100, cp.progress - dt * 22);
    }}

    if (cp.progress >= 100) cp.owner = "player";
    else if (cp.progress <= -100) cp.owner = "enemy";
    else if (Math.abs(cp.progress) < 35) cp.owner = "neutral";

    if (cp.owner === "player") {{
      blueIn.forEach(u => {{
        if (u.hp < u.maxHp) u.hp = Math.min(u.maxHp, u.hp + dt * 4);
      }});
    }}
  }});

  const midCp = strongholds.find(cp => cp.id === "CP_MID");
  const hasCenterBonus = midCp && midCp.owner === "player";
  document.getElementById("centerIncome").textContent = hasCenterBonus ? `+$${{CENTER_INCOME}}/s` : "+$0/s";

  if (hasCenterBonus) {{
    centerIncomeTimer += dt;
    if (centerIncomeTimer >= 1) {{
      centerIncomeTimer -= 1;
      money += CENTER_INCOME;
    }}
  }} else {{
    centerIncomeTimer = 0;
  }}
}}

function updateMinerUnit(u, dt) {{
  if (u.targetX !== null && u.targetY !== null) {{
    const dx = u.targetX - u.x, dy = u.targetY - u.y, d = Math.hypot(dx, dy);
    if (d > 4) {{
      u.angle = Math.atan2(dy, dx);
      u.x += Math.cos(u.angle) * u.spd;
      u.y += Math.sin(u.angle) * u.spd;
      return;
    }} else {{
      u.targetX = null;
      u.targetY = null;
    }}
  }}

  if (u.carryGold > 0) {{
    const dHq = Math.hypot(blueHQ.x - u.x, blueHQ.y - u.y);
    if (dHq > blueHQ.r + 10) {{
      u.angle = Math.atan2(blueHQ.y - u.y, blueHQ.x - u.x);
      u.x += Math.cos(u.angle) * u.spd;
      u.y += Math.sin(u.angle) * u.spd;
    }} else {{
      money += u.carryGold;
      u.carryGold = 0;
      u.mineTimer = 0;
    }}
    return;
  }}

  let mine = goldMines.find(m => m.id === u.assignedMineId && m.goldLeft > 0);
  if (!mine) {{
    const available = goldMines.filter(m => m.goldLeft > 0);
    if (available.length === 0) return;
    available.sort((a, b) => dist(u, a) - dist(u, b));
    mine = available[0];
    u.assignedMineId = mine.id;
  }}

  const dMine = Math.hypot(mine.x - u.x, mine.y - u.y);
  if (dMine > mine.r + 8) {{
    u.angle = Math.atan2(mine.y - u.y, mine.x - u.x);
    u.x += Math.cos(u.angle) * u.spd;
    u.y += Math.sin(u.angle) * u.spd;
  }} else {{
    u.mineTimer += dt;
    if (u.mineTimer >= 1.8) {{
      u.mineTimer = 0;
      const mined = Math.min(80, mine.goldLeft);
      mine.goldLeft -= mined;
      u.carryGold = mined;
    }}
  }}
}}

function updateEnemyMiner(m, dt) {{
  if (m.carryGold > 0) {{
    const dHq = Math.hypot(redHQ.x - m.x, redHQ.y - m.y);
    if (dHq > redHQ.r + 10) {{
      m.angle = Math.atan2(redHQ.y - m.y, redHQ.x - m.x);
      m.x += Math.cos(m.angle) * m.spd;
      m.y += Math.sin(m.angle) * m.spd;
    }} else {{
      enemyGold += m.carryGold;
      m.carryGold = 0;
      m.mineTimer = 0;
    }}
    return;
  }}

  let mine = goldMines.find(g => g.id === m.assignedMineId && g.goldLeft > 0);
  if (!mine) {{
    const rightMines = goldMines.filter(g => g.goldLeft > 0 && g.x >= canvas.width * 0.5);
    const pool = rightMines.length > 0 ? rightMines : goldMines.filter(g => g.goldLeft > 0);
    if (pool.length === 0) return;
    pool.sort((a, b) => dist(m, a) - dist(m, b));
    mine = pool[0];
    m.assignedMineId = mine.id;
  }}

  const dMine = Math.hypot(mine.x - m.x, mine.y - m.y);
  if (dMine > mine.r + 8) {{
    m.angle = Math.atan2(mine.y - m.y, mine.x - m.x);
    m.x += Math.cos(m.angle) * m.spd;
    m.y += Math.sin(m.angle) * m.spd;
  }} else {{
    m.mineTimer += dt;
    if (m.mineTimer >= 1.8) {{
      m.mineTimer = 0;
      const mined = Math.min(80, mine.goldLeft);
      mine.goldLeft -= mined;
      m.carryGold = mined;
    }}
  }}
}}

function updateTowers(dt) {{
  towers.forEach(t => {{
    if (t.fireCd > 0) t.fireCd -= dt;

    let target = null, bestD = Infinity;
    if (!t.isEnemy) {{
      const hostiles = [...enemies, ...enemyMiners];
      for (const en of hostiles) {{
        if (!isEnemyVisibleToPlayer(en)) continue;
        const d = dist(t, en);
        if (d <= t.rng + en.r && d < bestD) {{
          bestD = d;
          target = en;
        }}
      }}
    }} else {{
      for (const u of units) {{
        if (!isUnitVisibleToEnemy(u)) continue;
        const d = dist(t, u);
        if (d <= t.rng + u.r && d < bestD) {{
          bestD = d;
          target = u;
        }}
      }}
    }}

    if (target) {{
      t.angle = Math.atan2(target.y - t.y, target.x - t.x);
      if (t.fireCd <= 0) {{
        t.fireCd = t.rate;
        bullets.push({{
          team: t.isEnemy ? "enemy" : "player",
          ownerId: "Tower",
          x: t.x,
          y: t.y,
          angle: t.angle,
          dmg: t.dmg,
          speed: 11.5,
          splash: 0,
          targetX: null,
          targetY: null,
          life: 75
        }});
      }}
    }}
  }});
}}

function updateHoveredUnit() {{
  hoveredUnit = null;
  let bestDist = Infinity;

  const candidates = [blueHQ, ...goldMines, ...units, ...towers.filter(t => !t.isEnemy)];
  if (isRevealedToPlayer(redHQ.x, redHQ.y)) candidates.push(redHQ);
  towers.filter(t => t.isEnemy && isRevealedToPlayer(t.x, t.y)).forEach(t => candidates.push(t));
  enemies.forEach(en => {{
    if (isEnemyVisibleToPlayer(en)) candidates.push(en);
  }});
  enemyMiners.forEach(m => {{
    if (isEnemyVisibleToPlayer(m)) candidates.push(m);
  }});

  for (const obj of candidates) {{
    const d = Math.hypot(mousePos.x - obj.x, mousePos.y - obj.y);
    if (d <= obj.r + 8 && d < bestDist) {{
      bestDist = d;
      hoveredUnit = obj;
    }}
  }}
}}

function update(dt) {{
  if (gameOver) return;

  const phaseBadge = document.getElementById("phaseBadge");
  if (prepTimer > 0) {{
    prepTimer = Math.max(0, prepTimer - dt);
    phaseBadge.textContent = `CHUẨN BỊ: ${{prepTimer.toFixed(1)}}s`;
    phaseBadge.classList.remove("combat");

    if (prepTimer === 0) {{
      spawnEnemyWave();
      enemyTimer = 0;
    }}
  }} else {{
    phaseBadge.textContent = "GIAO TRANH";
    phaseBadge.classList.add("combat");

    enemyTimer += dt;
    if (enemyTimer >= DIFF.spawn_interval) {{
      enemyTimer = 0;
      spawnEnemyWave();
    }}
  }}

  updateStrongholds(dt);
  updateStealthStates();
  updateEnemyHqDefense();
  updateTowers(dt);

  for (const k in cooldowns) if (cooldowns[k] > 0) cooldowns[k] = Math.max(0, cooldowns[k] - dt);

  units.forEach(u => {{
    if (u.id === "Tho_Mo") {{
      updateMinerUnit(u, dt);
      return;
    }}

    if (u.fireCd > 0) u.fireCd -= dt;

    let nearestTarget = null, bestD = Infinity;
    const allHostiles = [...enemies, ...enemyMiners, ...towers.filter(t => t.isEnemy && isRevealedToPlayer(t.x, t.y))];
    for (const en of allHostiles) {{
      if (!en.isTower && !isEnemyVisibleToPlayer(en)) continue;
      const d = dist(u, en);
      if (d < bestD) {{ bestD = d; nearestTarget = en; }}
    }}

    const redHqVisible = isRevealedToPlayer(redHQ.x, redHQ.y);
    const distToRedHq = dist(u, redHQ);
    if (!nearestTarget && redHqVisible) {{
      nearestTarget = redHQ;
      bestD = distToRedHq;
    }}

    if (u.targetX !== null && u.targetY !== null) {{
      const dx = u.targetX - u.x, dy = u.targetY - u.y, d = Math.hypot(dx, dy);
      if (d > 4) {{
        u.angle = Math.atan2(dy, dx);
        u.x += Math.cos(u.angle) * u.spd;
        u.y += Math.sin(u.angle) * u.spd;
        u.idleTime = 0;
      }} else {{
        u.targetX = null;
        u.targetY = null;
      }}
    }} else if (u.stance === "attack") {{
      if (nearestTarget && bestD > Math.max(24, u.rng * 0.85)) {{
        u.angle = Math.atan2(nearestTarget.y - u.y, nearestTarget.x - u.x);
        u.x += Math.cos(u.angle) * u.spd;
        u.y += Math.sin(u.angle) * u.spd;
        u.idleTime = 0;
      }} else if (!nearestTarget && Math.hypot(redHQ.x - 45 - u.x, redHQ.y - u.y) > 30) {{
        const gx = redHQ.x - 45;
        const gy = redHQ.y;
        u.angle = Math.atan2(gy - u.y, gx - u.x);
        u.x += Math.cos(u.angle) * u.spd;
        u.y += Math.sin(u.angle) * u.spd;
        u.idleTime = 0;
      }} else {{
        u.idleTime += dt;
      }}
    }} else {{
      u.idleTime += dt;
    }}

    let shootTarget = null, shootDist = Infinity;
    for (const en of allHostiles) {{
      if (!en.isTower && !isEnemyVisibleToPlayer(en)) continue;
      const d = dist(u, en);
      if (d <= u.rng + (en.r || 0) * 0.5 && d < shootDist) {{ shootDist = d; shootTarget = en; }}
    }}
    if (!shootTarget && redHqVisible && distToRedHq <= u.rng + redHQ.r * 0.6) {{
      shootTarget = redHQ;
      shootDist = distToRedHq;
    }}

    if (u.rng > 0 && shootTarget && !(u.id === "MLRS" && shootDist < 110)) {{
      u.angle = Math.atan2(shootTarget.y - u.y, shootTarget.x - u.x);
      if (u.fireCd <= 0) {{
        u.fireCd = u.rate;
        u.idleTime = 0;
        if (u.id === "MLRS") {{
          for (let i = 0; i < 4; i++) {{
            const jx = shootTarget.x + (Math.random() - 0.5) * 55;
            const jy = shootTarget.y + (Math.random() - 0.5) * 55;
            bullets.push({{ team: "player", ownerId: u.id, x: u.x, y: u.y, angle: Math.atan2(jy - u.y, jx - u.x), dmg: u.dmg, speed: 6.5, splash: 42, targetX: jx, targetY: jy, life: 80 }});
          }}
        }} else if (u.id === "Phao_Binh") {{
          bullets.push({{ team: "player", ownerId: u.id, x: u.x, y: u.y, angle: u.angle, dmg: u.dmg, speed: 17.5, splash: 18, targetX: null, targetY: null, life: 70, fastTracer: true }});
        }} else {{
          bullets.push({{ team: "player", ownerId: u.id, x: u.x, y: u.y, angle: u.angle, dmg: u.dmg, speed: 9.5, splash: u.id === "RPG" ? 28 : 0, targetX: null, targetY: null, life: 80 }});
        }}
      }}
    }}
  }});

  enemyMiners.forEach(m => updateEnemyMiner(m, dt));

  enemies.forEach((en, idx) => {{
    if (en.fireCd > 0) en.fireCd -= dt;

    let nearest = null, bestD = Infinity;
    const friendlyTargets = [...units, ...towers.filter(t => !t.isEnemy)];
    for (const u of friendlyTargets) {{
      if (!u.isTower && !isUnitVisibleToEnemy(u)) continue;
      const d = dist(en, u);
      if (d < bestD) {{ bestD = d; nearest = u; }}
    }}

    const distToBlueHq = dist(en, blueHQ);
    if (!nearest || distToBlueHq < bestD) {{
      if (distToBlueHq <= en.rng + blueHQ.r * 0.6) {{
        nearest = blueHQ;
        bestD = distToBlueHq;
      }}
    }}

    if (nearest && bestD <= en.rng + (nearest.r || 0) * 0.55) {{
      en.angle = Math.atan2(nearest.y - en.y, nearest.x - en.x);
      if (en.fireCd <= 0) {{
        en.fireCd = en.rate;
        bullets.push({{ team: "enemy", ownerId: en.id, x: en.x, y: en.y, angle: en.angle, dmg: en.dmg, speed: 7.5, splash: en.id === "MLRS" ? 30 : 0, targetX: null, targetY: null, life: 80 }});
      }}
    }} else if (en.guardingHq) {{
      const ang = (idx / Math.max(1, enemies.length)) * Math.PI * 2;
      const gx = redHQ.x + Math.cos(ang) * 62;
      const gy = redHQ.y + Math.sin(ang) * 62;
      const dGuard = Math.hypot(gx - en.x, gy - en.y);
      if (dGuard > 5) {{
        en.angle = Math.atan2(gy - en.y, gx - en.x);
        en.x += Math.cos(en.angle) * en.spd;
        en.y += Math.sin(en.angle) * en.spd;
      }}
    }} else {{
      const gx = nearest ? nearest.x : blueHQ.x;
      const gy = nearest ? nearest.y : blueHQ.y;
      en.angle = Math.atan2(gy - en.y, gx - en.x);
      en.x += Math.cos(en.angle) * en.spd;
      en.y += Math.sin(en.angle) * en.spd;
    }}
  }});

  for (let i = bullets.length - 1; i >= 0; i--) {{
    const b = bullets[i];
    b.life--;
    b.x += Math.cos(b.angle) * b.speed;
    b.y += Math.sin(b.angle) * b.speed;

    let hit = (b.targetX !== null && Math.hypot(b.x - b.targetX, b.y - b.targetY) < 10);
    if (!hit) {{
      if (b.team === "player") {{
        hit = enemies.some(t => Math.hypot(b.x - t.x, b.y - t.y) <= t.r + 4) ||
              enemyMiners.some(t => Math.hypot(b.x - t.x, b.y - t.y) <= t.r + 4) ||
              towers.some(t => t.isEnemy && Math.hypot(b.x - t.x, b.y - t.y) <= t.r + 4) ||
              Math.hypot(b.x - redHQ.x, b.y - redHQ.y) <= redHQ.r;
      }} else {{
        hit = units.some(t => Math.hypot(b.x - t.x, b.y - t.y) <= t.r + 4) ||
              towers.some(t => !t.isEnemy && Math.hypot(b.x - t.x, b.y - t.y) <= t.r + 4) ||
              Math.hypot(b.x - blueHQ.x, b.y - blueHQ.y) <= blueHQ.r;
      }}
    }}

    if (hit) {{
      if (b.splash > 0) explosions.push({{ x: b.x, y: b.y, r: b.splash, alpha: 0.85 }});
      if (b.team === "player") {{
        enemies.forEach(en => {{
          if (Math.hypot(en.x - b.x, en.y - b.y) <= (b.splash || en.r + 8)) {{
            en.hp -= (b.ownerId === "RPG" && en.id === "Xe_Tang") ? b.dmg * 4 : b.dmg;
          }}
        }});
        enemyMiners.forEach(m => {{
          if (Math.hypot(m.x - b.x, m.y - b.y) <= (b.splash || m.r + 8)) {{
            m.hp -= b.dmg;
          }}
        }});
        towers.forEach(t => {{
          if (t.isEnemy && Math.hypot(t.x - b.x, t.y - b.y) <= (b.splash || t.r + 6)) {{
            const mult = (b.ownerId === "RPG" || b.ownerId === "Xe_Tang" || b.ownerId === "Phao_Binh" || b.ownerId === "MLRS") ? 1.5 : 1.0;
            t.hp = Math.max(0, t.hp - b.dmg * mult);
          }}
        }});
        if (Math.hypot(redHQ.x - b.x, redHQ.y - b.y) <= (b.splash || redHQ.r + 6)) {{
          redHQ.hp = Math.max(0, redHQ.hp - b.dmg);
        }}
      }} else {{
        units.forEach(u => {{
          if (Math.hypot(u.x - b.x, u.y - b.y) <= u.r + 8) {{
            u.hp -= (u.id === "Xe_Tang" && b.ownerId === "Bo_Binh") ? 1 : b.dmg;
          }}
        }});
        towers.forEach(t => {{
          if (!t.isEnemy && Math.hypot(t.x - b.x, t.y - b.y) <= (b.splash || t.r + 6)) {{
            const mult = (b.ownerId === "Xe_Tang" || b.ownerId === "RPG" || b.ownerId === "MLRS") ? 1.5 : 1.0;
            t.hp = Math.max(0, t.hp - b.dmg * mult);
          }}
        }});
        if (Math.hypot(blueHQ.x - b.x, blueHQ.y - b.y) <= (b.splash || blueHQ.r + 6)) {{
          blueHQ.hp = Math.max(0, blueHQ.hp - b.dmg);
        }}
      }}
      bullets.splice(i, 1);
      continue;
    }}
    if (b.life <= 0 || b.x < 0 || b.x > canvas.width || b.y < 0 || b.y > canvas.height) bullets.splice(i, 1);
  }}

  units = units.filter(u => u.hp > 0);
  towers = towers.filter(t => {{
    if (t.hp <= 0) {{
      explosions.push({{ x: t.x, y: t.y, r: 44, alpha: 0.95 }});
      if (t.isEnemy) {{
        money += 60;
      }}
      return false;
    }}
    return true;
  }});
  enemies = enemies.filter(en => {{
    if (en.hp <= 0) {{ kills++; money += en.id === "Xe_Tang" ? 40 : 15; return false; }}
    return true;
  }});
  enemyMiners = enemyMiners.filter(m => {{
    if (m.hp <= 0) {{ kills++; money += 15; return false; }}
    return true;
  }});
  explosions = explosions.filter(ex => {{ ex.alpha -= dt * 2.5; return ex.alpha > 0; }});

  updateHoveredUnit();

  const usedPop = getUsedPop();
  document.getElementById("money").textContent = money;
  document.getElementById("pop").textContent = usedPop;
  document.getElementById("blueHqHp").textContent = Math.ceil(blueHQ.hp);
  document.getElementById("redHqHp").textContent = Math.ceil(redHQ.hp);
  document.getElementById("kills").textContent = kills;

  UNIT_DEFS.forEach(def => {{
    const btn = document.getElementById("btn_" + def.id);
    const cdEl = document.getElementById("cd_" + def.id);
    const cd = cooldowns[def.id];
    cdEl.style.display = cd > 0 ? "flex" : "none";
    if (cd > 0) cdEl.textContent = cd.toFixed(1) + "s";
    btn.classList.toggle("disabled", money < def.cost || usedPop + def.pop > MAX_POP || cd > 0);
  }});

  if (redHQ.hp <= 0) endGame(true);
  else if (blueHQ.hp <= 0) endGame(false);
}}

function drawSymmetryAxis() {{
  ctx.save();
  ctx.beginPath();
  ctx.moveTo(canvas.width / 2, 0);
  ctx.lineTo(canvas.width / 2, canvas.height);
  ctx.strokeStyle = "rgba(148, 163, 184, 0.14)";
  ctx.lineWidth = 1.5;
  ctx.setLineDash([8, 8]);
  ctx.stroke();
  ctx.restore();
}}

function drawGoldMines() {{
  goldMines.forEach(m => {{
    if (m.goldLeft <= 0) return;
    ctx.save();
    ctx.beginPath();
    ctx.arc(m.x, m.y, m.r, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(250, 204, 21, 0.18)";
    ctx.fill();
    ctx.strokeStyle = "#FACC15";
    ctx.lineWidth = 2;
    ctx.stroke();

    const pts = [[-6, -4], [5, -5], [0, 5], [-7, 4], [6, 4]];
    pts.forEach(([ox, oy]) => {{
      ctx.beginPath();
      ctx.arc(m.x + ox, m.y + oy, 5, 0, Math.PI * 2);
      ctx.fillStyle = "#EAB308";
      ctx.fill();
      ctx.strokeStyle = "#FEF08A";
      ctx.lineWidth = 1;
      ctx.stroke();
    }});

    ctx.font = "bold 10px system-ui, sans-serif";
    ctx.textAlign = "center";
    ctx.fillStyle = "#FDE047";
    ctx.fillText(`$${{m.goldLeft}}`, m.x, m.y - m.r - 5);
    ctx.restore();
  }});
}}

function drawHideSpots() {{
  hideSpots.forEach(h => {{
    ctx.save();
    ctx.beginPath();
    ctx.arc(h.x, h.y, h.r, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(22, 101, 52, 0.34)";
    ctx.fill();
    ctx.strokeStyle = "rgba(74, 222, 128, 0.45)";
    ctx.lineWidth = 1.5;
    ctx.setLineDash([4, 4]);
    ctx.stroke();
    ctx.setLineDash([]);

    const offsets = [[-13, -9], [15, -7], [0, 13], [-9, 7], [11, 11]];
    offsets.forEach(([ox, oy]) => {{
      ctx.beginPath();
      ctx.arc(h.x + ox, h.y + oy, 8, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(21, 128, 61, 0.55)";
      ctx.fill();
    }});

    ctx.font = "10px system-ui, sans-serif";
    ctx.textAlign = "center";
    ctx.fillStyle = "rgba(187, 247, 208, 0.8)";
    ctx.fillText("Ẩn nấp", h.x, h.y + 3);
    ctx.restore();
  }});
}}

function drawTowers() {{
  towers.forEach(t => {{
    if (t.isEnemy && !isRevealedToPlayer(t.x, t.y)) return;
    ctx.save();

    const isBlue = !t.isEnemy;
    const baseFill = isBlue ? "#1E3A8A" : "#7F1D1D";
    const strokeCol = isBlue ? "#60A5FA" : "#F87171";

    if (hoveredUnit === t) {{
      ctx.beginPath();
      ctx.arc(t.x, t.y, t.r + 8, 0, Math.PI * 2);
      ctx.strokeStyle = "#FDE047";
      ctx.lineWidth = 2;
      ctx.stroke();
    }}

    ctx.beginPath();
    ctx.arc(t.x, t.y, t.rng, 0, Math.PI * 2);
    ctx.strokeStyle = isBlue ? "rgba(56, 189, 248, 0.12)" : "rgba(239, 68, 68, 0.12)";
    ctx.lineWidth = 1;
    ctx.setLineDash([5, 5]);
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.beginPath();
    ctx.arc(t.x, t.y, t.r, 0, Math.PI * 2);
    ctx.fillStyle = baseFill;
    ctx.fill();
    ctx.strokeStyle = strokeCol;
    ctx.lineWidth = 2.5;
    ctx.stroke();

    ctx.save();
    ctx.translate(t.x, t.y);
    ctx.rotate(t.angle);
    ctx.fillStyle = "#0F172A";
    ctx.fillRect(0, -3.5, t.r + 8, 7);
    ctx.strokeStyle = strokeCol;
    ctx.lineWidth = 1.5;
    ctx.strokeRect(0, -3.5, t.r + 8, 7);
    ctx.beginPath();
    ctx.arc(0, 0, 8, 0, Math.PI * 2);
    ctx.fillStyle = isBlue ? "#2563EB" : "#DC2626";
    ctx.fill();
    ctx.stroke();
    ctx.restore();

    const w = 44, pct = Math.max(0, t.hp / t.maxHp);
    ctx.fillStyle = "rgba(0,0,0,0.75)";
    ctx.fillRect(t.x - w / 2, t.y - t.r - 11, w, 5);
    ctx.fillStyle = isBlue ? "#38BDF8" : "#EF4444";
    ctx.fillRect(t.x - w / 2, t.y - t.r - 11, w * pct, 5);

    ctx.restore();
  }});
}}

function drawHQ(hq) {{
  ctx.save();
  const isBlue = !hq.isEnemy;
  const mainColor = isBlue ? "#1D4ED8" : "#B91C1C";
  const borderColor = isBlue ? "#60A5FA" : "#F87171";

  if (hoveredUnit === hq) {{
    ctx.beginPath();
    ctx.arc(hq.x, hq.y, hq.r + 8, 0, Math.PI * 2);
    ctx.strokeStyle = "#FDE047";
    ctx.lineWidth = 2;
    ctx.stroke();
  }}

  ctx.beginPath();
  ctx.arc(hq.x, hq.y, hq.r + 4, 0, Math.PI * 2);
  ctx.fillStyle = isBlue ? "rgba(37, 99, 235, 0.2)" : "rgba(220, 38, 38, 0.2)";
  ctx.fill();

  ctx.fillStyle = mainColor;
  ctx.strokeStyle = borderColor;
  ctx.lineWidth = 3;
  ctx.fillRect(hq.x - hq.r * 0.78, hq.y - hq.r * 0.78, hq.r * 1.56, hq.r * 1.56);
  ctx.strokeRect(hq.x - hq.r * 0.78, hq.y - hq.r * 0.78, hq.r * 1.56, hq.r * 1.56);

  ctx.beginPath();
  ctx.arc(hq.x, hq.y, 13, 0, Math.PI * 2);
  ctx.fillStyle = "#0F172A";
  ctx.fill();
  ctx.stroke();

  ctx.font = "bold 11px system-ui, sans-serif";
  ctx.textAlign = "center";
  ctx.fillStyle = "#F8FAFC";
  ctx.fillText(isBlue ? "NHÀ CHÍNH TA" : "NHÀ CHÍNH ĐỊCH", hq.x, hq.y - hq.r - 14);

  const w = 68, pct = Math.max(0, hq.hp / hq.maxHp);
  ctx.fillStyle = "rgba(0,0,0,0.75)";
  ctx.fillRect(hq.x - w / 2, hq.y - hq.r - 10, w, 6);
  ctx.fillStyle = isBlue ? "#38BDF8" : "#EF4444";
  ctx.fillRect(hq.x - w / 2, hq.y - hq.r - 10, w * pct, 6);
  ctx.restore();
}}

function drawStrongholds() {{
  strongholds.forEach(cp => {{
    ctx.save();
    let ringColor = "rgba(148, 163, 184, 0.45)";
    let fillColor = "rgba(148, 163, 184, 0.08)";
    if (cp.owner === "player") {{
      ringColor = "#38BDF8";
      fillColor = "rgba(56, 189, 248, 0.14)";
    }} else if (cp.owner === "enemy") {{
      ringColor = "#EF4444";
      fillColor = "rgba(239, 68, 68, 0.14)";
    }}

    ctx.beginPath();
    ctx.arc(cp.x, cp.y, cp.r, 0, Math.PI * 2);
    ctx.fillStyle = fillColor;
    ctx.fill();
    ctx.strokeStyle = ringColor;
    ctx.lineWidth = cp.id === "CP_MID" ? 2.5 : 2;
    ctx.setLineDash([6, 4]);
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.fillStyle = "#1E293B";
    ctx.strokeStyle = ringColor;
    ctx.lineWidth = 2;
    ctx.fillRect(cp.x - 13, cp.y - 13, 26, 26);
    ctx.strokeRect(cp.x - 13, cp.y - 13, 26, 26);

    ctx.beginPath();
    ctx.arc(cp.x, cp.y, 5, 0, Math.PI * 2);
    ctx.fillStyle = cp.id === "CP_MID" ? "#FACC15" : ringColor;
    ctx.fill();

    ctx.font = "bold 11px system-ui, sans-serif";
    ctx.textAlign = "center";
    ctx.fillStyle = cp.id === "CP_MID" ? "#FEF08A" : "#E2E8F0";
    ctx.fillText(cp.name, cp.x, cp.y - cp.r - 8);

    const barW = 46, barH = 4;
    ctx.fillStyle = "rgba(15, 23, 42, 0.85)";
    ctx.fillRect(cp.x - barW / 2, cp.y + 18, barW, barH);
    if (cp.progress > 0) {{
      ctx.fillStyle = "#38BDF8";
      ctx.fillRect(cp.x - barW / 2, cp.y + 18, barW * (cp.progress / 100), barH);
    }} else if (cp.progress < 0) {{
      ctx.fillStyle = "#EF4444";
      ctx.fillRect(cp.x - barW / 2, cp.y + 18, barW * (Math.abs(cp.progress) / 100), barH);
    }}
    ctx.restore();
  }});
}}

function drawUnit(u, isEnemy) {{
  ctx.save();
  ctx.translate(u.x, u.y);

  if (u.hidden) ctx.globalAlpha = 0.42;

  if (hoveredUnit === u) {{
    ctx.beginPath();
    ctx.arc(0, 0, u.r + 8, 0, Math.PI * 2);
    ctx.strokeStyle = isEnemy ? "#FCA5A5" : "#BAE6FD";
    ctx.lineWidth = 2;
    ctx.stroke();
  }}

  if (!isEnemy && u.selected) {{
    ctx.beginPath(); ctx.arc(0, 0, u.r + 6, 0, Math.PI * 2);
    ctx.strokeStyle = u.stance === "defend" ? "#38BDF8" : "#60A5FA";
    ctx.lineWidth = 2;
    ctx.stroke();
  }}

  ctx.rotate(u.angle);

  if (isEnemy) {{
    ctx.fillStyle = u.isMiner ? "#B91C1C" : (u.id === "Xe_Tang" ? "#991B1B" : "#DC2626");
    ctx.strokeStyle = "#450A0A"; ctx.lineWidth = 2;
    if (u.isMiner) {{
      ctx.beginPath(); ctx.arc(0, 0, u.r - 1, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#FACC15";
      ctx.beginPath(); ctx.arc(0, 0, 5, 0, Math.PI*2); ctx.fill();
      ctx.strokeStyle = "#FDE047"; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(4, -7); ctx.lineTo(11, 0); ctx.lineTo(4, 7); ctx.stroke();
    }} else if (u.id === "Xe_Tang") {{
      ctx.fillRect(-u.r, -u.r*0.85, u.r*2, u.r*1.7); ctx.strokeRect(-u.r, -u.r*0.85, u.r*2, u.r*1.7);
      ctx.fillRect(0, -3, u.r+9, 6);
      ctx.beginPath(); ctx.arc(0, 0, u.r*0.55, 0, Math.PI*2); ctx.fill(); ctx.stroke();
    }} else if (u.id === "MLRS") {{
      ctx.fillRect(-u.r, -u.r*0.75, u.r*2, u.r*1.5); ctx.strokeRect(-u.r, -u.r*0.75, u.r*2, u.r*1.5);
      ctx.fillStyle = "#7F1D1D"; ctx.fillRect(-u.r+3, -u.r*0.55, u.r*1.1, u.r*1.1);
    }} else {{
      ctx.beginPath(); ctx.arc(0, 0, u.r, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#22272c"; ctx.fillRect(0, -2, u.id === "RPG" ? u.r+10 : u.r+6, 4);
    }}
  }} else {{
    ctx.fillStyle = u.color;
    ctx.strokeStyle = "#0F172A";
    ctx.lineWidth = 2;

    if (u.id === "Tho_Mo") {{
      ctx.beginPath(); ctx.arc(0, 0, u.r - 1, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = u.accent;
      ctx.beginPath(); ctx.arc(0, 0, 5, 0, Math.PI*2); ctx.fill();
      ctx.strokeStyle = "#FACC15"; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(4, -7); ctx.lineTo(11, 0); ctx.lineTo(4, 7); ctx.stroke();
    }}
    else if (u.id === "Phao_Binh") {{
      ctx.fillStyle = "#0F172A";
      ctx.fillRect(-u.r + 1, -u.r * 0.72, u.r * 1.8, 3.5);
      ctx.fillRect(-u.r + 1, u.r * 0.72 - 3.5, u.r * 1.8, 3.5);
      ctx.fillStyle = u.color;
      ctx.fillRect(-u.r + 2, -u.r * 0.55, u.r * 1.4, u.r * 1.1);
      ctx.strokeRect(-u.r + 2, -u.r * 0.55, u.r * 1.4, u.r * 1.1);
      ctx.fillStyle = u.accent;
      ctx.fillRect(0, -2.5, u.r + 13, 5);
      ctx.strokeRect(0, -2.5, u.r + 13, 5);
    }}
    else if (u.id === "Bo_Binh") {{
      ctx.beginPath(); ctx.arc(-3, 0, u.r - 2, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = u.accent;
      ctx.beginPath(); ctx.arc(1, 0, u.r - 2, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#1E293B"; ctx.fillRect(4, -1.5, u.r + 5, 3);
    }}
    else if (u.id === "UAV") {{
      ctx.lineWidth = 2.5;
      ctx.strokeStyle = u.accent;
      ctx.beginPath();
      ctx.moveTo(-u.r, -u.r); ctx.lineTo(u.r, u.r);
      ctx.moveTo(u.r, -u.r); ctx.lineTo(-u.r, u.r);
      ctx.stroke();
      ctx.strokeStyle = "rgba(147, 197, 253, 0.4)";
      [-u.r, u.r].forEach(cx => {{
        [-u.r, u.r].forEach(cy => {{
          ctx.beginPath(); ctx.arc(cx, cy, 5, 0, Math.PI * 2); ctx.stroke();
        }});
      }});
      ctx.fillStyle = u.color;
      ctx.beginPath(); ctx.arc(0, 0, 5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#00E5FF";
      ctx.beginPath(); ctx.arc(3, 0, 2, 0, Math.PI * 2); ctx.fill();
    }}
    else if (u.id === "RPG") {{
      ctx.beginPath(); ctx.arc(-2, 0, u.r - 1, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#1E3A8A";
      ctx.fillRect(-2, 2.5, u.r + 4, 4);
      ctx.strokeRect(-2, 2.5, u.r + 4, 4);
      ctx.fillStyle = u.accent;
      ctx.beginPath();
      ctx.moveTo(u.r + 2, 1); ctx.lineTo(u.r + 8, 4.5); ctx.lineTo(u.r + 2, 8); ctx.closePath();
      ctx.fill(); ctx.stroke();
    }}
    else if (u.id === "Ban_Tia") {{
      ctx.strokeStyle = "#1E293B";
      ctx.fillStyle = "#1D4ED8";
      ctx.beginPath(); ctx.arc(-2, 0, u.r - 1, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#0F172A";
      ctx.fillRect(0, -1.5, u.r + 14, 3);
      ctx.fillStyle = u.accent;
      ctx.fillRect(4, -3.5, 6, 2.5);
    }}
    else if (u.id === "Xe_Tang") {{
      ctx.fillStyle = "#0F172A";
      ctx.fillRect(-u.r, -u.r*0.85, u.r*2, 4);
      ctx.fillRect(-u.r, u.r*0.85 - 4, u.r*2, 4);
      ctx.fillStyle = u.color;
      ctx.fillRect(-u.r + 2, -u.r*0.7, u.r*2 - 4, u.r*1.4);
      ctx.strokeRect(-u.r + 2, -u.r*0.7, u.r*2 - 4, u.r*1.4);
      ctx.fillStyle = u.accent;
      ctx.beginPath(); ctx.arc(0, 0, u.r*0.55, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#1E3A8A";
      ctx.fillRect(0, -3.5, u.r + 11, 7);
      ctx.strokeRect(0, -3.5, u.r + 11, 7);
    }}
    else if (u.id === "MLRS") {{
      ctx.fillStyle = "#0F172A";
      ctx.fillRect(-u.r, -u.r*0.75, u.r*2, u.r*1.5);
      ctx.strokeRect(-u.r, -u.r*0.75, u.r*2, u.r*1.5);
      ctx.fillStyle = u.accent;
      ctx.fillRect(u.r - 8, -u.r*0.6, 7, u.r*1.2);
      ctx.strokeRect(u.r - 8, -u.r*0.6, 7, u.r*1.2);
      ctx.fillStyle = u.color;
      ctx.fillRect(-u.r + 3, -u.r*0.55, u.r*1.2, u.r*1.1);
      ctx.strokeRect(-u.r + 3, -u.r*0.55, u.r*1.2, u.r*1.1);
      ctx.fillStyle = "#0F172A";
      for (let ox = -u.r + 5; ox <= -u.r + 14; ox += 4) {{
        for (let oy = -u.r * 0.35; oy <= u.r * 0.35; oy += 5) {{
          ctx.beginPath(); ctx.arc(ox, oy, 1.2, 0, Math.PI*2); ctx.fill();
        }}
      }}
    }}
  }}

  ctx.restore();

  if (u.carryGold > 0) {{
    ctx.beginPath();
    ctx.arc(u.x, u.y - u.r - 15, 3.5, 0, Math.PI * 2);
    ctx.fillStyle = "#FACC15";
    ctx.fill();
  }} else if (!isEnemy && u.stance === "defend") {{
    ctx.beginPath();
    ctx.arc(u.x, u.y - u.r - 15, 2.5, 0, Math.PI * 2);
    ctx.fillStyle = "#38BDF8";
    ctx.fill();
  }}

  const w = u.r * 2.2, pct = Math.max(0, u.hp / u.maxHp);
  ctx.fillStyle = "rgba(0,0,0,0.6)"; ctx.fillRect(u.x - w/2, u.y - u.r - 10, w, 4);
  ctx.fillStyle = isEnemy ? "#EF4444" : "#38BDF8"; ctx.fillRect(u.x - w/2, u.y - u.r - 10, w * pct, 4);
}}

function drawFogOfWar() {{
  fogCtx.clearRect(0, 0, fogCanvas.width, fogCanvas.height);
  fogCtx.fillStyle = "rgba(9, 14, 22, 0.72)";
  fogCtx.fillRect(0, 0, fogCanvas.width, fogCanvas.height);

  fogCtx.globalCompositeOperation = "destination-out";

  function punchHole(x, y, r) {{
    const grad = fogCtx.createRadialGradient(x, y, r * 0.65, x, y, r);
    grad.addColorStop(0, "rgba(0,0,0,1)");
    grad.addColorStop(1, "rgba(0,0,0,0)");
    fogCtx.fillStyle = grad;
    fogCtx.beginPath();
    fogCtx.arc(x, y, r, 0, Math.PI * 2);
    fogCtx.fill();
  }}

  punchHole(blueHQ.x, blueHQ.y, blueHQ.vision);
  towers.forEach(t => {{
    if (!t.isEnemy) punchHole(t.x, t.y, t.rng + 35);
  }});
  strongholds.forEach(cp => {{
    if (cp.owner === "player") punchHole(cp.x, cp.y, cp.r + 105);
  }});
  units.forEach(u => punchHole(u.x, u.y, u.vision));

  fogCtx.globalCompositeOperation = "source-over";
  ctx.drawImage(fogCanvas, 0, 0);
}}

function drawHoverTooltip() {{
  if (!hoveredUnit) return;
  const u = hoveredUnit;

  let titleText = u.name;
  let hpText = "";
  let extraText = "";

  if (u.goldLeft !== undefined) {{
    hpText = `Trữ lượng: $${{u.goldLeft}} / $${{u.maxGold}}`;
    extraText = "Bấm chuột phải Thợ Mỏ vào đây để chỉ định đào";
  }} else {{
    hpText = `Máu: ${{Math.ceil(u.hp)}} / ${{u.maxHp}}`;
    if (u.isTower) {{
      extraText = u.isEnemy ? "Trụ Thủ Địch • Có thể phá hủy (+$60)" : "Trụ Thủ Phe Xanh • Tự động khai hỏa";
    }} else if (u.isMiner) {{
      extraText = u.carryGold > 0 ? `Thợ Mỏ Địch • Đang chở $${{u.carryGold}} vàng` : "Thợ Mỏ Địch • Khai thác vàng";
    }} else if (u.isEnemy) {{
      extraText = u.guardingHq ? "Phe Địch • Thủ Nhà Chính" : "Phe Địch";
    }} else {{
      extraText = u.id === "Tho_Mo" ? (u.carryGold > 0 ? `Đang chở $${{u.carryGold}} vàng` : "Khai thác vàng") : (u.stance === "defend" ? "Phòng Thủ" : "Tấn Công");
    }}
    if (u.hidden) extraText += " • Đang ẩn nấp";
    if (u.id === "HQ_BLUE" || u.id === "HQ_RED") extraText = "Công trình trọng yếu";
  }}

  ctx.save();
  ctx.font = "bold 12px system-ui, sans-serif";
  const w1 = ctx.measureText(titleText).width;
  ctx.font = "11px system-ui, sans-serif";
  const w2 = Math.max(ctx.measureText(hpText).width, ctx.measureText(extraText).width);
  const boxW = Math.max(w1, w2) + 20;
  const boxH = 56;

  let bx = u.x - boxW / 2;
  let by = u.y - u.r - boxH - 16;

  bx = Math.max(8, Math.min(canvas.width - boxW - 8, bx));
  if (by < 8) by = u.y + u.r + 14;

  ctx.fillStyle = "rgba(15, 23, 42, 0.94)";
  ctx.strokeStyle = u.goldLeft !== undefined ? "#FACC15" : (u.isEnemy ? "#EF4444" : "#38BDF8");
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.roundRect(bx, by, boxW, boxH, 6);
  ctx.fill();
  ctx.stroke();

  ctx.font = "bold 12px system-ui, sans-serif";
  ctx.textAlign = "left";
  ctx.fillStyle = u.goldLeft !== undefined ? "#FDE047" : (u.isEnemy ? "#FCA5A5" : "#93C5FD");
  ctx.fillText(titleText, bx + 10, by + 16);

  ctx.font = "11px system-ui, sans-serif";
  ctx.fillStyle = "#F8FAFC";
  ctx.fillText(hpText, bx + 10, by + 31);

  ctx.fillStyle = u.goldLeft !== undefined ? "#FACC15" : (u.hidden ? "#4ADE80" : (u.isEnemy ? "#FCA5A5" : "#38BDF8"));
  ctx.fillText(extraText, bx + 10, by + 46);
  ctx.restore();
}}

function render() {{
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  drawSymmetryAxis();
  drawHideSpots();
  drawGoldMines();
  drawStrongholds();
  drawTowers();
  drawHQ(blueHQ);
  drawHQ(redHQ);

  units.forEach(u => {{
    if (u.selected && u.targetX !== null) {{
      ctx.beginPath(); ctx.arc(u.targetX, u.targetY, 4, 0, Math.PI*2);
      ctx.fillStyle = "#60A5FA"; ctx.fill();
    }}
  }});

  units.forEach(u => drawUnit(u, false));

  enemies.forEach(en => {{
    if (isEnemyVisibleToPlayer(en)) drawUnit(en, true);
  }});

  enemyMiners.forEach(m => {{
    if (isEnemyVisibleToPlayer(m)) drawUnit(m, true);
  }});

  bullets.forEach(b => {{
    if (b.team === "enemy" && !isRevealedToPlayer(b.x, b.y)) return;
    if (b.fastTracer) {{
      ctx.save();
      ctx.strokeStyle = "#7DD3FC";
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(b.x, b.y);
      ctx.lineTo(b.x - Math.cos(b.angle) * 20, b.y - Math.sin(b.angle) * 20);
      ctx.stroke();
      ctx.restore();
    }} else {{
      ctx.beginPath(); ctx.arc(b.x, b.y, b.splash > 0 ? 4.5 : 3, 0, Math.PI*2);
      ctx.fillStyle = b.team === "player" ? "#60A5FA" : "#F87171"; ctx.fill();
    }}
  }});

  explosions.forEach(ex => {{
    ctx.beginPath(); ctx.arc(ex.x, ex.y, ex.r, 0, Math.PI*2);
    ctx.fillStyle = `rgba(56, 189, 248, ${{ex.alpha * 0.4}})`; ctx.fill();
    ctx.strokeStyle = `rgba(147, 197, 253, ${{ex.alpha}})`; ctx.lineWidth = 2; ctx.stroke();
  }});

  drawFogOfWar();

  if (dragBox) {{
    const x = Math.min(dragBox.startX, dragBox.curX), y = Math.min(dragBox.startY, dragBox.curY);
    const w = Math.abs(dragBox.curX - dragBox.startX), h = Math.abs(dragBox.curY - dragBox.startY);
    ctx.fillStyle = "rgba(56, 189, 248, 0.15)"; ctx.strokeStyle = "#38BDF8"; ctx.lineWidth = 1.5;
    ctx.fillRect(x, y, w, h); ctx.strokeRect(x, y, w, h);
  }}

  drawHoverTooltip();
}}

let last = performance.now();
function loop(now) {{
  const dt = Math.min(0.05, (now - last) / 1000);
  last = now;
  update(dt); render();
  requestAnimationFrame(loop);
}}
resetGame();
requestAnimationFrame(loop);
</script>
</body>
</html>
"""

components.html(html_game, height=805, scrolling=False)
