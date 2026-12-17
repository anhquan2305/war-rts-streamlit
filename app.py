import json
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Chiến Tranh Hiện Đại RTS - Phe Xanh Dương",
    page_icon="⚔️",
    layout="wide",
)

MAX_POP = 50
MAX_ENEMY_POP = 50
MAX_UPGRADE_LV = 5
CENTER_CP_INCOME_PER_SEC = 12
PREP_DURATION = 20.0

DIFFICULTY_CONFIG = {
    "Dễ": {
        "spawn_interval": 5.0,
        "max_enemies": 18,
        "max_enemy_tanks": 2,
        "enemy_hp_mult": 0.85,
        "enemy_dmg_mult": 0.85,
        "enemy_heavy_dmg_mult": 0.85,
        "enemy_spd_mult": 1.45,
        "batch_min": 1,
        "batch_max": 2,
        "heavy_chance": 0.10,
        "desc": "Nhịp độ chậm, địch ít xe tăng — phù hợp làm quen chiến thuật."
    },
    "Thường": {
        "spawn_interval": 3.2,
        "max_enemies": 30,
        "max_enemy_tanks": 3,
        "enemy_hp_mult": 1.0,
        "enemy_dmg_mult": 1.0,
        "enemy_heavy_dmg_mult": 1.0,
        "enemy_spd_mult": 1.65,
        "batch_min": 2,
        "batch_max": 3,
        "heavy_chance": 0.18,
        "desc": "Cân bằng giữa phòng thủ cứ điểm và tổ chức phản công."
    },
    "Khó": {
        "spawn_interval": 2.2,
        "max_enemies": 44,
        "max_enemy_tanks": 4,
        "enemy_hp_mult": 1.2,
        "enemy_dmg_mult": 0.72,
        "enemy_heavy_dmg_mult": 0.55,
        "enemy_spd_mult": 1.75,
        "batch_min": 2,
        "batch_max": 4,
        "heavy_chance": 0.24,
        "desc": "Địch đông nhưng sát thương lính thường, Xe Tăng và MLRS đã giảm để quân ta sống lâu hơn."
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
        f"**Điều khiển chuột & phím:**\n"
        "- **Kéo chuột trái:** Quét chọn quân\n"
        "- **Bấm chuột phải:** Chọn đích đến cho quân\n"
        "- **Bấm chuột trái (khi đang chọn quân):** Hủy chọn quân\n"
        "- **Bấm/kéo Minimap (góc phải dưới):** Ra lệnh di chuyển quân toàn bản đồ\n"
        "- **Phím `R`:** Xoay hướng **Hàng Rào** (Dọc ↔ Ngang)\n\n"
        f"**Kinh tế & Quân số (Tối đa {MAX_POP} mỗi bên):**\n"
        "- **Thợ Mỏ:** đào Mỏ Vàng hoặc dựng **Hàng Rào** (xoay Dọc/Ngang tùy ý)\n"
        "- **Nâng cấp chỉ số:** tối đa **Lv.{MAX_UPGRADE_LV}** mỗi loại\n"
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
  canvas.placing {{ cursor: cell; }}
  .unit-card {{
    display: none;
    justify-content: space-between;
    align-items: center;
    padding: 8px 12px;
    background: #101a29;
    border-top: 1px solid #254163;
    gap: 12px;
    flex-wrap: wrap;
  }}
  .unit-card.visible {{ display: flex; }}
  .unit-info {{ display: flex; flex-direction: column; gap: 4px; min-width: 220px; }}
  .unit-title-row {{ display: flex; align-items: center; gap: 8px; font-size: 13px; font-weight: 700; color: #93C5FD; }}
  .unit-stance-tag {{
    font-size: 11px;
    padding: 1px 7px;
    border-radius: 4px;
    background: #1e293b;
    color: #e2e8f0;
  }}
  .hp-wrap {{ display: flex; align-items: center; gap: 8px; font-size: 12px; font-weight: 700; color: #f8fafc; }}
  .hp-bar-bg {{
    width: 150px;
    height: 8px;
    background: #090d16;
    border: 1px solid #334155;
    border-radius: 4px;
    overflow: hidden;
  }}
  .hp-bar-fill {{
    height: 100%;
    width: 100%;
    background: #38bdf8;
    transition: width 0.08s linear;
  }}
  .unit-card-actions {{ display: flex; gap: 8px; align-items: center; }}
  .cmd-strip {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 7px 10px;
    background: #111822;
    border-top: 1px solid #1e293b;
    gap: 8px;
    flex-wrap: wrap;
  }}
  .cmd-buttons {{ display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }}
  .cmd-btn {{
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 5px 10px;
    border-radius: 7px;
    border: 1.5px solid #334155;
    background: #1a2536;
    color: #e2e8f0;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
  }}
  .cmd-btn:hover {{ filter: brightness(1.12); }}
  .cmd-btn.attack {{ border-color: #ef4444; background: #2b161b; color: #fca5a5; }}
  .cmd-btn.attack.active {{ background: #991b1b; color: #ffffff; }}
  .cmd-btn.defend {{ border-color: #38bdf8; background: #13283d; color: #bae6fd; }}
  .cmd-btn.defend.active {{ background: #0369a1; color: #ffffff; }}
  .cmd-btn.hq-guard {{ border-color: #34d399; background: #102a25; color: #a7f3d0; }}
  .cmd-btn.hq-guard:hover {{ background: #065f46; color: #ffffff; }}
  .cmd-btn.form-btn {{ border-color: #6366f1; background: #171c36; color: #c7d2fe; }}
  .cmd-btn.form-btn:hover {{ background: #252d57; border-color: #818cf8; }}
  .cmd-btn.form-btn.active-form {{ background: #3730a3; border-color: #a5b4fc; color: #ffffff; }}
  .cmd-hint {{ font-size: 11px; color: #94a3b8; }}
  .upg-strip {{
    display: flex;
    align-items: center;
    gap: 7px;
    padding: 7px 10px;
    background: #0c131d;
    border-top: 1px solid #1e293b;
    flex-wrap: wrap;
  }}
  .upg-label {{ font-size: 11.5px; font-weight: 700; color: #94a3b8; margin-right: 2px; }}
  .upg-btn {{
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 5px 10px;
    border-radius: 7px;
    border: 1.5px solid #2b4c7e;
    background: #132238;
    color: #e0f2fe;
    font-size: 11.5px;
    font-weight: 700;
    cursor: pointer;
  }}
  .upg-btn:hover {{ background: #1a3152; border-color: #38bdf8; }}
  .upg-btn.active-mode {{ background: #065f46; border-color: #34d399; color: #ecfdf5; }}
  .upg-btn.rotate-btn {{ border-color: #f59e0b; background: #2b2110; color: #fde68a; }}
  .upg-btn.rotate-btn:hover {{ background: #3f2f15; border-color: #fbbf24; }}
  .upg-btn.disabled {{ opacity: 0.42; cursor: not-allowed; }}
  .upg-cost {{ color: #FACC15; }}
  .upg-lvl {{ color: #7DD3FC; font-size: 10.5px; }}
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

  <div class="unit-card" id="singleUnitCard">
    <div class="unit-info">
      <div class="unit-title-row">
        <span id="cardUnitName">Bộ Binh</span>
        <span class="unit-stance-tag" id="cardUnitStance">Phòng Thủ</span>
      </div>
      <div class="hp-wrap">
        <div class="hp-bar-bg">
          <div class="hp-bar-fill" id="cardHpFill"></div>
        </div>
        <span id="cardHpText">100 / 100 HP</span>
      </div>
    </div>
    <div class="unit-card-actions">
      <button class="cmd-btn attack" id="btnSingleAttack" onclick="setStanceForSingleSelected('attack')">
        <span>⚔️ Tấn Công Riêng</span>
      </button>
      <button class="cmd-btn defend" id="btnSingleDefend" onclick="setStanceForSingleSelected('defend')">
        <span>🛡️ Phòng Thủ Riêng</span>
      </button>
    </div>
  </div>

  <div class="cmd-strip">
    <div class="cmd-buttons">
      <button class="cmd-btn attack" id="btnAttack" onclick="setStanceForAllCombat('attack')">
        <span>⚔️ Tấn Công [A]</span>
      </button>
      <button class="cmd-btn defend" id="btnDefend" onclick="setStanceForAllCombat('defend')">
        <span>🛡️ Phòng Thủ [D]</span>
      </button>
      <button class="cmd-btn hq-guard" id="btnGuardHq" onclick="orderAllCombatToDefendHQ()">
        <span>🏠 Thủ Nhà Chính [H]</span>
      </button>
      <button class="cmd-btn form-btn" id="form_line_h" onclick="applyFormationToSelected('line_h')">
        <span>↔️ Hàng Ngang</span>
      </button>
      <button class="cmd-btn form-btn" id="form_line_v" onclick="applyFormationToSelected('line_v')">
        <span>↕️ Hàng Dọc</span>
      </button>
      <button class="cmd-btn form-btn" id="form_arc" onclick="applyFormationToSelected('arc')">
        <span>🌙 Vòng Cung</span>
      </button>
      <button class="cmd-btn form-btn" id="form_square" onclick="applyFormationToSelected('square')">
        <span>⏹️ Khối Vuông</span>
      </button>
    </div>
    <div class="cmd-hint" id="stanceStatus">
      Lệnh [A]/[D] áp dụng toàn quân (trừ Thợ Mỏ) • Bấm Minimap góc phải dưới để điều quân
    </div>
  </div>

  <div class="upg-strip" id="upgStrip">
    <span class="upg-label">NÂNG CẤP (MAX Lv.{MAX_UPGRADE_LV}):</span>
    <button class="upg-btn" id="btnBuildFence" onclick="toggleFencePlacement()">
      <span>🧱 Xây Hàng Rào</span>
      <span class="upg-cost">$50</span>
    </button>
    <button class="upg-btn rotate-btn" id="btnRotateFence" onclick="rotateFenceOrientation()">
      <span id="rotateFenceLabel">🔄 Hướng: Dọc [R]</span>
    </button>
    <button class="upg-btn" id="upg_dmg" onclick="buyUpgrade('dmg')">
      <span>⚔️ Sát Thương</span>
      <span class="upg-lvl" id="lvl_dmg">Lv.0</span>
      <span class="upg-cost" id="cost_dmg">$120</span>
    </button>
    <button class="upg-btn" id="upg_hp" onclick="buyUpgrade('hp')">
      <span>🛡️ Giáp Máu</span>
      <span class="upg-lvl" id="lvl_hp">Lv.0</span>
      <span class="upg-cost" id="cost_hp">$120</span>
    </button>
    <button class="upg-btn" id="upg_mine" onclick="buyUpgrade('mine')">
      <span>⛏️ Đào Vàng</span>
      <span class="upg-lvl" id="lvl_mine">Lv.0</span>
      <span class="upg-cost" id="cost_mine">$100</span>
    </button>
    <button class="upg-btn" id="upg_vision" onclick="buyUpgrade('vision')">
      <span>🔭 Tầm Nhìn</span>
      <span class="upg-lvl" id="lvl_vision">Lv.0</span>
      <span class="upg-cost" id="cost_vision">$90</span>
    </button>
  </div>

  <div class="bar" id="bar"></div>
</div>

<script>
const UNIT_DEFS = {unit_json};
const DIFF = {diff_json};
const MAX_POP = {MAX_POP};
const MAX_ENEMY_POP = {MAX_ENEMY_POP};
const MAX_UPGRADE_LV = {MAX_UPGRADE_LV};
const CENTER_INCOME = {CENTER_CP_INCOME_PER_SEC};
const PREP_DURATION = {PREP_DURATION};
const MAX_BULLETS = 150;
const MAX_EXPLOSIONS = 24;
const FENCE_COST = 50;
const FENCE_HP = 360;
const FENCE_LEN_HALF = 24;
const FENCE_THICK_HALF = 7;

const MINIMAP = {{ w: 204, h: 112, pad: 12 }};

const UPGRADE_BASE = {{
  dmg: {{ baseCost: 120, stepCost: 60 }},
  hp: {{ baseCost: 120, stepCost: 60 }},
  mine: {{ baseCost: 100, stepCost: 50 }},
  vision: {{ baseCost: 90, stepCost: 45 }}
}};

const ENEMY_NAMES = {{
  "Bo_Binh": "Bộ Binh Địch",
  "RPG": "Chống Tăng Địch",
  "Xe_Tang": "Xe Tăng Địch",
  "MLRS": "Pháo MLRS Địch",
  "Tho_Mo_Dich": "Thợ Mỏ Địch"
}};

const ENEMY_COSTS = {{
  "Tho_Mo_Dich": 60,
  "Bo_Binh": 50,
  "RPG": 80,
  "Xe_Tang": 200,
  "MLRS": 250
}};

const MAX_ENEMY_MINERS = 3;

const canvas = document.getElementById("c");
const ctx = canvas.getContext("2d", {{ alpha: false }});

const fogCanvas = document.createElement("canvas");
fogCanvas.width = canvas.width;
fogCanvas.height = canvas.height;
const fogCtx = fogCanvas.getContext("2d");

const miniFogCanvas = document.createElement("canvas");
miniFogCanvas.width = MINIMAP.w;
miniFogCanvas.height = MINIMAP.h;
const miniFogCtx = miniFogCanvas.getContext("2d");

let money = 200, enemyGold = 200, kills = 0, prepTimer = PREP_DURATION, centerIncomeTimer = 0, enemyTimer = 0, hudTimer = 0;
let spawnSlotCounter = 0;
let placingFence = false;
let fenceOrientation = "vertical";
let activeFormation = "arc";
let minimapDragging = false;
let upgrades = {{ dmg: 0, hp: 0, mine: 0, vision: 0 }};
let units = [], enemies = [], enemyMiners = [], towers = [], fences = [], pendingFences = [], bullets = [], explosions = [], strongholds = [], hideSpots = [], goldMines = [];
let blueHQ = null, redHQ = null;
let gameOver = false;
let cooldowns = {{}}, dragBox = null;
let mousePos = {{ x: -999, y: -999 }};
let hoveredUnit = null;
let fogDirty = true;
let lastFogSignature = "";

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

function getMinimapRect() {{
  return {{
    x: canvas.width - MINIMAP.w - MINIMAP.pad,
    y: canvas.height - MINIMAP.h - MINIMAP.pad,
    w: MINIMAP.w,
    h: MINIMAP.h
  }};
}}

function isPointInMinimap(mx, my) {{
  const r = getMinimapRect();
  return mx >= r.x && mx <= r.x + r.w && my >= r.y && my <= r.y + r.h;
}}

function minimapToWorld(mx, my) {{
  const r = getMinimapRect();
  const nx = Math.max(0, Math.min(1, (mx - r.x) / r.w));
  const ny = Math.max(0, Math.min(1, (my - r.y) / r.h));
  return {{
    x: Math.max(24, Math.min(canvas.width - 24, nx * canvas.width)),
    y: Math.max(24, Math.min(canvas.height - 24, ny * canvas.height))
  }};
}}

function computeFormationOffsets(count, mode) {{
  if (count <= 0) return [];
  if (count === 1) return [{{ dx: 0, dy: 0 }}];

  const offsets = [];
  if (mode === "line_h") {{
    const step = 28;
    const startX = -((count - 1) * step) / 2;
    for (let i = 0; i < count; i++) {{
      offsets.push({{ dx: startX + i * step, dy: 0 }});
    }}
  }} else if (mode === "line_v") {{
    const step = 24;
    const startY = -((count - 1) * step) / 2;
    for (let i = 0; i < count; i++) {{
      offsets.push({{ dx: 0, dy: startY + i * step }});
    }}
  }} else if (mode === "square") {{
    const cols = Math.ceil(Math.sqrt(count));
    const rows = Math.ceil(count / cols);
    const step = 26;
    const startX = -((cols - 1) * step) / 2;
    const startY = -((rows - 1) * step) / 2;
    for (let i = 0; i < count; i++) {{
      const c = i % cols;
      const r = Math.floor(i / cols);
      offsets.push({{ dx: startX + c * step, dy: startY + r * step }});
    }}
  }} else {{
    // "arc": vòng cung hướng về phía đông (địch)
    const radius = Math.max(32, Math.min(84, count * 6.5));
    const sweep = Math.min(Math.PI * 0.95, Math.max(0.45, count * 0.14));
    for (let i = 0; i < count; i++) {{
      const t = count === 1 ? 0 : (i / (count - 1)) - 0.5;
      const ang = t * sweep;
      offsets.push({{
        dx: Math.cos(ang) * radius - radius * 0.45,
        dy: Math.sin(ang) * radius
      }});
    }}
  }}
  return offsets;
}}

function applyFormationToSelected(mode) {{
  activeFormation = mode;
  syncFormationButtons();
  const sel = units.filter(u => u.selected);
  if (sel.length === 0) return;

  const avgX = sel.reduce((s, u) => s + u.x, 0) / sel.length;
  const avgY = sel.reduce((s, u) => s + u.y, 0) / sel.length;
  const cx = sel.length === 1 && sel[0].targetX !== null ? sel[0].targetX : avgX;
  const cy = sel.length === 1 && sel[0].targetY !== null ? sel[0].targetY : avgY;

  const offs = computeFormationOffsets(sel.length, mode);
  sel.forEach((u, idx) => {{
    const o = offs[idx] || {{ dx: 0, dy: 0 }};
    u.targetX = Math.max(24, Math.min(canvas.width - 24, cx + o.dx));
    u.targetY = Math.max(24, Math.min(canvas.height - 24, cy + o.dy));
  }});
}}

function syncFormationButtons() {{
  ["line_h", "line_v", "arc", "square"].forEach(m => {{
    const el = document.getElementById("form_" + m);
    if (el) el.classList.toggle("active-form", activeFormation === m);
  }});
}}

function getFenceDims(orientation) {{
  if (orientation === "horizontal") {{
    return {{ halfW: FENCE_LEN_HALF, halfH: FENCE_THICK_HALF }};
  }}
  return {{ halfW: FENCE_THICK_HALF, halfH: FENCE_LEN_HALF }};
}}

function rotateFenceOrientation() {{
  fenceOrientation = fenceOrientation === "vertical" ? "horizontal" : "vertical";
  syncUpgradesUI();
  syncStanceButtons();
}}

function getUsedPop() {{
  return units.reduce((sum, u) => sum + (u.pop || 1), 0);
}}

function getTotalEnemyCount() {{
  return enemies.length + enemyMiners.length;
}}

function hasEnemyGoldForSpawn(cost) {{
  return enemyGold > 0 && enemyGold >= cost;
}}

function getDmgMult() {{
  return 1 + upgrades.dmg * 0.20;
}}

function getHpMult() {{
  return 1 + upgrades.hp * 0.25;
}}

function getMineYield() {{
  return 80 + upgrades.mine * 30;
}}

function getVisionBonus() {{
  return upgrades.vision * 45;
}}

function getUpgradeCost(key) {{
  const cfg = UPGRADE_BASE[key];
  return cfg.baseCost + upgrades[key] * cfg.stepCost;
}}

function pushBullet(b) {{
  if (bullets.length >= MAX_BULLETS) bullets.shift();
  bullets.push(b);
}}

function pushExplosion(ex) {{
  if (explosions.length >= MAX_EXPLOSIONS) explosions.shift();
  explosions.push(ex);
}}

function initMapFeatures() {{
  const w = canvas.width;
  const h = canvas.height;
  const hpMult = DIFF.enemy_hp_mult || 1.0;
  const dmgMult = DIFF.enemy_dmg_mult || 1.0;

  blueHQ = {{
    id: "HQ_BLUE", name: "Nhà Chính Phe Xanh", isEnemy: false,
    x: 80, y: h / 2, r: 36, hp: 2500, maxHp: 2500, baseVision: 250, vision: 250
  }};
  redHQ = {{
    id: "HQ_RED", name: "Nhà Chính Phe Đỏ", isEnemy: true,
    x: w - 80, y: h / 2, r: 36, hp: 2500, maxHp: 2500
  }};

  const redTowerHp = Math.round(650 * hpMult);
  const redTowerDmg = Math.max(8, Math.round(28 * dmgMult));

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
  fogDirty = true;
  const hpMult = getHpMult();
  const dmgMult = getDmgMult();
  const visBonus = getVisionBonus();
  const scaledHp = Math.round(def.hp * hpMult);
  const scaledDmg = def.dmg > 0 ? Math.round(def.dmg * dmgMult) : 0;
  const scaledVis = def.vision + visBonus;
  return {{
    ...def,
    baseHp: def.hp,
    baseDmg: def.dmg,
    baseVision: def.vision,
    hp: scaledHp,
    maxHp: scaledHp,
    dmg: scaledDmg,
    vision: scaledVis,
    isEnemy: false,
    x, y, angle: 0,
    selected: false, stance: "defend", hidden: false,
    targetX: null, targetY: null, fireCd: 0, idleTime: 0,
    carryGold: 0, mineTimer: 0, assignedMineId: null,
    buildTarget: null, buildTimer: 0
  }};
}}

function toggleFencePlacement() {{
  if (gameOver) return;
  const hasMiner = units.some(u => u.id === "Tho_Mo");
  if (!placingFence && (money < FENCE_COST || !hasMiner)) return;
  placingFence = !placingFence;
  canvas.classList.toggle("placing", placingFence);
  syncUpgradesUI();
  syncStanceButtons();
}}

function assignMinerToBuildFence(tx, ty) {{
  if (money < FENCE_COST) {{ placingFence = false; canvas.classList.remove("placing"); syncUpgradesUI(); return; }}
  const freeMiners = units.filter(u => u.id === "Tho_Mo" && !u.buildTarget);
  const pool = freeMiners.length > 0 ? freeMiners : units.filter(u => u.id === "Tho_Mo");
  if (pool.length === 0) {{ placingFence = false; canvas.classList.remove("placing"); syncUpgradesUI(); return; }}

  pool.sort((a, b) => Math.hypot(a.x - tx, a.y - ty) - Math.hypot(b.x - tx, b.y - ty));
  const miner = pool[0];
  money -= FENCE_COST;
  const dims = getFenceDims(fenceOrientation);
  const site = {{ x: tx, y: ty, orientation: fenceOrientation, halfW: dims.halfW, halfH: dims.halfH, r: FENCE_LEN_HALF, progress: 0 }};
  pendingFences.push(site);
  miner.buildTarget = site;
  miner.buildTimer = 0;
  miner.carryGold = 0;
  miner.targetX = tx;
  miner.targetY = ty;
  placingFence = false;
  canvas.classList.remove("placing");
  syncUpgradesUI();
  syncHudAndButtons();
}}

function buyUpgrade(key) {{
  if (gameOver || !UPGRADE_BASE[key]) return;
  if (upgrades[key] >= MAX_UPGRADE_LV) return;
  const cost = getUpgradeCost(key);
  if (money < cost) return;
  money -= cost;
  upgrades[key] += 1;

  if (key === "dmg") {{
    const mult = getDmgMult();
    units.forEach(u => {{
      if (u.baseDmg > 0) u.dmg = Math.round(u.baseDmg * mult);
    }});
  }} else if (key === "hp") {{
    const mult = getHpMult();
    units.forEach(u => {{
      const newMax = Math.round(u.baseHp * mult);
      const gain = Math.max(0, newMax - u.maxHp);
      u.maxHp = newMax;
      u.hp = Math.min(u.maxHp, u.hp + gain);
    }});
  }} else if (key === "vision") {{
    const bonus = getVisionBonus();
    blueHQ.vision = blueHQ.baseVision + bonus;
    units.forEach(u => {{
      u.vision = u.baseVision + bonus;
    }});
    fogDirty = true;
  }}

  syncUpgradesUI();
  syncHudAndButtons();
}}

function syncUpgradesUI() {{
  const hasMiner = units.some(u => u.id === "Tho_Mo");
  const fenceBtn = document.getElementById("btnBuildFence");
  fenceBtn.classList.toggle("active-mode", placingFence);
  fenceBtn.classList.toggle("disabled", !placingFence && (money < FENCE_COST || !hasMiner));

  const rotLabel = document.getElementById("rotateFenceLabel");
  rotLabel.textContent = fenceOrientation === "vertical" ? "🔄 Hướng: Dọc [R]" : "🔄 Hướng: Ngang [R]";

  ["dmg", "hp", "mine", "vision"].forEach(k => {{
    const isMax = upgrades[k] >= MAX_UPGRADE_LV;
    const cost = getUpgradeCost(k);
    document.getElementById("lvl_" + k).textContent = isMax ? "MAX" : `Lv.${{upgrades[k]}}`;
    document.getElementById("cost_" + k).textContent = isMax ? "—" : `$${{cost}}`;
    document.getElementById("upg_" + k).classList.toggle("disabled", isMax || money < cost);
  }});
}}

function spawnEnemyMiner() {{
  if (enemyMiners.length >= MAX_ENEMY_MINERS || getTotalEnemyCount() >= MAX_ENEMY_POP) return;
  const cost = ENEMY_COSTS["Tho_Mo_Dich"] || 60;
  if (!hasEnemyGoldForSpawn(cost)) return;
  enemyGold -= cost;

  const spdMult = DIFF.enemy_spd_mult || 1.65;
  enemyMiners.push({{
    id: "Tho_Mo_Dich", name: ENEMY_NAMES["Tho_Mo_Dich"], isEnemy: true, isMiner: true,
    canHide: true, hidden: false,
    x: canvas.width - 135 + (Math.random() - 0.5) * 25,
    y: canvas.height / 2 + (Math.random() - 0.5) * 80,
    angle: Math.PI, hp: 70, maxHp: 70, spd: +(1.75 * spdMult * 0.65).toFixed(2),
    r: 11, carryGold: 0, mineTimer: 0, assignedMineId: null
  }});
}}

function ensureEnemyMiners() {{
  while (enemyMiners.length < MAX_ENEMY_MINERS && getTotalEnemyCount() < MAX_ENEMY_POP) {{
    const before = enemyMiners.length;
    spawnEnemyMiner();
    if (enemyMiners.length === before) break;
  }}
}}

function getCombatSpawnPos() {{
  const cols = 4;
  const rows = 5;
  const spacingX = 28;
  const spacingY = 26;
  const slot = spawnSlotCounter % (cols * rows);
  spawnSlotCounter++;

  const col = slot % cols;
  const row = Math.floor(slot / cols);

  const baseX = 212;
  const baseY = canvas.height / 2 - ((rows - 1) * spacingY) / 2;

  return {{
    x: Math.min(canvas.width - 60, baseX + col * spacingX),
    y: Math.max(40, Math.min(canvas.height - 40, baseY + row * spacingY))
  }};
}}

function buyUnit(id) {{
  if (gameOver) return;
  const def = UNIT_DEFS.find(u => u.id === id);
  if (!def || cooldowns[id] > 0 || money < def.cost) return;
  if (getUsedPop() + def.pop > MAX_POP) return;

  money -= def.cost;
  cooldowns[id] = def.cd;

  if (id === "Tho_Mo") {{
    units.push(makeFriendlyUnit(def, 132 + (Math.random() - 0.5) * 24, canvas.height / 2 + (Math.random() - 0.5) * 70));
  }} else {{
    const pos = getCombatSpawnPos();
    units.push(makeFriendlyUnit(def, pos.x, pos.y));
  }}
}}

function getSingleSelectedCombatUnit() {{
  const selected = units.filter(u => u.selected);
  if (selected.length !== 1) return null;
  const u = selected[0];
  if (u.id === "Tho_Mo") return null;
  return u;
}}

function setStanceForSingleSelected(stance) {{
  const u = getSingleSelectedCombatUnit();
  if (!u) return;
  u.stance = stance;
  if (stance === "defend") {{
    u.targetX = null;
    u.targetY = null;
  }} else if (stance === "attack") {{
    u.targetX = redHQ.x - 45;
    u.targetY = Math.max(70, Math.min(canvas.height - 70, redHQ.y));
  }}
  syncStanceButtons();
}}

function setStanceForAllCombat(stance) {{
  const combatUnits = units.filter(u => u.id !== "Tho_Mo");
  if (combatUnits.length === 0) return;
  combatUnits.forEach((u, idx) => {{
    u.stance = stance;
    if (stance === "defend") {{
      u.targetX = null;
      u.targetY = null;
    }} else if (stance === "attack") {{
      const spreadY = (idx - (combatUnits.length - 1) / 2) * 18;
      u.targetX = redHQ.x - 45;
      u.targetY = Math.max(60, Math.min(canvas.height - 60, redHQ.y + spreadY));
    }}
  }});
  syncStanceButtons();
}}

function orderAllCombatToDefendHQ() {{
  const combatUnits = units.filter(u => u.id !== "Tho_Mo");
  if (combatUnits.length === 0) return;
  combatUnits.forEach((u, idx) => {{
    const angle = (idx / Math.max(1, combatUnits.length)) * Math.PI * 2;
    const radius = 56 + (idx % 3) * 16;
    u.stance = "defend";
    u.targetX = Math.max(36, Math.min(canvas.width - 36, blueHQ.x + Math.cos(angle) * radius));
    u.targetY = Math.max(36, Math.min(canvas.height - 36, blueHQ.y + Math.sin(angle) * radius));
  }});
  syncStanceButtons();
  document.getElementById("stanceStatus").textContent = `Đã lệnh toàn bộ ${{combatUnits.length}} quân chiến đấu (trừ Thợ Mỏ) quay về thủ Nhà Chính Xanh`;
}}

function syncSingleUnitCard() {{
  const card = document.getElementById("singleUnitCard");
  const single = getSingleSelectedCombatUnit();
  if (!single) {{
    card.classList.remove("visible");
    return;
  }}

  card.classList.add("visible");
  const curHp = Math.max(0, Math.ceil(single.hp));
  const maxHp = Math.max(1, Math.ceil(single.maxHp));
  const pct = Math.max(0, Math.min(100, (curHp / maxHp) * 100));

  document.getElementById("cardUnitName").textContent = single.name;
  const stanceTag = document.getElementById("cardUnitStance");
  stanceTag.textContent = single.stance === "attack" ? "Tấn Công" : "Phòng Thủ";
  stanceTag.style.background = single.stance === "attack" ? "#7f1d1d" : "#0369a1";
  stanceTag.style.color = "#ffffff";

  document.getElementById("cardHpText").textContent = `${{curHp}} / ${{maxHp}} HP`;
  const fill = document.getElementById("cardHpFill");
  fill.style.width = `${{pct}}%`;
  fill.style.background = pct > 50 ? "#38bdf8" : (pct > 25 ? "#facc15" : "#ef4444");

  document.getElementById("btnSingleAttack").classList.toggle("active", single.stance === "attack");
  document.getElementById("btnSingleDefend").classList.toggle("active", single.stance === "defend");
}}

function syncStanceButtons() {{
  const btnAtk = document.getElementById("btnAttack");
  const btnDef = document.getElementById("btnDefend");
  const statusEl = document.getElementById("stanceStatus");
  const combatAll = units.filter(u => u.id !== "Tho_Mo");
  const selected = units.filter(u => u.selected);

  btnAtk.classList.remove("active");
  btnDef.classList.remove("active");

  if (combatAll.length > 0) {{
    const atkAll = combatAll.filter(u => u.stance === "attack").length;
    const defAll = combatAll.filter(u => u.stance === "defend").length;
    if (atkAll === combatAll.length) btnAtk.classList.add("active");
    else if (defAll === combatAll.length) btnDef.classList.add("active");
  }}

  const single = getSingleSelectedCombatUnit();
  if (placingFence) {{
    const dir = fenceOrientation === "vertical" ? "Dọc" : "Ngang";
    statusEl.textContent = `Đang đặt Hàng Rào ${{dir}} ($50) • Bấm [R] để xoay Dọc/Ngang • Chuột trái để đặt (Esc để hủy)`;
  }} else if (single) {{
    statusEl.textContent = `Đang chọn 1 đơn vị (${{single.name}}) • Lệnh [A]/[D] áp dụng toàn quân (trừ Thợ Mỏ)`;
  }} else if (selected.length > 0) {{
    statusEl.textContent = `Đã chọn ${{selected.length}} đơn vị • Chuột phải hoặc bấm Minimap để di chuyển đội hình`;
  }} else {{
    statusEl.textContent = "Lệnh [A]/[D] áp dụng toàn quân (trừ Thợ Mỏ) • Bấm Minimap góc phải dưới để điều quân";
  }}

  syncFormationButtons();
  syncSingleUnitCard();
}}

function spawnEnemy(type = "Bo_Binh") {{
  if (enemyGold <= 0) return;
  const modeCap = Math.min(DIFF.max_enemies, MAX_ENEMY_POP);
  if (enemies.length >= modeCap || getTotalEnemyCount() >= MAX_ENEMY_POP) return;

  const activeTanks = enemies.filter(e => e.id === "Xe_Tang").length;
  const maxTanks = DIFF.max_enemy_tanks || 3;
  if (type === "Xe_Tang" && activeTanks >= maxTanks) {{
    type = Math.random() < 0.5 ? "RPG" : "Bo_Binh";
  }}

  let cost = ENEMY_COSTS[type] || 50;
  if (!hasEnemyGoldForSpawn(cost)) {{
    if (type !== "Bo_Binh" && hasEnemyGoldForSpawn(ENEMY_COSTS["Bo_Binh"])) {{
      type = "Bo_Binh";
      cost = ENEMY_COSTS["Bo_Binh"];
    }} else {{
      return;
    }}
  }}
  enemyGold -= cost;

  const isTank = type === "Xe_Tang";
  const isArtillery = type === "MLRS";
  const isHeavy = isTank || isArtillery;
  const isRpg = type === "RPG";
  const hpMult = DIFF.enemy_hp_mult || 1.0;
  const dmgMult = DIFF.enemy_dmg_mult || 1.0;
  const heavyDmgMult = DIFF.enemy_heavy_dmg_mult !== undefined ? DIFF.enemy_heavy_dmg_mult : dmgMult;
  const spdMult = DIFF.enemy_spd_mult || 1.65;

  const baseHp = isTank ? 320 : (isArtillery ? 130 : (isRpg ? 80 : 85));
  const scaledHp = Math.round(baseHp * hpMult);
  const baseDmg = isTank ? 45 : (isArtillery ? 30 : (isRpg ? 35 : 12));
  const activeDmgMult = isHeavy ? heavyDmgMult : dmgMult;
  const scaledDmg = Math.max(5, Math.round(baseDmg * activeDmgMult));
  const baseSpd = isTank ? 1.15 : (isArtillery ? 1.15 : (isRpg ? 1.65 : 1.85));

  enemies.push({{
    id: type, name: ENEMY_NAMES[type] || "Quân Địch", isEnemy: true,
    canHide: !isTank && !isArtillery, hidden: false,
    x: canvas.width - 125 - Math.random() * 35,
    y: 80 + Math.random() * (canvas.height - 160),
    angle: Math.PI, hp: scaledHp, maxHp: scaledHp,
    spd: +(baseSpd * spdMult * 0.65).toFixed(2),
    rng: isArtillery ? 325 : (isTank ? 185 : (isRpg ? 165 : 130)),
    dmg: scaledDmg,
    rate: isTank ? 2.3 : (isArtillery ? 4.2 : (isRpg ? 2.5 : 0.95)),
    r: isTank ? 17 : (isArtillery ? 15 : 11),
    fireCd: 0.4 + Math.random() * 0.6, guardingHq: false
  }});
}}

function spawnEnemyWave() {{
  if (enemyGold <= 0) return;
  spawnEnemyMiner();
  if (enemyGold <= 0) return;

  const modeCap = Math.min(DIFF.max_enemies, MAX_ENEMY_POP);
  const available = Math.min(modeCap - enemies.length, MAX_ENEMY_POP - getTotalEnemyCount());
  if (available <= 0) return;

  const span = DIFF.batch_max - DIFF.batch_min + 1;
  const desiredBatch = DIFF.batch_min + Math.floor(Math.random() * span);
  const batchSize = Math.min(available, desiredBatch);

  for (let i = 0; i < batchSize; i++) {{
    if (enemyGold <= 0) break;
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
    if (idx % 2 === 0 || Math.hypot(en.x - redHQ.x, en.y - redHQ.y) <= 260) en.guardingHq = true;
  }});
}}

function endGame(playerWon) {{
  if (gameOver) return;
  gameOver = true;
  placingFence = false;
  minimapDragging = false;
  canvas.classList.remove("placing");
  syncHudAndButtons();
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
  money = 200; enemyGold = 200; kills = 0; prepTimer = PREP_DURATION;
  centerIncomeTimer = 0; enemyTimer = 0; hudTimer = 0; spawnSlotCounter = 0; gameOver = false;
  placingFence = false; fenceOrientation = "vertical"; activeFormation = "arc"; minimapDragging = false;
  canvas.classList.remove("placing");
  upgrades = {{ dmg: 0, hp: 0, mine: 0, vision: 0 }};
  units = []; enemies = []; enemyMiners = []; towers = []; fences = []; pendingFences = [];
  bullets = []; explosions = []; dragBox = null; hoveredUnit = null;
  fogDirty = true; lastFogSignature = "";
  document.getElementById("endOverlay").style.display = "none";
  UNIT_DEFS.forEach(d => cooldowns[d.id] = 0);
  initMapFeatures();

  const minerDef = UNIT_DEFS.find(u => u.id === "Tho_Mo");
  const infDef = UNIT_DEFS.find(u => u.id === "Bo_Binh");
  units.push(makeFriendlyUnit(minerDef, 132, canvas.height / 2));
  units.push(makeFriendlyUnit(infDef, 212, canvas.height / 2 - 26));
  units.push(makeFriendlyUnit(infDef, 212, canvas.height / 2 + 26));
  spawnSlotCounter = 2;

  ensureEnemyMiners();
  syncUpgradesUI();
  syncStanceButtons();
  syncHudAndButtons();
}}

window.addEventListener("keydown", e => {{
  if (e.key === "Escape" && placingFence) {{
    placingFence = false;
    canvas.classList.remove("placing");
    syncUpgradesUI();
    syncStanceButtons();
    return;
  }}
  const k = e.key.toLowerCase();
  if (k === "r") {{
    rotateFenceOrientation();
    return;
  }}
  const def = UNIT_DEFS.find(u => u.key === e.key);
  if (def) {{ buyUnit(def.id); return; }}
  if (k === "a") setStanceForAllCombat("attack");
  if (k === "d") setStanceForAllCombat("defend");
  if (k === "h") orderAllCombatToDefendHQ();
}});

canvas.addEventListener("contextmenu", e => e.preventDefault());

canvas.addEventListener("mousedown", e => {{
  if (gameOver) return;
  const rect = canvas.getBoundingClientRect();
  const mx = (e.clientX - rect.left) * (canvas.width / rect.width);
  const my = (e.clientY - rect.top) * (canvas.height / rect.height);

  if (isPointInMinimap(mx, my)) {{
    if (e.button === 0 && units.some(u => u.selected)) {{
      minimapDragging = true;
      const wp = minimapToWorld(mx, my);
      issueMove(wp.x, wp.y);
      syncStanceButtons();
    }}
    return;
  }}

  if (placingFence) {{
    if (e.button === 0) {{
      assignMinerToBuildFence(mx, my);
    }} else if (e.button === 2) {{
      placingFence = false;
      canvas.classList.remove("placing");
      syncUpgradesUI();
      syncStanceButtons();
    }}
    return;
  }}

  if (e.button === 2) {{
    if (units.some(u => u.selected)) {{ issueMove(mx, my); syncStanceButtons(); }}
    return;
  }}
  if (e.button === 0) dragBox = {{ startX: mx, startY: my, curX: mx, curY: my }};
}});

canvas.addEventListener("mousemove", e => {{
  const rect = canvas.getBoundingClientRect();
  mousePos.x = (e.clientX - rect.left) * (canvas.width / rect.width);
  mousePos.y = (e.clientY - rect.top) * (canvas.height / rect.height);

  if (minimapDragging && units.some(u => u.selected)) {{
    const wp = minimapToWorld(mousePos.x, mousePos.y);
    issueMove(wp.x, wp.y);
    return;
  }}

  if (dragBox) {{ dragBox.curX = mousePos.x; dragBox.curY = mousePos.y; }}
}});

canvas.addEventListener("mouseleave", () => {{
  mousePos.x = -999; mousePos.y = -999; hoveredUnit = null; minimapDragging = false;
}});

window.addEventListener("mouseup", () => {{
  minimapDragging = false;
}});

canvas.addEventListener("mouseup", e => {{
  if (minimapDragging) minimapDragging = false;
  if (!dragBox || e.button !== 0 || gameOver) return;
  const x1 = Math.min(dragBox.startX, dragBox.curX), y1 = Math.min(dragBox.startY, dragBox.curY);
  const x2 = Math.max(dragBox.startX, dragBox.curX), y2 = Math.max(dragBox.startY, dragBox.curY);

  if (Math.hypot(x2 - x1, y2 - y1) > 8) {{
    if (!e.shiftKey) units.forEach(u => u.selected = false);
    units.forEach(u => {{ if (u.x >= x1 && u.x <= x2 && u.y >= y1 && u.y <= y2) u.selected = true; }});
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
  const offs = computeFormationOffsets(sel.length, activeFormation);
  sel.forEach((u, i) => {{
    const o = offs[i] || {{ dx: 0, dy: 0 }};
    const destX = Math.max(24, Math.min(canvas.width - 24, tx + o.dx));
    const destY = Math.max(24, Math.min(canvas.height - 24, ty + o.dy));
    u.targetX = destX;
    u.targetY = destY;
    if (u.id === "Tho_Mo") {{
      u.buildTarget = null;
      u.buildTimer = 0;
      const nearMine = goldMines.find(m => m.goldLeft > 0 && Math.hypot(m.x - tx, m.y - ty) <= m.r + 45);
      u.assignedMineId = nearMine ? nearMine.id : null;
    }}
  }});
}}

function dist(a, b) {{ return Math.hypot(a.x - b.x, a.y - b.y); }}
function isInsideHideSpot(x, y) {{ return hideSpots.some(h => Math.hypot(x - h.x, y - h.y) <= h.r); }}

function hitFenceBox(px, py, f, pad = 4) {{
  return Math.abs(px - f.x) <= f.halfW + pad && Math.abs(py - f.y) <= f.halfH + pad;
}}

function isRevealedToPlayer(x, y) {{
  if (Math.hypot(x - blueHQ.x, y - blueHQ.y) <= blueHQ.vision) return true;
  for (const t of towers) if (!t.isEnemy && Math.hypot(x - t.x, y - t.y) <= t.rng + 35) return true;
  for (const cp of strongholds) if (cp.owner === "player" && Math.hypot(x - cp.x, y - cp.y) <= cp.r + 105) return true;
  for (const f of fences) if (Math.hypot(x - f.x, y - f.y) <= 130) return true;
  for (const u of units) if (Math.hypot(x - u.x, y - u.y) <= u.vision) return true;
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
  units.forEach(u => u.hidden = u.canHide && isInsideHideSpot(u.x, u.y));
  enemies.forEach(en => en.hidden = en.canHide && isInsideHideSpot(en.x, en.y));
  enemyMiners.forEach(m => m.hidden = m.canHide && isInsideHideSpot(m.x, m.y));
}}

function updateStrongholds(dt) {{
  strongholds.forEach(cp => {{
    const prevOwner = cp.owner;
    const blueIn = units.filter(u => Math.hypot(u.x - cp.x, u.y - cp.y) <= cp.r);
    const redIn = enemies.filter(en => Math.hypot(en.x - cp.x, en.y - cp.y) <= cp.r);
    if (blueIn.length > 0 && redIn.length === 0) cp.progress = Math.min(100, cp.progress + dt * 22);
    else if (redIn.length > 0 && blueIn.length === 0) cp.progress = Math.max(-100, cp.progress - dt * 22);

    if (cp.progress >= 100) cp.owner = "player";
    else if (cp.progress <= -100) cp.owner = "enemy";
    else if (Math.abs(cp.progress) < 35) cp.owner = "neutral";

    if (cp.owner !== prevOwner) fogDirty = true;

    if (cp.owner === "player") {{
      blueIn.forEach(u => {{ if (u.hp < u.maxHp) u.hp = Math.min(u.maxHp, u.hp + dt * 4); }});
    }}
  }});

  const midCp = strongholds.find(cp => cp.id === "CP_MID");
  const hasCenterBonus = midCp && midCp.owner === "player";
  if (hasCenterBonus) {{
    centerIncomeTimer += dt;
    if (centerIncomeTimer >= 1) {{ centerIncomeTimer -= 1; money += CENTER_INCOME; }}
  }} else {{
    centerIncomeTimer = 0;
  }}
}}

function updateMinerUnit(u, dt) {{
  if (u.buildTarget) {{
    const bt = u.buildTarget;
    const dSite = Math.hypot(bt.x - u.x, bt.y - u.y);
    if (dSite > 10) {{
      u.angle = Math.atan2(bt.y - u.y, bt.x - u.x);
      u.x += Math.cos(u.angle) * u.spd;
      u.y += Math.sin(u.angle) * u.spd;
      return;
    }}
    u.targetX = null;
    u.targetY = null;
    u.buildTimer += dt;
    bt.progress = Math.min(100, (u.buildTimer / 1.4) * 100);
    if (u.buildTimer >= 1.4) {{
      fences.push({{
        id: "FENCE_" + Date.now() + "_" + Math.random().toString(36).slice(2, 6),
        name: bt.orientation === "horizontal" ? "Hàng Rào Ngang" : "Hàng Rào Dọc",
        isFence: true,
        orientation: bt.orientation,
        halfW: bt.halfW,
        halfH: bt.halfH,
        x: bt.x,
        y: bt.y,
        r: FENCE_LEN_HALF,
        hp: FENCE_HP,
        maxHp: FENCE_HP
      }});
      pendingFences = pendingFences.filter(p => p !== bt);
      u.buildTarget = null;
      u.buildTimer = 0;
      fogDirty = true;
    }}
    return;
  }}

  if (u.targetX !== null && u.targetY !== null) {{
    const dx = u.targetX - u.x, dy = u.targetY - u.y, d = Math.hypot(dx, dy);
    if (d > 4) {{
      u.angle = Math.atan2(dy, dx); u.x += Math.cos(u.angle) * u.spd; u.y += Math.sin(u.angle) * u.spd; return;
    }} else {{ u.targetX = null; u.targetY = null; }}
  }}

  if (u.carryGold > 0) {{
    const dHq = Math.hypot(blueHQ.x - u.x, blueHQ.y - u.y);
    if (dHq > blueHQ.r + 10) {{
      u.angle = Math.atan2(blueHQ.y - u.y, blueHQ.x - u.x); u.x += Math.cos(u.angle) * u.spd; u.y += Math.sin(u.angle) * u.spd;
    }} else {{ money += u.carryGold; u.carryGold = 0; u.mineTimer = 0; }}
    return;
  }}

  let mine = goldMines.find(m => m.id === u.assignedMineId && m.goldLeft > 0);
  if (!mine) {{
    const available = goldMines.filter(m => m.goldLeft > 0);
    if (available.length === 0) return;
    available.sort((a, b) => dist(u, a) - dist(u, b));
    mine = available[0]; u.assignedMineId = mine.id;
  }}

  const dMine = Math.hypot(mine.x - u.x, mine.y - u.y);
  if (dMine > mine.r + 8) {{
    u.angle = Math.atan2(mine.y - u.y, mine.x - u.x); u.x += Math.cos(u.angle) * u.spd; u.y += Math.sin(u.angle) * u.spd;
  }} else {{
    u.mineTimer += dt;
    if (u.mineTimer >= 1.8) {{
      u.mineTimer = 0;
      const yieldCap = getMineYield();
      const mined = Math.min(yieldCap, mine.goldLeft);
      mine.goldLeft -= mined;
      u.carryGold = mined;
    }}
  }}
}}

function updateEnemyMiner(m, dt) {{
  if (m.carryGold > 0) {{
    const dHq = Math.hypot(redHQ.x - m.x, redHQ.y - m.y);
    if (dHq > redHQ.r + 10) {{
      m.angle = Math.atan2(redHQ.y - m.y, redHQ.x - m.x); m.x += Math.cos(m.angle) * m.spd; m.y += Math.sin(m.angle) * m.spd;
    }} else {{ enemyGold += m.carryGold; m.carryGold = 0; m.mineTimer = 0; }}
    return;
  }}

  let mine = goldMines.find(g => g.id === m.assignedMineId && g.goldLeft > 0);
  if (!mine) {{
    const rightMines = goldMines.filter(g => g.goldLeft > 0 && g.x >= canvas.width * 0.5);
    const pool = rightMines.length > 0 ? rightMines : goldMines.filter(g => g.goldLeft > 0);
    if (pool.length === 0) return;
    pool.sort((a, b) => dist(m, a) - dist(m, b));
    mine = pool[0]; m.assignedMineId = mine.id;
  }}

  const dMine = Math.hypot(mine.x - m.x, mine.y - m.y);
  if (dMine > mine.r + 8) {{
    m.angle = Math.atan2(mine.y - m.y, mine.x - m.x); m.x += Math.cos(m.angle) * m.spd; m.y += Math.sin(m.angle) * m.spd;
  }} else {{
    m.mineTimer += dt;
    if (m.mineTimer >= 1.8) {{
      m.mineTimer = 0; const mined = Math.min(80, mine.goldLeft); mine.goldLeft -= mined; m.carryGold = mined;
    }}
  }}
}}

function updateTowers(dt) {{
  towers.forEach(t => {{
    if (t.fireCd > 0) t.fireCd -= dt;
    let target = null, bestD = Infinity;
    if (!t.isEnemy) {{
      for (const en of [...enemies, ...enemyMiners]) {{
        if (!isEnemyVisibleToPlayer(en)) continue;
        const d = dist(t, en);
        if (d <= t.rng + en.r && d < bestD) {{ bestD = d; target = en; }}
      }}
    }} else {{
      for (const u of [...units, ...fences]) {{
        if (!u.isFence && !isUnitVisibleToEnemy(u)) continue;
        const d = dist(t, u);
        if (d <= t.rng + u.r && d < bestD) {{ bestD = d; target = u; }}
      }}
    }}
    if (target) {{
      t.angle = Math.atan2(target.y - t.y, target.x - t.x);
      if (t.fireCd <= 0) {{
        t.fireCd = t.rate;
        pushBullet({{ team: t.isEnemy ? "enemy" : "player", ownerId: "Tower", x: t.x, y: t.y, angle: t.angle, dmg: t.dmg, speed: 11.5, splash: 0, targetX: null, targetY: null, life: 75 }});
      }}
    }}
  }});
}}

function updateHoveredUnit() {{
  hoveredUnit = null;
  if (isPointInMinimap(mousePos.x, mousePos.y)) return;
  let bestDist = Infinity;
  const candidates = [blueHQ, ...goldMines, ...fences, ...units, ...towers.filter(t => !t.isEnemy)];
  if (isRevealedToPlayer(redHQ.x, redHQ.y)) candidates.push(redHQ);
  towers.filter(t => t.isEnemy && isRevealedToPlayer(t.x, t.y)).forEach(t => candidates.push(t));
  enemies.forEach(en => {{ if (isEnemyVisibleToPlayer(en)) candidates.push(en); }});
  enemyMiners.forEach(m => {{ if (isEnemyVisibleToPlayer(m)) candidates.push(m); }});

  for (const obj of candidates) {{
    const isHit = obj.isFence
      ? hitFenceBox(mousePos.x, mousePos.y, obj, 7)
      : Math.hypot(mousePos.x - obj.x, mousePos.y - obj.y) <= obj.r + 8;
    const d = Math.hypot(mousePos.x - obj.x, mousePos.y - obj.y);
    if (isHit && d < bestDist) {{ bestDist = d; hoveredUnit = obj; }}
  }}
}}

function syncHudAndButtons() {{
  const midCp = strongholds.find(cp => cp.id === "CP_MID");
  const hasCenterBonus = midCp && midCp.owner === "player";
  document.getElementById("centerIncome").textContent = hasCenterBonus ? `+$${{CENTER_INCOME}}/s` : "+$0/s";

  const phaseBadge = document.getElementById("phaseBadge");
  if (prepTimer > 0) {{
    phaseBadge.textContent = `CHUẨN BỊ: ${{prepTimer.toFixed(1)}}s`;
    phaseBadge.classList.remove("combat");
  }} else {{
    phaseBadge.textContent = "GIAO TRANH";
    phaseBadge.classList.add("combat");
  }}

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

  syncUpgradesUI();
  syncSingleUnitCard();
}}

function update(dt) {{
  if (gameOver) return;

  if (prepTimer > 0) {{
    prepTimer = Math.max(0, prepTimer - dt);
    if (prepTimer === 0) {{ spawnEnemyWave(); enemyTimer = 0; }}
  }} else {{
    enemyTimer += dt;
    if (enemyTimer >= DIFF.spawn_interval) {{ enemyTimer = 0; spawnEnemyWave(); }}
  }}

  updateStrongholds(dt);
  updateStealthStates();
  updateEnemyHqDefense();
  updateTowers(dt);

  for (const k in cooldowns) if (cooldowns[k] > 0) cooldowns[k] = Math.max(0, cooldowns[k] - dt);

  units.forEach(u => {{
    if (u.id === "Tho_Mo") {{ updateMinerUnit(u, dt); return; }}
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
    if (!nearestTarget && redHqVisible) {{ nearestTarget = redHQ; bestD = distToRedHq; }}

    if (u.targetX !== null && u.targetY !== null) {{
      const dx = u.targetX - u.x, dy = u.targetY - u.y, d = Math.hypot(dx, dy);
      if (d > 4) {{
        u.angle = Math.atan2(dy, dx); u.x += Math.cos(u.angle) * u.spd; u.y += Math.sin(u.angle) * u.spd;
      }} else {{ u.targetX = null; u.targetY = null; }}
    }} else if (u.stance === "attack") {{
      if (nearestTarget && bestD > Math.max(24, u.rng * 0.85)) {{
        u.angle = Math.atan2(nearestTarget.y - u.y, nearestTarget.x - u.x); u.x += Math.cos(u.angle) * u.spd; u.y += Math.sin(u.angle) * u.spd;
      }} else if (!nearestTarget && Math.hypot(redHQ.x - 45 - u.x, redHQ.y - u.y) > 30) {{
        const gx = redHQ.x - 45, gy = redHQ.y;
        u.angle = Math.atan2(gy - u.y, gx - u.x); u.x += Math.cos(u.angle) * u.spd; u.y += Math.sin(u.angle) * u.spd;
      }}
    }}

    let shootTarget = null, shootDist = Infinity;
    for (const en of allHostiles) {{
      if (!en.isTower && !isEnemyVisibleToPlayer(en)) continue;
      const d = dist(u, en);
      if (d <= u.rng + (en.r || 0) * 0.5 && d < shootDist) {{ shootDist = d; shootTarget = en; }}
    }}
    if (!shootTarget && redHqVisible && distToRedHq <= u.rng + redHQ.r * 0.6) {{ shootTarget = redHQ; shootDist = distToRedHq; }}

    if (u.rng > 0 && shootTarget && !(u.id === "MLRS" && shootDist < 110)) {{
      u.angle = Math.atan2(shootTarget.y - u.y, shootTarget.x - u.x);
      if (u.fireCd <= 0) {{
        u.fireCd = u.rate;
        if (u.id === "MLRS") {{
          for (let i = 0; i < 4; i++) {{
            const jx = shootTarget.x + (Math.random() - 0.5) * 55;
            const jy = shootTarget.y + (Math.random() - 0.5) * 55;
            pushBullet({{ team: "player", ownerId: u.id, x: u.x, y: u.y, angle: Math.atan2(jy - u.y, jx - u.x), dmg: u.dmg, speed: 6.5, splash: 42, targetX: jx, targetY: jy, life: 80 }});
          }}
        }} else if (u.id === "Phao_Binh") {{
          pushBullet({{ team: "player", ownerId: u.id, x: u.x, y: u.y, angle: u.angle, dmg: u.dmg, speed: 17.5, splash: 18, targetX: null, targetY: null, life: 70, fastTracer: true }});
        }} else {{
          pushBullet({{ team: "player", ownerId: u.id, x: u.x, y: u.y, angle: u.angle, dmg: u.dmg, speed: 9.5, splash: u.id === "RPG" ? 28 : 0, targetX: null, targetY: null, life: 80 }});
        }}
      }}
    }}
  }});

  enemyMiners.forEach(m => updateEnemyMiner(m, dt));

  enemies.forEach((en, idx) => {{
    if (en.fireCd > 0) en.fireCd -= dt;
    let nearest = null, bestD = Infinity;
    for (const u of [...units, ...fences, ...towers.filter(t => !t.isEnemy)]) {{
      if (!u.isTower && !u.isFence && !isUnitVisibleToEnemy(u)) continue;
      const d = dist(en, u);
      if (d < bestD) {{ bestD = d; nearest = u; }}
    }}
    const distToBlueHq = dist(en, blueHQ);
    if (!nearest || distToBlueHq < bestD) {{
      if (distToBlueHq <= en.rng + blueHQ.r * 0.6) {{ nearest = blueHQ; bestD = distToBlueHq; }}
    }}

    if (nearest && bestD <= en.rng + (nearest.r || 0) * 0.55) {{
      en.angle = Math.atan2(nearest.y - en.y, nearest.x - en.x);
      if (en.fireCd <= 0) {{
        en.fireCd = en.rate;
        pushBullet({{ team: "enemy", ownerId: en.id, x: en.x, y: en.y, angle: en.angle, dmg: en.dmg, speed: 7.5, splash: en.id === "MLRS" ? 30 : 0, targetX: null, targetY: null, life: 80 }});
      }}
    }} else if (en.guardingHq) {{
      const ang = (idx / Math.max(1, enemies.length)) * Math.PI * 2;
      const gx = redHQ.x + Math.cos(ang) * 62, gy = redHQ.y + Math.sin(ang) * 62;
      if (Math.hypot(gx - en.x, gy - en.y) > 5) {{
        en.angle = Math.atan2(gy - en.y, gx - en.x); en.x += Math.cos(en.angle) * en.spd; en.y += Math.sin(en.angle) * en.spd;
      }}
    }} else {{
      const gx = nearest ? nearest.x : blueHQ.x, gy = nearest ? nearest.y : blueHQ.y;
      en.angle = Math.atan2(gy - en.y, gx - en.x); en.x += Math.cos(en.angle) * en.spd; en.y += Math.sin(en.angle) * en.spd;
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
              fences.some(f => hitFenceBox(b.x, b.y, f, 4)) ||
              towers.some(t => !t.isEnemy && Math.hypot(b.x - t.x, b.y - t.y) <= t.r + 4) ||
              Math.hypot(b.x - blueHQ.x, b.y - blueHQ.y) <= blueHQ.r;
      }}
    }}

    if (hit) {{
      if (b.splash > 0) pushExplosion({{ x: b.x, y: b.y, r: b.splash, alpha: 0.85 }});
      if (b.team === "player") {{
        enemies.forEach(en => {{ if (Math.hypot(en.x - b.x, en.y - b.y) <= (b.splash || en.r + 8)) en.hp -= (b.ownerId === "RPG" && en.id === "Xe_Tang") ? b.dmg * 4 : b.dmg; }});
        enemyMiners.forEach(m => {{ if (Math.hypot(m.x - b.x, m.y - b.y) <= (b.splash || m.r + 8)) m.hp -= b.dmg; }});
        towers.forEach(t => {{
          if (t.isEnemy && Math.hypot(t.x - b.x, t.y - b.y) <= (b.splash || t.r + 6)) {{
            const mult = (b.ownerId === "RPG" || b.ownerId === "Xe_Tang" || b.ownerId === "Phao_Binh" || b.ownerId === "MLRS") ? 1.5 : 1.0;
            t.hp = Math.max(0, t.hp - b.dmg * mult);
          }}
        }});
        if (Math.hypot(redHQ.x - b.x, redHQ.y - b.y) <= (b.splash || redHQ.r + 6)) redHQ.hp = Math.max(0, redHQ.hp - b.dmg);
      }} else {{
        units.forEach(u => {{ if (Math.hypot(u.x - b.x, u.y - b.y) <= u.r + 8) u.hp -= (u.id === "Xe_Tang" && b.ownerId === "Bo_Binh") ? 1 : b.dmg; }});
        fences.forEach(f => {{
          const hitF = b.splash > 0 ? Math.hypot(f.x - b.x, f.y - b.y) <= b.splash + 12 : hitFenceBox(b.x, b.y, f, 6);
          if (hitF) f.hp = Math.max(0, f.hp - b.dmg);
        }});
        towers.forEach(t => {{
          if (!t.isEnemy && Math.hypot(t.x - b.x, t.y - b.y) <= (b.splash || t.r + 6)) {{
            const mult = (b.ownerId === "Xe_Tang" || b.ownerId === "RPG" || b.ownerId === "MLRS") ? 1.5 : 1.0;
            t.hp = Math.max(0, t.hp - b.dmg * mult);
          }}
        }});
        if (Math.hypot(blueHQ.x - b.x, blueHQ.y - b.y) <= (b.splash || blueHQ.r + 6)) blueHQ.hp = Math.max(0, blueHQ.hp - b.dmg);
      }}
      bullets.splice(i, 1);
      continue;
    }}
    if (b.life <= 0 || b.x < 0 || b.x > canvas.width || b.y < 0 || b.y > canvas.height) bullets.splice(i, 1);
  }}

  const prevFenceLen = fences.length;
  fences = fences.filter(f => {{
    if (f.hp <= 0) {{
      pushExplosion({{ x: f.x, y: f.y, r: 24, alpha: 0.75 }});
      return false;
    }}
    return true;
  }});
  if (fences.length !== prevFenceLen) fogDirty = true;

  const prevUnitLen = units.length;
  units = units.filter(u => u.hp > 0);
  if (units.length !== prevUnitLen) fogDirty = true;

  const prevTowerLen = towers.length;
  towers = towers.filter(t => {{
    if (t.hp <= 0) {{
      pushExplosion({{ x: t.x, y: t.y, r: 44, alpha: 0.95 }});
      if (t.isEnemy) money += 60;
      return false;
    }}
    return true;
  }});
  if (towers.length !== prevTowerLen) fogDirty = true;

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

  hudTimer += dt;
  if (hudTimer >= 0.1) {{ hudTimer = 0; syncHudAndButtons(); }}

  if (redHQ.hp <= 0) endGame(true);
  else if (blueHQ.hp <= 0) endGame(false);
}}

function drawSymmetryAxis() {{
  ctx.beginPath();
  ctx.moveTo(canvas.width / 2, 0);
  ctx.lineTo(canvas.width / 2, canvas.height);
  ctx.strokeStyle = "rgba(148, 163, 184, 0.14)";
  ctx.lineWidth = 1.5;
  ctx.stroke();
}}

function drawGoldMines() {{
  goldMines.forEach(m => {{
    if (m.goldLeft <= 0) return;
    ctx.beginPath();
    ctx.arc(m.x, m.y, m.r, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(250, 204, 21, 0.2)";
    ctx.fill();
    ctx.strokeStyle = "#FACC15";
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.beginPath();
    ctx.arc(m.x, m.y, 8, 0, Math.PI * 2);
    ctx.fillStyle = "#EAB308";
    ctx.fill();

    ctx.font = "bold 10px system-ui, sans-serif";
    ctx.textAlign = "center";
    ctx.fillStyle = "#FDE047";
    ctx.fillText(`$${{m.goldLeft}}`, m.x, m.y - m.r - 5);
  }});
}}

function drawHideSpots() {{
  hideSpots.forEach(h => {{
    ctx.beginPath();
    ctx.arc(h.x, h.y, h.r, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(22, 101, 52, 0.34)";
    ctx.fill();
    ctx.strokeStyle = "rgba(74, 222, 128, 0.45)";
    ctx.lineWidth = 1.5;
    ctx.stroke();

    ctx.font = "10px system-ui, sans-serif";
    ctx.textAlign = "center";
    ctx.fillStyle = "rgba(187, 247, 208, 0.85)";
    ctx.fillText("Ẩn nấp", h.x, h.y + 3);
  }});
}}

function drawFences() {{
  pendingFences.forEach(p => {{
    ctx.save();
    ctx.strokeStyle = "rgba(56, 189, 248, 0.85)";
    ctx.fillStyle = "rgba(56, 189, 248, 0.16)";
    ctx.lineWidth = 2;
    ctx.setLineDash([4, 3]);
    ctx.fillRect(p.x - p.halfW, p.y - p.halfH, p.halfW * 2, p.halfH * 2);
    ctx.strokeRect(p.x - p.halfW, p.y - p.halfH, p.halfW * 2, p.halfH * 2);
    ctx.setLineDash([]);
    ctx.font = "bold 10px system-ui, sans-serif";
    ctx.textAlign = "center";
    ctx.fillStyle = "#BAE6FD";
    ctx.fillText(`${{Math.round(p.progress)}}%`, p.x, p.y - p.halfH - 5);
    ctx.restore();
  }});

  fences.forEach(f => {{
    if (hoveredUnit === f) {{
      ctx.strokeStyle = "#FDE047";
      ctx.lineWidth = 2;
      ctx.strokeRect(f.x - f.halfW - 3, f.y - f.halfH - 3, (f.halfW + 3) * 2, (f.halfH + 3) * 2);
    }}
    ctx.fillStyle = "#334155";
    ctx.strokeStyle = "#94A3B8";
    ctx.lineWidth = 2;
    ctx.fillRect(f.x - f.halfW, f.y - f.halfH, f.halfW * 2, f.halfH * 2);
    ctx.strokeRect(f.x - f.halfW, f.y - f.halfH, f.halfW * 2, f.halfH * 2);

    ctx.strokeStyle = "#38BDF8";
    ctx.lineWidth = 2;
    if (f.orientation === "horizontal") {{
      for (let px = -f.halfW + 6; px <= f.halfW - 6; px += 8) {{
        ctx.beginPath();
        ctx.moveTo(f.x + px, f.y - f.halfH + 2);
        ctx.lineTo(f.x + px, f.y + f.halfH - 2);
        ctx.stroke();
      }}
    }} else {{
      for (let py = -f.halfH + 6; py <= f.halfH - 6; py += 8) {{
        ctx.beginPath();
        ctx.moveTo(f.x - f.halfW + 2, f.y + py);
        ctx.lineTo(f.x + f.halfW - 2, f.y + py);
        ctx.stroke();
      }}
    }}

    const w = f.orientation === "horizontal" ? 42 : 34;
    const pct = Math.max(0, f.hp / f.maxHp);
    ctx.fillStyle = "rgba(0,0,0,0.75)";
    ctx.fillRect(f.x - w / 2, f.y - f.halfH - 7, w, 4);
    ctx.fillStyle = "#38BDF8";
    ctx.fillRect(f.x - w / 2, f.y - f.halfH - 7, w * pct, 4);
  }});

  if (placingFence && mousePos.x >= 0 && mousePos.y >= 0 && !isPointInMinimap(mousePos.x, mousePos.y)) {{
    const dims = getFenceDims(fenceOrientation);
    ctx.save();
    ctx.fillStyle = "rgba(56, 189, 248, 0.25)";
    ctx.strokeStyle = "#38BDF8";
    ctx.lineWidth = 2;
    ctx.setLineDash([5, 4]);
    ctx.fillRect(mousePos.x - dims.halfW, mousePos.y - dims.halfH, dims.halfW * 2, dims.halfH * 2);
    ctx.strokeRect(mousePos.x - dims.halfW, mousePos.y - dims.halfH, dims.halfW * 2, dims.halfH * 2);
    ctx.restore();
  }}
}}

function drawTowers() {{
  towers.forEach(t => {{
    if (t.isEnemy && !isRevealedToPlayer(t.x, t.y)) return;
    const isBlue = !t.isEnemy;

    if (hoveredUnit === t) {{
      ctx.beginPath(); ctx.arc(t.x, t.y, t.r + 7, 0, Math.PI * 2);
      ctx.strokeStyle = "#FDE047"; ctx.lineWidth = 2; ctx.stroke();
    }}

    ctx.beginPath(); ctx.arc(t.x, t.y, t.r, 0, Math.PI * 2);
    ctx.fillStyle = isBlue ? "#1E3A8A" : "#7F1D1D";
    ctx.fill();
    ctx.strokeStyle = isBlue ? "#60A5FA" : "#F87171";
    ctx.lineWidth = 2.5;
    ctx.stroke();

    ctx.save();
    ctx.translate(t.x, t.y);
    ctx.rotate(t.angle);
    ctx.fillStyle = "#0F172A";
    ctx.fillRect(0, -3, t.r + 7, 6);
    ctx.restore();

    const w = 44, pct = Math.max(0, t.hp / t.maxHp);
    ctx.fillStyle = "rgba(0,0,0,0.75)";
    ctx.fillRect(t.x - w / 2, t.y - t.r - 11, w, 5);
    ctx.fillStyle = isBlue ? "#38BDF8" : "#EF4444";
    ctx.fillRect(t.x - w / 2, t.y - t.r - 11, w * pct, 5);
  }});
}}

function drawHQ(hq) {{
  const isBlue = !hq.isEnemy;
  if (hoveredUnit === hq) {{
    ctx.beginPath(); ctx.arc(hq.x, hq.y, hq.r + 7, 0, Math.PI * 2);
    ctx.strokeStyle = "#FDE047"; ctx.lineWidth = 2; ctx.stroke();
  }}

  ctx.fillStyle = isBlue ? "#1D4ED8" : "#B91C1C";
  ctx.strokeStyle = isBlue ? "#60A5FA" : "#F87171";
  ctx.lineWidth = 3;
  ctx.fillRect(hq.x - hq.r * 0.78, hq.y - hq.r * 0.78, hq.r * 1.56, hq.r * 1.56);
  ctx.strokeRect(hq.x - hq.r * 0.78, hq.y - hq.r * 0.78, hq.r * 1.56, hq.r * 1.56);

  ctx.font = "bold 11px system-ui, sans-serif";
  ctx.textAlign = "center";
  ctx.fillStyle = "#F8FAFC";
  ctx.fillText(isBlue ? "NHÀ CHÍNH TA" : "NHÀ CHÍNH ĐỊCH", hq.x, hq.y - hq.r - 14);

  const w = 68, pct = Math.max(0, hq.hp / hq.maxHp);
  ctx.fillStyle = "rgba(0,0,0,0.75)";
  ctx.fillRect(hq.x - w / 2, hq.y - hq.r - 10, w, 6);
  ctx.fillStyle = isBlue ? "#38BDF8" : "#EF4444";
  ctx.fillRect(hq.x - w / 2, hq.y - hq.r - 10, w * pct, 6);
}}

function drawStrongholds() {{
  strongholds.forEach(cp => {{
    let ringColor = "rgba(148, 163, 184, 0.5)";
    let fillColor = "rgba(148, 163, 184, 0.08)";
    if (cp.owner === "player") {{ ringColor = "#38BDF8"; fillColor = "rgba(56, 189, 248, 0.14)"; }}
    else if (cp.owner === "enemy") {{ ringColor = "#EF4444"; fillColor = "rgba(239, 68, 68, 0.14)"; }}

    ctx.beginPath(); ctx.arc(cp.x, cp.y, cp.r, 0, Math.PI * 2);
    ctx.fillStyle = fillColor; ctx.fill();
    ctx.strokeStyle = ringColor; ctx.lineWidth = 2; ctx.stroke();

    ctx.font = "bold 11px system-ui, sans-serif";
    ctx.textAlign = "center";
    ctx.fillStyle = cp.id === "CP_MID" ? "#FEF08A" : "#E2E8F0";
    ctx.fillText(cp.name, cp.x, cp.y - cp.r - 8);

    const barW = 46, barH = 4;
    ctx.fillStyle = "rgba(15, 23, 42, 0.85)";
    ctx.fillRect(cp.x - barW / 2, cp.y + 16, barW, barH);
    if (cp.progress > 0) {{
      ctx.fillStyle = "#38BDF8";
      ctx.fillRect(cp.x - barW / 2, cp.y + 16, barW * (cp.progress / 100), barH);
    }} else if (cp.progress < 0) {{
      ctx.fillStyle = "#EF4444";
      ctx.fillRect(cp.x - barW / 2, cp.y + 16, barW * (Math.abs(cp.progress) / 100), barH);
    }}
  }});
}}

function drawUnit(u, isEnemy) {{
  ctx.save();
  ctx.translate(u.x, u.y);
  if (u.hidden) ctx.globalAlpha = 0.42;

  if (hoveredUnit === u) {{
    ctx.beginPath(); ctx.arc(0, 0, u.r + 8, 0, Math.PI * 2);
    ctx.strokeStyle = isEnemy ? "#FCA5A5" : "#BAE6FD"; ctx.lineWidth = 2; ctx.stroke();
  }}
  if (!isEnemy && u.selected) {{
    ctx.beginPath(); ctx.arc(0, 0, u.r + 6, 0, Math.PI * 2);
    ctx.strokeStyle = u.stance === "defend" ? "#38BDF8" : "#60A5FA"; ctx.lineWidth = 2; ctx.stroke();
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
    ctx.beginPath(); ctx.arc(u.x, u.y - u.r - 15, 3.5, 0, Math.PI * 2);
    ctx.fillStyle = "#FACC15"; ctx.fill();
  }} else if (!isEnemy && u.stance === "defend") {{
    ctx.beginPath(); ctx.arc(u.x, u.y - u.r - 15, 2.5, 0, Math.PI * 2);
    ctx.fillStyle = "#38BDF8"; ctx.fill();
  }}

  const w = u.r * 2.2, pct = Math.max(0, u.hp / u.maxHp);
  ctx.fillStyle = "rgba(0,0,0,0.6)"; ctx.fillRect(u.x - w/2, u.y - u.r - 10, w, 4);
  ctx.fillStyle = isEnemy ? "#EF4444" : "#38BDF8"; ctx.fillRect(u.x - w/2, u.y - u.r - 10, w * pct, 4);
}}

function buildFogSignature() {{
  const cpSig = strongholds.map(cp => cp.owner).join(",");
  const towerSig = towers.filter(t => !t.isEnemy).map(t => t.id).join(",");
  const fenceSig = fences.map(f => `${{Math.round(f.x)}}_${{Math.round(f.y)}}`).join(",");
  const unitSig = units.map(u => `${{Math.round(u.x / 6)}}_${{Math.round(u.y / 6)}}_${{u.vision}}`).join("|");
  return `${{cpSig}}#${{towerSig}}#${{fenceSig}}#${{unitSig}}`;
}}

function drawFogOfWar() {{
  const sig = buildFogSignature();
  if (fogDirty || sig !== lastFogSignature) {{
    lastFogSignature = sig;
    fogDirty = false;

    fogCtx.globalCompositeOperation = "source-over";
    fogCtx.clearRect(0, 0, fogCanvas.width, fogCanvas.height);
    fogCtx.fillStyle = "rgba(9, 14, 22, 0.7)";
    fogCtx.fillRect(0, 0, fogCanvas.width, fogCanvas.height);

    fogCtx.globalCompositeOperation = "destination-out";
    fogCtx.fillStyle = "#000";

    function revealCircle(x, y, r) {{
      fogCtx.beginPath();
      fogCtx.arc(x, y, r, 0, Math.PI * 2);
      fogCtx.fill();
    }}

    revealCircle(blueHQ.x, blueHQ.y, blueHQ.vision);
    towers.forEach(t => {{ if (!t.isEnemy) revealCircle(t.x, t.y, t.rng + 35); }});
    strongholds.forEach(cp => {{ if (cp.owner === "player") revealCircle(cp.x, cp.y, cp.r + 105); }});
    fences.forEach(f => revealCircle(f.x, f.y, 130));
    units.forEach(u => revealCircle(u.x, u.y, u.vision));
  }}

  ctx.drawImage(fogCanvas, 0, 0);
}}

function drawMinimap() {{
  const r = getMinimapRect();
  const sx = r.w / canvas.width;
  const sy = r.h / canvas.height;

  ctx.save();
  ctx.fillStyle = "#162129";
  ctx.fillRect(r.x, r.y, r.w, r.h);

  // Vẽ sương mù thu nhỏ
  miniFogCtx.globalCompositeOperation = "source-over";
  miniFogCtx.clearRect(0, 0, miniFogCanvas.width, miniFogCanvas.height);
  miniFogCtx.fillStyle = "rgba(7, 11, 18, 0.72)";
  miniFogCtx.fillRect(0, 0, miniFogCanvas.width, miniFogCanvas.height);

  miniFogCtx.globalCompositeOperation = "destination-out";
  miniFogCtx.fillStyle = "#000";
  function revealMini(x, y, rad) {{
    miniFogCtx.beginPath();
    miniFogCtx.arc(x * sx, y * sy, Math.max(4, rad * sx), 0, Math.PI * 2);
    miniFogCtx.fill();
  }}
  revealMini(blueHQ.x, blueHQ.y, blueHQ.vision);
  towers.forEach(t => {{ if (!t.isEnemy) revealMini(t.x, t.y, t.rng + 35); }});
  strongholds.forEach(cp => {{ if (cp.owner === "player") revealMini(cp.x, cp.y, cp.r + 105); }});
  fences.forEach(f => revealMini(f.x, f.y, 130));
  units.forEach(u => revealMini(u.x, u.y, u.vision));
  ctx.drawImage(miniFogCanvas, r.x, r.y);

  // Cứ điểm & Mỏ vàng
  strongholds.forEach(cp => {{
    ctx.beginPath();
    ctx.arc(r.x + cp.x * sx, r.y + cp.y * sy, Math.max(3, cp.r * sx * 0.6), 0, Math.PI * 2);
    ctx.strokeStyle = cp.owner === "player" ? "#38BDF8" : (cp.owner === "enemy" ? "#EF4444" : "rgba(148,163,184,0.5)");
    ctx.lineWidth = 1.2;
    ctx.stroke();
  }});

  goldMines.forEach(m => {{
    if (m.goldLeft <= 0) return;
    ctx.fillStyle = "#FACC15";
    ctx.fillRect(r.x + m.x * sx - 1.5, r.y + m.y * sy - 1.5, 3, 3);
  }});

  // Hàng rào
  fences.forEach(f => {{
    ctx.fillStyle = "#94A3B8";
    ctx.fillRect(r.x + f.x * sx - 1.5, r.y + f.y * sy - 2.5, 3, 5);
  }});

  // Nhà chính & Trụ thủ
  ctx.fillStyle = "#3B82F6";
  ctx.fillRect(r.x + blueHQ.x * sx - 4, r.y + blueHQ.y * sy - 4, 8, 8);

  if (isRevealedToPlayer(redHQ.x, redHQ.y)) {{
    ctx.fillStyle = "#EF4444";
    ctx.fillRect(r.x + redHQ.x * sx - 4, r.y + redHQ.y * sy - 4, 8, 8);
  }}

  towers.forEach(t => {{
    if (t.isEnemy && !isRevealedToPlayer(t.x, t.y)) return;
    ctx.fillStyle = t.isEnemy ? "#F87171" : "#60A5FA";
    ctx.beginPath();
    ctx.arc(r.x + t.x * sx, r.y + t.y * sy, 2.5, 0, Math.PI * 2);
    ctx.fill();
  }});

  // Quân địch lộ diện
  enemies.forEach(en => {{
    if (!isEnemyVisibleToPlayer(en)) return;
    ctx.fillStyle = "#EF4444";
    ctx.beginPath();
    ctx.arc(r.x + en.x * sx, r.y + en.y * sy, 2.3, 0, Math.PI * 2);
    ctx.fill();
  }});

  // Quân ta
  units.forEach(u => {{
    ctx.fillStyle = u.selected ? "#FDE047" : "#38BDF8";
    ctx.beginPath();
    ctx.arc(r.x + u.x * sx, r.y + u.y * sy, u.selected ? 3 : 2.3, 0, Math.PI * 2);
    ctx.fill();
  }});

  // Khung viền Minimap
  ctx.strokeStyle = "#38BDF8";
  ctx.lineWidth = 1.5;
  ctx.strokeRect(r.x, r.y, r.w, r.h);

  ctx.font = "bold 9px system-ui, sans-serif";
  ctx.textAlign = "left";
  ctx.fillStyle = "#BAE6FD";
  ctx.fillText("BẢN ĐỒ NHỎ", r.x + 5, r.y + 11);

  ctx.restore();
}}

function drawHoverTooltip() {{
  if (!hoveredUnit) return;
  const u = hoveredUnit;
  let titleText = u.name, hpText = "", extraText = "";

  if (u.goldLeft !== undefined) {{
    hpText = `Trữ lượng: $${{u.goldLeft}} / $${{u.maxGold}}`;
    extraText = "Bấm chuột phải Thợ Mỏ vào đây để chỉ định đào";
  }} else {{
    hpText = `Máu: ${{Math.ceil(u.hp)}} / ${{u.maxHp}}`;
    if (u.isFence) extraText = `${{u.name}} • Chắn đường & chịu đòn`;
    else if (u.isTower) extraText = u.isEnemy ? "Trụ Thủ Địch • Phá hủy (+$60)" : "Trụ Thủ Phe Xanh";
    else if (u.isMiner) extraText = u.carryGold > 0 ? `Thợ Mỏ Địch • Chở $${{u.carryGold}} vàng` : "Thợ Mỏ Địch";
    else if (u.isEnemy) extraText = u.guardingHq ? "Phe Địch • Thủ Nhà Chính" : "Phe Địch";
    else extraText = u.id === "Tho_Mo" ? (u.buildTarget ? "Đang dựng Hàng Rào" : (u.carryGold > 0 ? `Chở $${{u.carryGold}} vàng` : "Khai thác vàng")) : (u.stance === "defend" ? "Phòng Thủ" : "Tấn Công");
    if (u.hidden) extraText += " • Ẩn nấp";
    if (u.id === "HQ_BLUE" || u.id === "HQ_RED") extraText = "Công trình trọng yếu";
  }}

  const boxW = 220, boxH = 52;
  let bx = Math.max(8, Math.min(canvas.width - boxW - 8, u.x - boxW / 2));
  let by = u.y - (u.isFence ? u.halfH : u.r) - boxH - 14;
  if (by < 8) by = u.y + (u.isFence ? u.halfH : u.r) + 14;

  ctx.fillStyle = "rgba(15, 23, 42, 0.94)";
  ctx.strokeStyle = "#38BDF8";
  ctx.lineWidth = 1.5;
  ctx.fillRect(bx, by, boxW, boxH);
  ctx.strokeRect(bx, by, boxW, boxH);

  ctx.font = "bold 12px system-ui, sans-serif";
  ctx.textAlign = "left";
  ctx.fillStyle = "#93C5FD";
  ctx.fillText(titleText, bx + 10, by + 15);

  ctx.font = "11px system-ui, sans-serif";
  ctx.fillStyle = "#F8FAFC";
  ctx.fillText(hpText, bx + 10, by + 30);
  ctx.fillStyle = "#FACC15";
  ctx.fillText(extraText, bx + 10, by + 44);
}}

function render() {{
  ctx.fillStyle = "#222e36";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  drawSymmetryAxis();
  drawHideSpots();
  drawGoldMines();
  drawStrongholds();
  drawFences();
  drawTowers();
  drawHQ(blueHQ);
  drawHQ(redHQ);

  units.forEach(u => {{
    if (u.selected && u.targetX !== null) {{
      ctx.beginPath(); ctx.arc(u.targetX, u.targetY, 4, 0, Math.PI * 2);
      ctx.fillStyle = "#60A5FA"; ctx.fill();
    }}
    drawUnit(u, false);
  }});

  enemies.forEach(en => {{ if (isEnemyVisibleToPlayer(en)) drawUnit(en, true); }});
  enemyMiners.forEach(m => {{ if (isEnemyVisibleToPlayer(m)) drawUnit(m, true); }});

  bullets.forEach(b => {{
    if (b.team === "enemy" && !isRevealedToPlayer(b.x, b.y)) return;
    if (b.fastTracer) {{
      ctx.strokeStyle = "#7DD3FC";
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(b.x, b.y);
      ctx.lineTo(b.x - Math.cos(b.angle) * 20, b.y - Math.sin(b.angle) * 20);
      ctx.stroke();
    }} else {{
      ctx.beginPath(); ctx.arc(b.x, b.y, b.splash > 0 ? 4.5 : 3, 0, Math.PI * 2);
      ctx.fillStyle = b.team === "player" ? "#60A5FA" : "#F87171"; ctx.fill();
    }}
  }});

  explosions.forEach(ex => {{
    ctx.beginPath(); ctx.arc(ex.x, ex.y, ex.r * (1.2 - ex.alpha * 0.2), 0, Math.PI * 2);
    ctx.strokeStyle = `rgba(147, 197, 253, ${{ex.alpha}})`; ctx.lineWidth = 2; ctx.stroke();
  }});

  drawFogOfWar();
  drawMinimap();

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
  update(dt);
  render();
  requestAnimationFrame(loop);
}}
resetGame();
requestAnimationFrame(loop);
</script>
</body>
</html>
"""

components.html(html_game, height=905, scrolling=False)
