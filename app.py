import json
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Chiến Tranh Hiện Đại RTS - Chiến Dịch 10 Màn",
    page_icon="⚔️",
    layout="wide",
)

MAX_POP = 50
MAX_ENEMY_POP = 50
MAX_UPGRADE_LV = 5
CENTER_CP_INCOME_PER_SEC = 12
PREP_DURATION = 15.0

UNIT_CONFIG = [
    {
        "key": "1", "id": "Tho_Mo", "name": "Thợ Mỏ", "cost": 60, "pop": 1, "cd": 1.2,
        "hp": 70, "spd": 2.9, "rng": 0, "vision": 165, "dmg": 0, "rate": 99, "r": 11,
        "color": "#0284C7", "accent": "#FACC15", "canHide": True,
    },
    {
        "key": "2", "id": "Bo_Binh", "name": "Bộ Binh", "cost": 50, "pop": 1, "cd": 1.0,
        "hp": 100, "spd": 3.1, "rng": 125, "vision": 175, "dmg": 15, "rate": 0.6, "r": 11,
        "color": "#2B6CB0", "accent": "#63B3ED", "canHide": True,
    },
    {
        "key": "3", "id": "UAV", "name": "UAV Trinh Sát", "cost": 70, "pop": 1, "cd": 1.5,
        "hp": 50, "spd": 5.6, "rng": 0, "vision": 300, "dmg": 0, "rate": 99, "r": 12,
        "color": "#1A365D", "accent": "#00E5FF", "canHide": False,
    },
    {
        "key": "4", "id": "RPG", "name": "Chống Tăng", "cost": 80, "pop": 1, "cd": 2.0,
        "hp": 85, "spd": 2.7, "rng": 165, "vision": 185, "dmg": 25, "rate": 2.4, "r": 11,
        "color": "#2C5282", "accent": "#4299E1", "canHide": True,
    },
    {
        "key": "5", "id": "Ban_Tia", "name": "Bắn Tỉa", "cost": 100, "pop": 2, "cd": 2.5,
        "hp": 60, "spd": 2.8, "rng": 265, "vision": 235, "dmg": 75, "rate": 2.8, "r": 11,
        "color": "#2B6CB0", "accent": "#90CDF4", "canHide": True,
    },
    {
        "key": "6", "id": "Phao_Binh", "name": "Pháo Binh", "cost": 150, "pop": 2, "cd": 2.6,
        "hp": 115, "spd": 2.35, "rng": 295, "vision": 220, "dmg": 40, "rate": 1.45, "r": 14,
        "color": "#1E40AF", "accent": "#7DD3FC", "canHide": False,
    },
    {
        "key": "7", "id": "Xe_Tang", "name": "Xe Tăng", "cost": 200, "pop": 4, "cd": 4.0,
        "hp": 400, "spd": 2.0, "rng": 195, "vision": 190, "dmg": 60, "rate": 2.1, "r": 19,
        "color": "#1D4ED8", "accent": "#60A5FA", "canHide": False,
    },
    {
        "key": "8", "id": "MLRS", "name": "Pháo MLRS", "cost": 250, "pop": 5, "cd": 5.0,
        "hp": 140, "spd": 1.85, "rng": 355, "vision": 170, "dmg": 35, "rate": 4.5, "r": 17,
        "color": "#1E3A8A", "accent": "#38BDF8", "canHide": False,
    },
]

CAMPAIGN_STAGES = [
    {
        "stage": 1, "kind": "Hướng Dẫn", "name": "Màn 1: Huấn Luyện & Triển Khai",
        "subtitle": "Thực hành gọi quân, dựng hàng rào, chiếm cứ điểm và phá hủy Nhà Chính địch.",
        "faction_name": "Quân Tập Trận", "faction_color": "#E11D48", "faction_dark": "#4C0519", "faction_light": "#FDA4AF",
        "enemy_gold": 150, "enemy_hq_hp": 1100, "tower_count": 1, "spawn_interval": 5.0, "max_enemies": 14, "max_enemy_tanks": 0,
        "enemy_hp_mult": 0.75, "enemy_dmg_mult": 0.70, "enemy_heavy_dmg_mult": 0.65, "enemy_spd_mult": 1.25,
        "batch_min": 1, "batch_max": 2, "heavy_chance": 0.0, "tech_key": "dmg", "tech_name": "Kỹ Thuật Sát Thương",
        "tech_desc": "+1 cấp Sát Thương (+20% sát thương cho mọi binh chủng có vũ khí).",
    },
    {
        "stage": 2, "kind": "Màn Chính", "name": "Màn 2: Cửa Ngõ Biên Giới",
        "subtitle": "Màn chính 1/3 — Đẩy lùi đội hình mở màn và kiểm soát tuyến giữa.",
        "faction_name": "Quân Biên Giới", "faction_color": "#DC2626", "faction_dark": "#450A0A", "faction_light": "#FCA5A5",
        "enemy_gold": 220, "enemy_hq_hp": 1650, "tower_count": 2, "spawn_interval": 4.5, "max_enemies": 18, "max_enemy_tanks": 1,
        "enemy_hp_mult": 0.85, "enemy_dmg_mult": 0.80, "enemy_heavy_dmg_mult": 0.72, "enemy_spd_mult": 1.38,
        "batch_min": 1, "batch_max": 2, "heavy_chance": 0.08, "tech_key": "hp", "tech_name": "Kỹ Thuật Giáp Máu",
        "tech_desc": "+1 cấp Giáp Máu (+25% máu tối đa cho toàn bộ binh chủng).",
    },
    {
        "stage": 3, "kind": "Màn Chính", "name": "Màn 3: Thung Lũng Mỏ Vàng",
        "subtitle": "Màn chính 2/3 — Bảo vệ nguồn tài nguyên và tổ chức phản công.",
        "faction_name": "Quân Khai Thác Đỏ", "faction_color": "#EA580C", "faction_dark": "#431407", "faction_light": "#FDBA74",
        "enemy_gold": 280, "enemy_hq_hp": 1950, "tower_count": 2, "spawn_interval": 4.0, "max_enemies": 22, "max_enemy_tanks": 1,
        "enemy_hp_mult": 0.92, "enemy_dmg_mult": 0.85, "enemy_heavy_dmg_mult": 0.76, "enemy_spd_mult": 1.45,
        "batch_min": 1, "batch_max": 3, "heavy_chance": 0.12, "tech_key": "mine", "tech_name": "Kỹ Thuật Đào Vàng",
        "tech_desc": "+1 cấp Đào Vàng (+30 vàng mỗi chuyến Thợ Mỏ khai thác).",
    },
    {
        "stage": 4, "kind": "Màn Chính", "name": "Màn 4: Hành Lang Pháo Kích",
        "subtitle": "Màn chính 3/3 — Vượt qua hỏa lực tầm xa và phá hủy Nhà Chính Địch.",
        "faction_name": "Quân Pháo Binh Đỏ", "faction_color": "#DB2777", "faction_dark": "#500724", "faction_light": "#F9A8D4",
        "enemy_gold": 340, "enemy_hq_hp": 2200, "tower_count": 2, "spawn_interval": 3.7, "max_enemies": 25, "max_enemy_tanks": 2,
        "enemy_hp_mult": 0.98, "enemy_dmg_mult": 0.88, "enemy_heavy_dmg_mult": 0.80, "enemy_spd_mult": 1.50,
        "batch_min": 2, "batch_max": 3, "heavy_chance": 0.16, "tech_key": "vision", "tech_name": "Kỹ Thuật Tầm Nhìn",
        "tech_desc": "+1 cấp Tầm Nhìn (+45 tầm nhìn xuyên sương mù chiến tranh).",
    },
    {
        "stage": 5, "kind": "Quân Đội Khác", "name": "Màn 5: Quân Đoàn Sa Mạc Vàng",
        "subtitle": "Đối đầu Quân Sa Mạc (màu Vàng Cát) — Cơ động nhanh nhưng giáp nhẹ.",
        "faction_name": "Quân Sa Mạc", "faction_color": "#EAB308", "faction_dark": "#422006", "faction_light": "#FEF08A",
        "enemy_gold": 320, "enemy_hq_hp": 2000, "tower_count": 2, "spawn_interval": 3.8, "max_enemies": 24, "max_enemy_tanks": 1,
        "enemy_hp_mult": 0.90, "enemy_dmg_mult": 0.88, "enemy_heavy_dmg_mult": 0.78, "enemy_spd_mult": 1.62,
        "batch_min": 2, "batch_max": 3, "heavy_chance": 0.12, "tech_key": "dmg", "tech_name": "Kỹ Thuật Sát Thương",
        "tech_desc": "+1 cấp Sát Thương (+20% sát thương cho mọi binh chủng có vũ khí).",
    },
    {
        "stage": 6, "kind": "Quân Đội Khác", "name": "Màn 6: Quân Đoàn Rừng Xanh",
        "subtitle": "Đối đầu Quân Rừng Xanh (màu Xanh Lá) — Ưa thích di chuyển quanh vùng ẩn nấp.",
        "faction_name": "Quân Rừng Xanh", "faction_color": "#22C55E", "faction_dark": "#052E16", "faction_light": "#86EFAC",
        "enemy_gold": 350, "enemy_hq_hp": 2150, "tower_count": 2, "spawn_interval": 3.6, "max_enemies": 26, "max_enemy_tanks": 2,
        "enemy_hp_mult": 0.95, "enemy_dmg_mult": 0.90, "enemy_heavy_dmg_mult": 0.80, "enemy_spd_mult": 1.55,
        "batch_min": 2, "batch_max": 3, "heavy_chance": 0.15, "tech_key": "hp", "tech_name": "Kỹ Thuật Giáp Máu",
        "tech_desc": "+1 cấp Giáp Máu (+25% máu tối đa cho toàn bộ binh chủng).",
    },
    {
        "stage": 7, "kind": "Quân Đội Khác", "name": "Màn 7: Quân Đoàn Băng Ngọc",
        "subtitle": "Đối đầu Quân Băng Ngọc (màu Xanh Ngọc) — Dàn quân phòng thủ đều tay.",
        "faction_name": "Quân Băng Ngọc", "faction_color": "#06B6D4", "faction_dark": "#083344", "faction_light": "#67E8F9",
        "enemy_gold": 380, "enemy_hq_hp": 2300, "tower_count": 2, "spawn_interval": 3.5, "max_enemies": 27, "max_enemy_tanks": 2,
        "enemy_hp_mult": 1.00, "enemy_dmg_mult": 0.88, "enemy_heavy_dmg_mult": 0.80, "enemy_spd_mult": 1.48,
        "batch_min": 2, "batch_max": 3, "heavy_chance": 0.16, "tech_key": "mine", "tech_name": "Kỹ Thuật Đào Vàng",
        "tech_desc": "+1 cấp Đào Vàng (+30 vàng mỗi chuyến Thợ Mỏ khai thác).",
    },
    {
        "stage": 8, "kind": "Quân Đội Khác", "name": "Màn 8: Quân Đoàn Hỏa Cam",
        "subtitle": "Đối đầu Quân Hỏa Cam (màu Cam Lửa) — Có pháo & chống tăng nhưng dễ bị áp đảo.",
        "faction_name": "Quân Hỏa Cam", "faction_color": "#F97316", "faction_dark": "#431407", "faction_light": "#FDBA74",
        "enemy_gold": 400, "enemy_hq_hp": 2400, "tower_count": 3, "spawn_interval": 3.4, "max_enemies": 28, "max_enemy_tanks": 2,
        "enemy_hp_mult": 0.98, "enemy_dmg_mult": 0.95, "enemy_heavy_dmg_mult": 0.82, "enemy_spd_mult": 1.52,
        "batch_min": 2, "batch_max": 3, "heavy_chance": 0.18, "tech_key": "vision", "tech_name": "Kỹ Thuật Tầm Nhìn",
        "tech_desc": "+1 cấp Tầm Nhìn (+45 tầm nhìn xuyên sương mù chiến tranh).",
    },
    {
        "stage": 9, "kind": "Quân Đội Khác", "name": "Màn 9: Quân Đoàn Tím Than",
        "subtitle": "Đối đầu Quân Tím Than (màu Tím) — Đội hình hỗn hợp binh chủng cân bằng.",
        "faction_name": "Quân Tím Than", "faction_color": "#A855F7", "faction_dark": "#3B0764", "faction_light": "#D8B4FE",
        "enemy_gold": 430, "enemy_hq_hp": 2500, "tower_count": 3, "spawn_interval": 3.2, "max_enemies": 30, "max_enemy_tanks": 2,
        "enemy_hp_mult": 1.05, "enemy_dmg_mult": 0.94, "enemy_heavy_dmg_mult": 0.84, "enemy_spd_mult": 1.56,
        "batch_min": 2, "batch_max": 3, "heavy_chance": 0.20, "tech_key": "dmg", "tech_name": "Kỹ Thuật Sát Thương",
        "tech_desc": "+1 cấp Sát Thương (+20% sát thương cho mọi binh chủng có vũ khí).",
    },
    {
        "stage": 10, "kind": "Quân Đội Khác", "name": "Màn 10: Liên Quân Đỏ Thẫm",
        "subtitle": "Đối đầu Liên Quân Đỏ Thẫm — Chọn 1 đồng minh từ Màn 5–9 để cùng công phá.",
        "faction_name": "Liên Quân Đỏ Thẫm", "faction_color": "#EF4444", "faction_dark": "#450A0A", "faction_light": "#FCA5A5",
        "enemy_gold": 520, "enemy_hq_hp": 2950, "tower_count": 3, "spawn_interval": 2.9, "max_enemies": 34, "max_enemy_tanks": 3,
        "enemy_hp_mult": 1.12, "enemy_dmg_mult": 0.98, "enemy_heavy_dmg_mult": 0.86, "enemy_spd_mult": 1.62,
        "batch_min": 2, "batch_max": 4, "heavy_chance": 0.24, "tech_key": "hp", "tech_name": "Kỹ Thuật Giáp Máu",
        "tech_desc": "+1 cấp Giáp Máu (+25% máu tối đa cho toàn bộ binh chủng).",
    },
]

ALLIED_FACTIONS = [s for s in CAMPAIGN_STAGES if 5 <= s["stage"] <= 9]

if "unlocked_stage" not in st.session_state:
    st.session_state.unlocked_stage = 1
if "selected_stage" not in st.session_state:
    st.session_state.selected_stage = 1
if "campaign_tech_levels" not in st.session_state:
    st.session_state.campaign_tech_levels = {"dmg": 0, "hp": 0, "mine": 0, "vision": 0}
if "cleared_stages" not in st.session_state:
    st.session_state.cleared_stages = []
if "stage10_ally" not in st.session_state:
    st.session_state.stage10_ally = 5

stage_options = [s["stage"] for s in CAMPAIGN_STAGES]
stage_labels = {
    s["stage"]: (
        f"Màn {s['stage']} [{s['kind']}] — {s['name'].split(': ', 1)[1]}"
        + (" (Đã mở)" if s["stage"] <= st.session_state.unlocked_stage else " (Khóa)")
    )
    for s in CAMPAIGN_STAGES
}

with st.sidebar:
    st.title("🗺️ Chiến Dịch 10 Màn")
    st.caption("1 Hướng Dẫn • 3 Màn Chính • 6 Màn Quân Khác Màu")

    chosen_stage = st.selectbox(
        "Chọn màn chơi:",
        options=stage_options,
        index=stage_options.index(st.session_state.selected_stage),
        format_func=lambda x: stage_labels[x],
    )

    if chosen_stage > st.session_state.unlocked_stage:
        st.warning(f"Màn {chosen_stage} chưa mở khóa. Hãy thắng Màn {st.session_state.unlocked_stage} trước!")
        active_stage_num = st.session_state.unlocked_stage
    else:
        st.session_state.selected_stage = chosen_stage
        active_stage_num = chosen_stage

    stage_cfg = next(s for s in CAMPAIGN_STAGES if s["stage"] == active_stage_num)
    is_cleared = active_stage_num in st.session_state.cleared_stages

    ally_cfg = None
    if active_stage_num == 10:
        ally_map = {s["stage"]: s for s in ALLIED_FACTIONS}
        chosen_ally = st.selectbox(
            "🤝 Đồng minh Màn 10 (Màn 5–9):",
            options=[s["stage"] for s in ALLIED_FACTIONS],
            index=[s["stage"] for s in ALLIED_FACTIONS].index(st.session_state.stage10_ally),
            format_func=lambda stg: f"Màn {stg}: {ally_map[stg]['faction_name']}",
        )
        st.session_state.stage10_ally = chosen_ally
        ally_cfg = ally_map[chosen_ally]

    ally_line = f"\nĐồng minh: **{ally_cfg['faction_name']}**" if ally_cfg else ""
    st.info(
        f"**{stage_cfg['name']}**\n\n"
        f"Phe địch: **{stage_cfg['faction_name']}**{ally_line}\n\n"
        f"Thưởng: **{stage_cfg['tech_name']}** ({'Đã nhận' if is_cleared else 'Chưa nhận'})"
    )

    ctl = st.session_state.campaign_tech_levels
    st.caption(
        f"Kỹ thuật: ⚔️+{ctl['dmg']} • 🛡️+{ctl['hp']} • ⛏️+{ctl['mine']} • 🔭+{ctl['vision']}"
    )

    st.divider()
    if st.button("✅ Nhận kỹ thuật & Mở màn tiếp", use_container_width=True):
        if active_stage_num not in st.session_state.cleared_stages:
            st.session_state.cleared_stages.append(active_stage_num)
            tk = stage_cfg["tech_key"]
            st.session_state.campaign_tech_levels[tk] = st.session_state.campaign_tech_levels.get(tk, 0) + 1
        if active_stage_num < len(CAMPAIGN_STAGES) and st.session_state.unlocked_stage < active_stage_num + 1:
            st.session_state.unlocked_stage = active_stage_num + 1
            st.session_state.selected_stage = active_stage_num + 1
        st.rerun()

    if st.button("🔄 Đặt lại tiến trình", use_container_width=True):
        st.session_state.unlocked_stage = 1
        st.session_state.selected_stage = 1
        st.session_state.campaign_tech_levels = {"dmg": 0, "hp": 0, "mine": 0, "vision": 0}
        st.session_state.cleared_stages = []
        st.session_state.stage10_ally = 5
        st.rerun()

ally_badge = ""
if ally_cfg:
    ally_badge = (
        f" <span style='font-size:13px;padding:3px 9px;border-radius:6px;"
        f"background:{ally_cfg['faction_dark']};color:{ally_cfg['faction_light']};"
        f"border:1px solid {ally_cfg['faction_color']};'>🤝 {ally_cfg['faction_name']}</span>"
    )

st.markdown(
    f"### ⚔️ {stage_cfg['name']} "
    f"<span style='font-size:13px;padding:3px 9px;border-radius:6px;background:{stage_cfg['faction_dark']};color:{stage_cfg['faction_light']};border:1px solid {stage_cfg['faction_color']};'>"
    f"{stage_cfg['faction_name']}</span>{ally_badge}",
    unsafe_allow_html=True,
)

unit_json = json.dumps(UNIT_CONFIG)
stage_json = json.dumps(stage_cfg)
ally_json = json.dumps(ally_cfg)
tech_lv_json = json.dumps(st.session_state.campaign_tech_levels)

html_template = """<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; }
  body {
    background: transparent;
    color: #eef2f6;
    font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
    padding-bottom: 6px;
  }
  .wrap {
    position: relative;
    width: 1160px;
    max-width: 100%;
    background: #141b24;
    border: 2px solid #253344;
    border-radius: 10px;
    overflow: hidden;
  }
  .tutorial-banner {
    display: none;
    justify-content: space-between;
    align-items: center;
    padding: 5px 12px;
    background: #0d233a;
    border-bottom: 1px solid #1d4ed8;
    font-size: 12px;
    color: #e0f2fe;
    gap: 8px;
    flex-wrap: wrap;
  }
  .tutorial-banner.visible { display: flex; }
  .tutorial-steps { display: flex; gap: 6px; flex-wrap: wrap; }
  .t-step {
    padding: 2px 7px;
    border-radius: 5px;
    background: rgba(15, 23, 42, 0.75);
    border: 1px solid #38bdf8;
    font-size: 11px;
  }
  .hud {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 6px 12px;
    background: #0f1620;
    border-bottom: 1px solid #1e293b;
    font-weight: 700;
    font-size: 12.5px;
    gap: 8px;
    flex-wrap: wrap;
  }
  .hud-left { display: flex; gap: 12px; flex-wrap: wrap; align-items: center; }
  .money { color: #FACC15; }
  .pop { color: #93C5FD; }
  .hq-hp { color: #38BDF8; }
  .enemy-hq { color: #F87171; }
  .kills { color: #F59E0B; }
  .phase-badge {
    padding: 2px 8px;
    border-radius: 5px;
    font-size: 11.5px;
    background: #1e3a8a;
    color: #93C5FD;
    border: 1px solid #3b82f6;
  }
  .phase-badge.combat {
    background: #7f1d1d;
    color: #fca5a5;
    border-color: #ef4444;
  }
  button.reset {
    background: #1e293b;
    color: #fff;
    border: 1px solid #334155;
    padding: 4px 10px;
    border-radius: 6px;
    cursor: pointer;
    font-weight: 600;
    font-size: 14px;
  }
  button.reset:hover { background: #2b3a50; }
  canvas {
    display: block;
    width: 100%;
    height: auto;
    background: #222e36;
    cursor: crosshair;
  }
  canvas.placing { cursor: cell; }
  .unit-card {
    display: none;
    justify-content: space-between;
    align-items: center;
    padding: 5px 12px;
    background: #101a29;
    border-top: 1px solid #254163;
    gap: 10px;
    flex-wrap: wrap;
  }
  .unit-card.visible { display: flex; }
  .unit-info { display: flex; flex-direction: column; gap: 2px; min-width: 210px; }
  .unit-title-row {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 12.5px;
    font-weight: 700;
    color: #93C5FD;
  }
  .unit-stance-tag {
    font-size: 11px;
    padding: 1px 7px;
    border-radius: 4px;
    background: #1e293b;
    color: #e2e8f0;
  }
  .hp-wrap {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 11.5px;
    font-weight: 700;
    color: #f8fafc;
  }
  .hp-bar-bg {
    width: 140px;
    height: 7px;
    background: #090d16;
    border: 1px solid #334155;
    border-radius: 4px;
    overflow: hidden;
  }
  .hp-bar-fill {
    height: 100%;
    width: 100%;
    background: #38bdf8;
    transition: width 0.08s linear;
  }
  .unit-card-actions { display: flex; gap: 6px; align-items: center; }
  .cmd-strip {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 5px 10px;
    background: #111822;
    border-top: 1px solid #1e293b;
    gap: 6px;
    flex-wrap: wrap;
  }
  .cmd-buttons { display: flex; gap: 5px; align-items: center; flex-wrap: wrap; }
  .cmd-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 3px;
    min-width: 48px;
    height: 32px;
    padding: 0 9px;
    border-radius: 7px;
    border: 1.5px solid #334155;
    background: #1a2536;
    color: #e2e8f0;
    font-size: 14px;
    font-weight: 700;
    cursor: pointer;
  }
  .cmd-btn .k-tag { font-size: 10px; opacity: 0.85; }
  .cmd-btn:hover { filter: brightness(1.15); }
  .cmd-btn.attack { border-color: #ef4444; background: #2b161b; color: #fca5a5; }
  .cmd-btn.attack.active { background: #991b1b; color: #ffffff; }
  .cmd-btn.defend { border-color: #38bdf8; background: #13283d; color: #bae6fd; }
  .cmd-btn.defend.active { background: #0369a1; color: #ffffff; }
  .cmd-btn.hq-guard { border-color: #34d399; background: #102a25; color: #a7f3d0; }
  .cmd-btn.hq-guard:hover { background: #065f46; color: #ffffff; }
  .cmd-btn.form-btn {
    border-color: #6366f1;
    background: #171c36;
    color: #c7d2fe;
    min-width: 40px;
  }
  .cmd-btn.form-btn:hover { background: #252d57; border-color: #818cf8; }
  .cmd-btn.form-btn.active-form {
    background: #3730a3;
    border-color: #a5b4fc;
    color: #ffffff;
  }
  .cmd-hint { font-size: 11px; color: #94a3b8; }
  .upg-strip {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 5px 10px;
    background: #0c131d;
    border-top: 1px solid #1e293b;
    flex-wrap: wrap;
  }
  .upg-btn {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    height: 32px;
    padding: 0 10px;
    border-radius: 7px;
    border: 1.5px solid #2b4c7e;
    background: #132238;
    color: #e0f2fe;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
  }
  .upg-btn:hover { background: #1a3152; border-color: #38bdf8; }
  .upg-btn.active-mode { background: #065f46; border-color: #34d399; color: #ecfdf5; }
  .upg-btn.rotate-btn { border-color: #f59e0b; background: #2b2110; color: #fde68a; }
  .upg-btn.rotate-btn:hover { background: #3f2f15; border-color: #fbbf24; }
  .upg-btn.disabled { opacity: 0.42; cursor: not-allowed; }
  .upg-cost { color: #FACC15; font-size: 11.5px; }
  .upg-lvl { color: #7DD3FC; font-size: 10.5px; }
  .bar {
    display: grid;
    grid-template-columns: repeat(8, 1fr);
    gap: 5px;
    padding: 6px 8px;
    background: #0f1620;
    border-top: 1px solid #1e293b;
  }
  .ubtn {
    position: relative;
    background: #152232;
    border: 1.5px solid #254163;
    border-radius: 7px;
    padding: 5px 4px;
    color: #fff;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 1px;
    overflow: hidden;
  }
  .ubtn:hover { background: #1c334e; border-color: #3b82f6; }
  .ubtn.disabled { opacity: 0.4; cursor: not-allowed; border-color: #1a2a3a; }
  .utop { width: 100%; display: flex; justify-content: space-between; font-size: 10px; color: #94a3b8; }
  .uicon { font-size: 17px; line-height: 1.1; }
  .ucost { font-size: 11px; font-weight: 700; color: #FACC15; }
  .cd {
    position: absolute;
    inset: 0;
    background: rgba(10, 18, 30, 0.78);
    display: none;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 13px;
    color: #60A5FA;
  }
  .overlay-end {
    position: absolute;
    inset: 0;
    background: rgba(9, 13, 22, 0.86);
    display: none;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 12px;
    z-index: 20;
    text-align: center;
    padding: 18px;
  }
  .overlay-end h2 { font-size: 30px; letter-spacing: 1px; }
  .overlay-end p { font-size: 14px; color: #cbd5e1; max-width: 560px; }
  .overlay-end button {
    background: #2563eb;
    color: #fff;
    border: none;
    padding: 9px 22px;
    border-radius: 8px;
    font-size: 16px;
    font-weight: 700;
    cursor: pointer;
  }
  .overlay-end button:hover { background: #1d4ed8; }
</style>
</head>
<body>
<div class="wrap">
  <div class="tutorial-banner" id="tutorialBanner">
    <div><strong>📘</strong> [1–8] • Kéo/Phải/Minimap • [R] • [A]</div>
    <div class="tutorial-steps">
      <span class="t-step">⛏️+🪖</span>
      <span class="t-step">🧱</span>
      <span class="t-step">🗺️</span>
      <span class="t-step">⚔️</span>
    </div>
  </div>

  <div class="hud">
    <div class="hud-left">
      <div class="phase-badge" id="phaseBadge">15.0s</div>
      <div class="money">💰 <span id="money">240</span> (<span id="centerIncome">+0/s</span>)</div>
      <div class="pop">👥 <span id="pop">0</span>/__MAX_POP__</div>
      <div class="hq-hp">🏰 <span id="blueHqHp">2600</span></div>
      <div class="enemy-hq" id="enemyHqHud">🏴 <span id="redHqHp">1100</span></div>
      <div class="kills">💀 <span id="kills">0</span></div>
    </div>
    <button class="reset" title="Chơi lại màn" onclick="resetGame()">🔄</button>
  </div>

  <div style="position: relative;">
    <canvas id="c" width="1160" height="560"></canvas>
    <div class="overlay-end" id="endOverlay">
      <h2 id="endTitle">CHIẾN THẮNG!</h2>
      <p id="endSubtitle"></p>
      <button title="Chơi lại màn" onclick="resetGame()">🔄</button>
    </div>
  </div>

  <div class="unit-card" id="singleUnitCard">
    <div class="unit-info">
      <div class="unit-title-row">
        <span id="cardUnitName">Bộ Binh</span>
        <span class="unit-stance-tag" id="cardUnitStance">🛡️</span>
      </div>
      <div class="hp-wrap">
        <div class="hp-bar-bg">
          <div class="hp-bar-fill" id="cardHpFill"></div>
        </div>
        <span id="cardHpText">100 / 100</span>
      </div>
    </div>
    <div class="unit-card-actions">
      <button class="cmd-btn attack" id="btnSingleAttack" title="Tấn công riêng" onclick="setStanceForSingleSelected('attack')">⚔️</button>
      <button class="cmd-btn defend" id="btnSingleDefend" title="Phòng thủ riêng" onclick="setStanceForSingleSelected('defend')">🛡️</button>
    </div>
  </div>

  <div class="cmd-strip">
    <div class="cmd-buttons">
      <button class="cmd-btn attack" id="btnAttack" title="Tấn công toàn quân [A]" onclick="setStanceForAllCombat('attack')">⚔️<span class="k-tag">A</span></button>
      <button class="cmd-btn defend" id="btnDefend" title="Phòng thủ toàn quân [D]" onclick="setStanceForAllCombat('defend')">🛡️<span class="k-tag">D</span></button>
      <button class="cmd-btn hq-guard" id="btnGuardHq" title="Thủ Nhà Chính [H]" onclick="orderAllCombatToDefendHQ()">🏠<span class="k-tag">H</span></button>
      <button class="cmd-btn form-btn" id="form_line_h" title="Đội hình hàng ngang" onclick="applyFormationToSelected('line_h')">↔️</button>
      <button class="cmd-btn form-btn" id="form_line_v" title="Đội hình hàng dọc" onclick="applyFormationToSelected('line_v')">↕️</button>
      <button class="cmd-btn form-btn" id="form_arc" title="Đội hình vòng cung" onclick="applyFormationToSelected('arc')">🌙</button>
      <button class="cmd-btn form-btn" id="form_square" title="Đội hình khối vuông" onclick="applyFormationToSelected('square')">⏹️</button>
    </div>
    <div class="cmd-hint" id="stanceStatus"></div>
  </div>

  <div class="upg-strip" id="upgStrip">
    <button class="upg-btn" id="btnBuildFence" title="Xây hàng rào ($50)" onclick="toggleFencePlacement()">
      🧱<span class="upg-cost">$50</span>
    </button>
    <button class="upg-btn rotate-btn" id="btnRotateFence" title="Xoay hướng hàng rào [R]" onclick="rotateFenceOrientation()">
      <span id="rotateFenceLabel">↕️ R</span>
    </button>
    <button class="upg-btn" id="upg_dmg" title="Nâng cấp Sát Thương" onclick="buyUpgrade('dmg')">
      ⚔️<span class="upg-lvl" id="lvl_dmg">0</span><span class="upg-cost" id="cost_dmg">$120</span>
    </button>
    <button class="upg-btn" id="upg_hp" title="Nâng cấp Giáp Máu" onclick="buyUpgrade('hp')">
      🛡️<span class="upg-lvl" id="lvl_hp">0</span><span class="upg-cost" id="cost_hp">$120</span>
    </button>
    <button class="upg-btn" id="upg_mine" title="Nâng cấp Đào Vàng" onclick="buyUpgrade('mine')">
      ⛏️<span class="upg-lvl" id="lvl_mine">0</span><span class="upg-cost" id="cost_mine">$100</span>
    </button>
    <button class="upg-btn" id="upg_vision" title="Nâng cấp Tầm Nhìn" onclick="buyUpgrade('vision')">
      🔭<span class="upg-lvl" id="lvl_vision">0</span><span class="upg-cost" id="cost_vision">$90</span>
    </button>
  </div>

  <div class="bar" id="bar"></div>
</div>

<script>
const UNIT_DEFS = __UNIT_JSON__;
const UNIT_ICONS = {
  "Tho_Mo": "⛏️",
  "Bo_Binh": "🪖",
  "UAV": "🛸",
  "RPG": "🚀",
  "Ban_Tia": "🎯",
  "Phao_Binh": "💣",
  "Xe_Tang": "🛡️",
  "MLRS": "🎆"
};
const STAGE = __STAGE_JSON__;
const ALLY = __ALLY_JSON__;
const CAMPAIGN_TECH_BONUS = __TECH_LV_JSON__;
const MAX_POP = __MAX_POP__;
const MAX_ENEMY_POP = __MAX_ENEMY_POP__;
const MAX_UPGRADE_LV = __MAX_UPGRADE_LV__;
const CENTER_INCOME = __CENTER_INCOME__;
const PREP_DURATION = __PREP_DURATION__;
const MAX_BULLETS = 150;
const MAX_EXPLOSIONS = 24;
const FENCE_COST = 50;
const FENCE_HP = 380;
const FENCE_LEN_HALF = 24;
const FENCE_THICK_HALF = 7;

const FACTION_COLOR = STAGE.faction_color || "#EF4444";
const FACTION_DARK = STAGE.faction_dark || "#450A0A";
const FACTION_LIGHT = STAGE.faction_light || "#FCA5A5";
const FACTION_NAME = STAGE.faction_name || "Quân Địch";

const ALLY_COLOR = ALLY ? (ALLY.faction_color || "#22C55E") : "#22C55E";
const ALLY_DARK = ALLY ? (ALLY.faction_dark || "#052E16") : "#052E16";
const ALLY_NAME = ALLY ? ALLY.faction_name : "";

const MINIMAP = { w: 204, h: 104, pad: 10 };

const UPGRADE_BASE = {
  dmg: { baseCost: 120, stepCost: 60 },
  hp: { baseCost: 120, stepCost: 60 },
  mine: { baseCost: 100, stepCost: 50 },
  vision: { baseCost: 90, stepCost: 45 }
};

const ENEMY_NAMES = {
  "Bo_Binh": `Bộ Binh ${FACTION_NAME}`,
  "RPG": `Chống Tăng ${FACTION_NAME}`,
  "Xe_Tang": `Xe Tăng ${FACTION_NAME}`,
  "MLRS": `Pháo MLRS ${FACTION_NAME}`,
  "Tho_Mo_Dich": `Thợ Mỏ ${FACTION_NAME}`
};

const ENEMY_COSTS = {
  "Tho_Mo_Dich": 60,
  "Bo_Binh": 50,
  "RPG": 80,
  "Xe_Tang": 200,
  "MLRS": 250
};

const MAX_ENEMY_MINERS = 2;

const canvas = document.getElementById("c");
const ctx = canvas.getContext("2d", { alpha: false });

const terrainCanvas = document.createElement("canvas");
terrainCanvas.width = canvas.width;
terrainCanvas.height = canvas.height;
const terrainCtx = terrainCanvas.getContext("2d");

const fogCanvas = document.createElement("canvas");
fogCanvas.width = canvas.width;
fogCanvas.height = canvas.height;
const fogCtx = fogCanvas.getContext("2d");

const miniFogCanvas = document.createElement("canvas");
miniFogCanvas.width = MINIMAP.w;
miniFogCanvas.height = MINIMAP.h;
const miniFogCtx = miniFogCanvas.getContext("2d");

let money = 240;
let enemyGold = STAGE.enemy_gold || 150;
let kills = 0;
let prepTimer = PREP_DURATION;
let centerIncomeTimer = 0;
let enemyTimer = 0;
let allyTimer = 0;
let hudTimer = 0;
let spawnSlotCounter = 0;
let placingFence = false;
let fenceOrientation = "vertical";
let activeFormation = "arc";
let minimapDragging = false;
let upgrades = { dmg: 0, hp: 0, mine: 0, vision: 0 };
let units = [];
let allies = [];
let enemies = [];
let enemyMiners = [];
let towers = [];
let fences = [];
let pendingFences = [];
let bullets = [];
let explosions = [];
let strongholds = [];
let hideSpots = [];
let goldMines = [];
let blueHQ = null;
let redHQ = null;
let gameOver = false;
let cooldowns = {};
let dragBox = null;
let mousePos = { x: -999, y: -999 };
let hoveredUnit = null;
let fogDirty = true;
let lastFogSignature = "";

document.getElementById("enemyHqHud").style.color = FACTION_LIGHT;
if (STAGE.stage === 1) {
  document.getElementById("tutorialBanner").classList.add("visible");
}

const bar = document.getElementById("bar");
UNIT_DEFS.forEach(def => {
  cooldowns[def.id] = 0;
  const btn = document.createElement("button");
  btn.className = "ubtn";
  btn.id = "btn_" + def.id;
  btn.title = `[${def.key}] ${def.name} ($${def.cost}, ${def.pop}q)`;
  btn.innerHTML = `
    <div class="utop"><span>[${def.key}]</span><span>${def.pop}q</span></div>
    <div class="uicon">${UNIT_ICONS[def.id] || "🪖"}</div>
    <div class="ucost">$${def.cost}</div>
    <div class="cd" id="cd_${def.id}"></div>
  `;
  btn.onclick = () => buyUnit(def.id);
  bar.appendChild(btn);
});

function getEffectiveLevel(key) {
  return Math.min(MAX_UPGRADE_LV + 6, (upgrades[key] || 0) + (CAMPAIGN_TECH_BONUS[key] || 0));
}

function getMinimapRect() {
  return {
    x: canvas.width - MINIMAP.w - MINIMAP.pad,
    y: canvas.height - MINIMAP.h - MINIMAP.pad,
    w: MINIMAP.w,
    h: MINIMAP.h
  };
}

function isPointInMinimap(mx, my) {
  const r = getMinimapRect();
  return mx >= r.x && mx <= r.x + r.w && my >= r.y && my <= r.y + r.h;
}

function minimapToWorld(mx, my) {
  const r = getMinimapRect();
  const nx = Math.max(0, Math.min(1, (mx - r.x) / r.w));
  const ny = Math.max(0, Math.min(1, (my - r.y) / r.h));
  return {
    x: Math.max(24, Math.min(canvas.width - 24, nx * canvas.width)),
    y: Math.max(24, Math.min(canvas.height - 24, ny * canvas.height))
  };
}

function computeFormationOffsets(count, mode) {
  if (count <= 0) return [];
  if (count === 1) return [{ dx: 0, dy: 0 }];
  const offsets = [];
  if (mode === "line_h") {
    const step = 28;
    const startX = -((count - 1) * step) / 2;
    for (let i = 0; i < count; i++) {
      offsets.push({ dx: startX + i * step, dy: 0 });
    }
  } else if (mode === "line_v") {
    const step = 24;
    const startY = -((count - 1) * step) / 2;
    for (let i = 0; i < count; i++) {
      offsets.push({ dx: 0, dy: startY + i * step });
    }
  } else if (mode === "square") {
    const cols = Math.ceil(Math.sqrt(count));
    const rows = Math.ceil(count / cols);
    const step = 26;
    const startX = -((cols - 1) * step) / 2;
    const startY = -((rows - 1) * step) / 2;
    for (let i = 0; i < count; i++) {
      offsets.push({
        dx: startX + (i % cols) * step,
        dy: startY + Math.floor(i / cols) * step
      });
    }
  } else {
    const radius = Math.max(32, Math.min(84, count * 6.5));
    const sweep = Math.min(Math.PI * 0.95, Math.max(0.45, count * 0.14));
    for (let i = 0; i < count; i++) {
      const t = count === 1 ? 0 : (i / (count - 1)) - 0.5;
      const ang = t * sweep;
      offsets.push({
        dx: Math.cos(ang) * radius - radius * 0.45,
        dy: Math.sin(ang) * radius
      });
    }
  }
  return offsets;
}

function applyFormationToSelected(mode) {
  activeFormation = mode;
  syncFormationButtons();
  const sel = units.filter(u => u.selected);
  if (sel.length === 0) return;
  const avgX = sel.reduce((s, u) => s + u.x, 0) / sel.length;
  const avgY = sel.reduce((s, u) => s + u.y, 0) / sel.length;
  const cx = sel.length === 1 && sel[0].targetX !== null ? sel[0].targetX : avgX;
  const cy = sel.length === 1 && sel[0].targetY !== null ? sel[0].targetY : avgY;
  const offs = computeFormationOffsets(sel.length, mode);
  sel.forEach((u, idx) => {
    const o = offs[idx] || { dx: 0, dy: 0 };
    u.targetX = Math.max(24, Math.min(canvas.width - 24, cx + o.dx));
    u.targetY = Math.max(24, Math.min(canvas.height - 24, cy + o.dy));
  });
}

function syncFormationButtons() {
  ["line_h", "line_v", "arc", "square"].forEach(m => {
    const el = document.getElementById("form_" + m);
    if (el) el.classList.toggle("active-form", activeFormation === m);
  });
}

function getFenceDims(orientation) {
  if (orientation === "horizontal") {
    return { halfW: FENCE_LEN_HALF, halfH: FENCE_THICK_HALF };
  }
  return { halfW: FENCE_THICK_HALF, halfH: FENCE_LEN_HALF };
}

function rotateFenceOrientation() {
  fenceOrientation = fenceOrientation === "vertical" ? "horizontal" : "vertical";
  syncUpgradesUI();
  syncStanceButtons();
}

function getUsedPop() {
  return units.reduce((sum, u) => sum + (u.pop || 1), 0);
}

function getTotalEnemyCount() {
  return enemies.length + enemyMiners.length;
}

function hasEnemyGoldForSpawn(cost) {
  return enemyGold > 0 && enemyGold >= cost;
}

function getDmgMult() {
  return 1 + getEffectiveLevel("dmg") * 0.20;
}

function getHpMult() {
  return 1 + getEffectiveLevel("hp") * 0.25;
}

function getMineYield() {
  return 85 + getEffectiveLevel("mine") * 30;
}

function getVisionBonus() {
  return getEffectiveLevel("vision") * 45;
}

function getUpgradeCost(key) {
  const cfg = UPGRADE_BASE[key];
  return cfg.baseCost + upgrades[key] * cfg.stepCost;
}

function pushBullet(b) {
  if (bullets.length >= MAX_BULLETS) bullets.shift();
  bullets.push(b);
}

function pushExplosion(ex) {
  if (explosions.length >= MAX_EXPLOSIONS) explosions.shift();
  explosions.push(ex);
}

function applyStatsToAllFriendlyUnits() {
  const dMult = getDmgMult();
  const hMult = getHpMult();
  const vBonus = getVisionBonus();
  if (blueHQ) blueHQ.vision = blueHQ.baseVision + vBonus;
  units.forEach(u => {
    if (u.baseDmg > 0) u.dmg = Math.round(u.baseDmg * dMult);
    const newMax = Math.round(u.baseHp * hMult);
    u.hp = newMax > u.maxHp ? Math.min(newMax, u.hp + (newMax - u.maxHp)) : Math.min(newMax, u.hp);
    u.maxHp = newMax;
    u.vision = u.baseVision + vBonus;
  });
  fogDirty = true;
}

function buildTerrainCache() {
  const w = terrainCanvas.width, h = terrainCanvas.height, g = terrainCtx;
  g.clearRect(0, 0, w, h);

  // Nền chuyển sắc
  const bg = g.createLinearGradient(0, 0, w, h);
  bg.addColorStop(0, "#243642");
  bg.addColorStop(0.5, "#1c2a33");
  bg.addColorStop(1, "#29313d");
  g.fillStyle = bg;
  g.fillRect(0, 0, w, h);

  // Vùng lãnh thổ 2 phe (xanh bên trái, màu phe địch bên phải)
  const bz = g.createRadialGradient(90, h / 2, 15, 90, h / 2, 360);
  bz.addColorStop(0, "rgba(56,189,248,0.22)");
  bz.addColorStop(1, "rgba(56,189,248,0)");
  g.fillStyle = bz;
  g.fillRect(0, 0, w * 0.55, h);

  const rz = g.createRadialGradient(w - 90, h / 2, 15, w - 90, h / 2, 360);
  rz.addColorStop(0, (typeof FACTION_COLOR !== "undefined" ? FACTION_COLOR : "#ef4444") + "2e");
  rz.addColorStop(1, "rgba(0,0,0,0)");
  g.fillStyle = rz;
  g.fillRect(w * 0.45, 0, w * 0.55, h);

  // Lưới chiến thuật
  g.strokeStyle = "rgba(186,230,253,0.065)";
  g.lineWidth = 1;
  for (let x = 0; x <= w; x += 58) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
  for (let y = 0; y <= h; y += 56) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }

  // Hành lang nối Nhà Chính <-> Tiền Đồn <-> Cứ Điểm Trung Tâm
  const pts = [
    [80, h * 0.5],
    [w * 0.34, h * 0.22],
    [w * 0.50, h * 0.50],
    [w * 0.66, h * 0.78],
    [w - 80, h * 0.5]
  ];
  const roads = [[0, 2, 34], [2, 4, 34], [0, 1, 22], [1, 2, 22], [2, 3, 22], [3, 4, 22]];
  g.save();
  g.lineCap = "round";
  roads.forEach(([a, b, lw]) => {
    g.beginPath(); g.moveTo(...pts[a]); g.lineTo(...pts[b]);
    g.strokeStyle = "rgba(10,16,24,0.65)"; g.lineWidth = lw + 10; g.stroke();
    g.beginPath(); g.moveTo(...pts[a]); g.lineTo(...pts[b]);
    g.strokeStyle = "rgba(94,116,130,0.42)"; g.lineWidth = lw; g.stroke();
    g.setLineDash([12, 14]);
    g.beginPath(); g.moveTo(...pts[a]); g.lineTo(...pts[b]);
    g.strokeStyle = "rgba(226,232,240,0.16)"; g.lineWidth = 2; g.stroke();
    g.setLineDash([]);
  });
  g.restore();

  // Cụm đá & vệt cỏ cố định theo seed màn
  let s = (typeof STAGE !== "undefined" ? STAGE.stage : 1) * 97 + 13;
  const rnd = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
  for (let i = 0; i < 65; i++) {
    const x = 45 + rnd() * (w - 90), y = 35 + rnd() * (h - 70);
    if (Math.hypot(x - w * 0.5, y - h * 0.5) < 85) continue;
    const isGrass = rnd() > 0.45;
    g.save();
    g.translate(x, y);
    g.rotate(rnd() * Math.PI);
    g.fillStyle = isGrass ? "rgba(74,222,128,0.14)" : "rgba(148,163,184,0.18)";
    g.beginPath();
    g.ellipse(0, 0, 8 + rnd() * 10, 4 + rnd() * 5, 0, 0, Math.PI * 2);
    g.fill();
    g.restore();
  }

  // Viền khung
  g.strokeStyle = "rgba(125,211,252,0.22)";
  g.lineWidth = 2;
  g.strokeRect(8, 8, w - 16, h - 16);
}

function initMapFeatures() {
  const w = canvas.width;
  const h = canvas.height;
  const hpMult = STAGE.enemy_hp_mult || 1.0;
  const dmgMult = STAGE.enemy_dmg_mult || 1.0;

  blueHQ = {
    id: "HQ_BLUE", name: "Nhà Chính Phe Xanh", isEnemy: false,
    x: 80, y: h / 2, r: 34, hp: 2600, maxHp: 2600,
    baseVision: 280, vision: 280 + getVisionBonus()
  };

  const redBaseHp = STAGE.enemy_hq_hp || 1100;
  redHQ = {
    id: "HQ_RED", name: `Nhà Chính ${FACTION_NAME}`, isEnemy: true,
    x: w - 80, y: h / 2, r: 34, hp: redBaseHp, maxHp: redBaseHp
  };

  const redTowerHp = Math.round(520 * hpMult);
  const redTowerDmg = Math.max(6, Math.round(20 * dmgMult));
  const allTowers = [
    { id: "TOWER_BLUE_TOP", name: "Trụ Thủ Bắc (Ta)", isEnemy: false, isTower: true, x: 175, y: h / 2 - 105, r: 19, hp: 680, maxHp: 680, rng: 220, dmg: 30, rate: 1.05, fireCd: 0.4, angle: 0 },
    { id: "TOWER_BLUE_BOT", name: "Trụ Thủ Nam (Ta)", isEnemy: false, isTower: true, x: 175, y: h / 2 + 105, r: 19, hp: 680, maxHp: 680, rng: 220, dmg: 30, rate: 1.05, fireCd: 0.4, angle: 0 },
    { id: "TOWER_RED_TOP", name: `Trụ Thủ Bắc (${FACTION_NAME})`, isEnemy: true, isTower: true, x: w - 175, y: h / 2 - 105, r: 19, hp: redTowerHp, maxHp: redTowerHp, rng: 205, dmg: redTowerDmg, rate: 1.25, fireCd: 0.4, angle: Math.PI },
    { id: "TOWER_RED_BOT", name: `Trụ Thủ Nam (${FACTION_NAME})`, isEnemy: true, isTower: true, x: w - 175, y: h / 2 + 105, r: 19, hp: redTowerHp, maxHp: redTowerHp, rng: 205, dmg: redTowerDmg, rate: 1.25, fireCd: 0.4, angle: Math.PI }
  ];
  towers = allTowers.slice(0, Math.min(4, STAGE.tower_count || 1));

  strongholds = [
    { id: "CP_NORTH", name: "Tiền Đồn Bắc", x: Math.round(w * 0.34), y: Math.round(h * 0.22), r: 40, progress: 0, owner: "neutral" },
    { id: "CP_MID", name: "Cứ Điểm Trung Tâm (+$12/s)", x: Math.round(w * 0.50), y: Math.round(h * 0.50), r: 50, progress: 0, owner: "neutral" },
    { id: "CP_SOUTH", name: "Tiền Đồn Nam", x: Math.round(w * 0.66), y: Math.round(h * 0.78), r: 40, progress: 0, owner: "neutral" }
  ];

  goldMines = [
    { id: "GOLD_BLUE_1", name: "Mỏ Vàng Tây Bắc", x: 185, y: 120, r: 21, goldLeft: 7000, maxGold: 7000 },
    { id: "GOLD_BLUE_2", name: "Mỏ Vàng Tây Nam", x: 185, y: h - 120, r: 21, goldLeft: 7000, maxGold: 7000 },
    { id: "GOLD_RED_1", name: "Mỏ Vàng Đông Bắc", x: w - 185, y: 120, r: 21, goldLeft: 6000, maxGold: 6000 },
    { id: "GOLD_RED_2", name: "Mỏ Vàng Đông Nam", x: w - 185, y: h - 120, r: 21, goldLeft: 6000, maxGold: 6000 }
  ];

  hideSpots = [
    { x: 300, y: Math.round(h * 0.50), r: 40 },
    { x: w - 300, y: Math.round(h * 0.50), r: 40 },
    { x: Math.round(w * 0.50), y: 112, r: 38 },
    { x: Math.round(w * 0.50), y: h - 112, r: 38 }
  ];

  buildTerrainCache();
}

function makeFriendlyUnit(def, x, y) {
  fogDirty = true;
  const scaledHp = Math.round(def.hp * getHpMult());
  const scaledDmg = def.dmg > 0 ? Math.round(def.dmg * getDmgMult()) : 0;
  return {
    ...def,
    baseHp: def.hp,
    baseDmg: def.dmg,
    baseVision: def.vision,
    hp: scaledHp,
    maxHp: scaledHp,
    dmg: scaledDmg,
    vision: def.vision + getVisionBonus(),
    isEnemy: false,
    x, y,
    angle: 0,
    selected: false,
    stance: "defend",
    hidden: false,
    targetX: null,
    targetY: null,
    fireCd: 0,
    carryGold: 0,
    mineTimer: 0,
    assignedMineId: null,
    buildTarget: null,
    buildTimer: 0
  };
}

function spawnAllyUnit(type = "Bo_Binh") {
  if (!ALLY || allies.length >= 10) return;
  const isTank = type === "Xe_Tang";
  const isRpg = type === "RPG";
  allies.push({
    id: type,
    name: `${isTank ? "Xe Tăng" : (isRpg ? "RPG" : "Bộ Binh")} ${ALLY_NAME}`,
    isAlly: true,
    x: 155 + (Math.random() - 0.5) * 35,
    y: canvas.height / 2 + (Math.random() - 0.5) * 140,
    angle: 0,
    hp: isTank ? 320 : (isRpg ? 90 : 105),
    maxHp: isTank ? 320 : (isRpg ? 90 : 105),
    spd: isTank ? 1.35 : (isRpg ? 1.85 : 2.05),
    rng: isTank ? 195 : (isRpg ? 170 : 135),
    dmg: isTank ? 42 : (isRpg ? 32 : 16),
    rate: isTank ? 2.1 : (isRpg ? 2.4 : 0.75),
    r: isTank ? 17 : 11,
    fireCd: 0.3
  });
}

function toggleFencePlacement() {
  if (gameOver) return;
  const hasMiner = units.some(u => u.id === "Tho_Mo");
  if (!placingFence && (money < FENCE_COST || !hasMiner)) return;
  placingFence = !placingFence;
  canvas.classList.toggle("placing", placingFence);
  syncUpgradesUI();
  syncStanceButtons();
}

function assignMinerToBuildFence(tx, ty) {
  if (money < FENCE_COST) {
    placingFence = false;
    canvas.classList.remove("placing");
    syncUpgradesUI();
    return;
  }
  const freeMiners = units.filter(u => u.id === "Tho_Mo" && !u.buildTarget);
  const pool = freeMiners.length > 0 ? freeMiners : units.filter(u => u.id === "Tho_Mo");
  if (pool.length === 0) {
    placingFence = false;
    canvas.classList.remove("placing");
    syncUpgradesUI();
    return;
  }
  pool.sort((a, b) => Math.hypot(a.x - tx, a.y - ty) - Math.hypot(b.x - tx, b.y - ty));
  const miner = pool[0];
  money -= FENCE_COST;
  const dims = getFenceDims(fenceOrientation);
  const site = {
    x: tx, y: ty,
    orientation: fenceOrientation,
    halfW: dims.halfW,
    halfH: dims.halfH,
    r: FENCE_LEN_HALF,
    progress: 0
  };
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
}

function buyUpgrade(key) {
  if (gameOver || !UPGRADE_BASE[key] || upgrades[key] >= MAX_UPGRADE_LV) return;
  const cost = getUpgradeCost(key);
  if (money < cost) return;
  money -= cost;
  upgrades[key] += 1;
  applyStatsToAllFriendlyUnits();
  syncUpgradesUI();
  syncHudAndButtons();
}

function syncUpgradesUI() {
  const hasMiner = units.some(u => u.id === "Tho_Mo");
  const fenceBtn = document.getElementById("btnBuildFence");
  fenceBtn.classList.toggle("active-mode", placingFence);
  fenceBtn.classList.toggle("disabled", !placingFence && (money < FENCE_COST || !hasMiner));
  document.getElementById("rotateFenceLabel").textContent = fenceOrientation === "vertical" ? "↕️ R" : "↔️ R";
  ["dmg", "hp", "mine", "vision"].forEach(k => {
    const isMax = upgrades[k] >= MAX_UPGRADE_LV;
    const cost = getUpgradeCost(k);
    document.getElementById("lvl_" + k).textContent = isMax ? "MAX" : `${upgrades[k]}+${CAMPAIGN_TECH_BONUS[k] || 0}`;
    document.getElementById("cost_" + k).textContent = isMax ? "" : `$${cost}`;
    document.getElementById("upg_" + k).classList.toggle("disabled", isMax || money < cost);
  });
}

function spawnEnemyMiner() {
  if (enemyMiners.length >= MAX_ENEMY_MINERS || getTotalEnemyCount() >= MAX_ENEMY_POP) return;
  const cost = ENEMY_COSTS["Tho_Mo_Dich"] || 60;
  if (!hasEnemyGoldForSpawn(cost)) return;
  enemyGold -= cost;
  const spdMult = STAGE.enemy_spd_mult || 1.35;
  enemyMiners.push({
    id: "Tho_Mo_Dich",
    name: ENEMY_NAMES["Tho_Mo_Dich"],
    isEnemy: true,
    isMiner: true,
    canHide: true,
    hidden: false,
    x: canvas.width - 135 + (Math.random() - 0.5) * 25,
    y: canvas.height / 2 + (Math.random() - 0.5) * 70,
    angle: Math.PI,
    hp: 65,
    maxHp: 65,
    spd: +(1.55 * spdMult * 0.6).toFixed(2),
    r: 11,
    carryGold: 0,
    mineTimer: 0,
    assignedMineId: null
  });
}

function getCombatSpawnPos() {
  const cols = 4, rows = 5, spacingX = 28, spacingY = 24;
  const slot = spawnSlotCounter % (cols * rows);
  spawnSlotCounter++;
  return {
    x: Math.min(canvas.width - 60, 212 + (slot % cols) * spacingX),
    y: Math.max(36, Math.min(canvas.height - 36, canvas.height / 2 - ((rows - 1) * spacingY) / 2 + Math.floor(slot / cols) * spacingY))
  };
}

function buyUnit(id) {
  if (gameOver) return;
  const def = UNIT_DEFS.find(u => u.id === id);
  if (!def || cooldowns[id] > 0 || money < def.cost || getUsedPop() + def.pop > MAX_POP) return;
  money -= def.cost;
  cooldowns[id] = def.cd;
  if (id === "Tho_Mo") {
    units.push(makeFriendlyUnit(def, 132 + (Math.random() - 0.5) * 24, canvas.height / 2 + (Math.random() - 0.5) * 60));
  } else {
    const pos = getCombatSpawnPos();
    units.push(makeFriendlyUnit(def, pos.x, pos.y));
  }
}

function getSingleSelectedCombatUnit() {
  const sel = units.filter(u => u.selected);
  return sel.length === 1 && sel[0].id !== "Tho_Mo" ? sel[0] : null;
}

function setStanceForSingleSelected(stance) {
  const u = getSingleSelectedCombatUnit();
  if (!u) return;
  u.stance = stance;
  if (stance === "defend") {
    u.targetX = null;
    u.targetY = null;
  } else {
    u.targetX = redHQ.x - 45;
    u.targetY = redHQ.y;
  }
  syncStanceButtons();
}

function setStanceForAllCombat(stance) {
  const combatUnits = units.filter(u => u.id !== "Tho_Mo");
  if (combatUnits.length === 0) return;
  combatUnits.forEach((u, idx) => {
    u.stance = stance;
    if (stance === "defend") {
      u.targetX = null;
      u.targetY = null;
    } else {
      u.targetX = redHQ.x - 45;
      u.targetY = Math.max(54, Math.min(canvas.height - 54, redHQ.y + (idx - (combatUnits.length - 1) / 2) * 18));
    }
  });
  syncStanceButtons();
}

function orderAllCombatToDefendHQ() {
  const combatUnits = units.filter(u => u.id !== "Tho_Mo");
  if (combatUnits.length === 0) return;
  combatUnits.forEach((u, idx) => {
    const ang = (idx / Math.max(1, combatUnits.length)) * Math.PI * 2;
    const rad = 56 + (idx % 3) * 16;
    u.stance = "defend";
    u.targetX = Math.max(36, Math.min(canvas.width - 36, blueHQ.x + Math.cos(ang) * rad));
    u.targetY = Math.max(36, Math.min(canvas.height - 36, blueHQ.y + Math.sin(ang) * rad));
  });
  syncStanceButtons();
}

function syncSingleUnitCard() {
  const card = document.getElementById("singleUnitCard");
  const single = getSingleSelectedCombatUnit();
  if (!single) {
    card.classList.remove("visible");
    return;
  }
  card.classList.add("visible");
  const pct = Math.max(0, Math.min(100, (single.hp / Math.max(1, single.maxHp)) * 100));
  document.getElementById("cardUnitName").textContent = `${single.name} ⚔️${single.dmg} 🎯${single.rng}`;
  const tag = document.getElementById("cardUnitStance");
  tag.textContent = single.stance === "attack" ? "⚔️" : "🛡️";
  tag.style.background = single.stance === "attack" ? "#7f1d1d" : "#0369a1";
  document.getElementById("cardHpText").textContent = `${Math.ceil(single.hp)} / ${Math.ceil(single.maxHp)}`;
  const fill = document.getElementById("cardHpFill");
  fill.style.width = `${pct}%`;
  fill.style.background = pct > 50 ? "#38bdf8" : (pct > 25 ? "#facc15" : "#ef4444");
  document.getElementById("btnSingleAttack").classList.toggle("active", single.stance === "attack");
  document.getElementById("btnSingleDefend").classList.toggle("active", single.stance === "defend");
}

function syncStanceButtons() {
  const btnAtk = document.getElementById("btnAttack");
  const btnDef = document.getElementById("btnDefend");
  const statusEl = document.getElementById("stanceStatus");
  const combatAll = units.filter(u => u.id !== "Tho_Mo");
  const selected = units.filter(u => u.selected);
  btnAtk.classList.remove("active");
  btnDef.classList.remove("active");
  if (combatAll.length > 0) {
    if (combatAll.every(u => u.stance === "attack")) btnAtk.classList.add("active");
    else if (combatAll.every(u => u.stance === "defend")) btnDef.classList.add("active");
  }
  const allyTxt = ALLY ? `🤝 ${ALLY_NAME} • ` : "";
  if (placingFence) statusEl.textContent = `🧱 ${fenceOrientation === "vertical" ? "↕️" : "↔️"} [R]`;
  else if (selected.length > 0) statusEl.textContent = `${allyTxt}✓ ${selected.length} • 🖱️R / 🗺️`;
  else statusEl.textContent = `${allyTxt}🏴 ${FACTION_NAME}`;
  syncFormationButtons();
  syncSingleUnitCard();
}

function spawnEnemy(type = "Bo_Binh") {
  if (enemyGold <= 0) return;
  const modeCap = Math.min(STAGE.max_enemies, MAX_ENEMY_POP);
  if (enemies.length >= modeCap || getTotalEnemyCount() >= MAX_ENEMY_POP) return;
  const maxTanks = STAGE.max_enemy_tanks || 0;
  if (type === "Xe_Tang" && enemies.filter(e => e.id === "Xe_Tang").length >= maxTanks) type = "Bo_Binh";
  let cost = ENEMY_COSTS[type] || 50;
  if (!hasEnemyGoldForSpawn(cost)) {
    type = "Bo_Binh";
    cost = ENEMY_COSTS["Bo_Binh"];
    if (!hasEnemyGoldForSpawn(cost)) return;
  }
  enemyGold -= cost;
  const isTank = type === "Xe_Tang", isArtillery = type === "MLRS", isRpg = type === "RPG";
  const hpMult = STAGE.enemy_hp_mult || 1.0;
  const dmgMult = STAGE.enemy_dmg_mult || 1.0;
  const heavyDmgMult = STAGE.enemy_heavy_dmg_mult !== undefined ? STAGE.enemy_heavy_dmg_mult : dmgMult;
  const spdMult = STAGE.enemy_spd_mult || 1.35;
  const baseHp = isTank ? 300 : (isArtillery ? 120 : (isRpg ? 75 : 80));
  const baseDmg = isTank ? 40 : (isArtillery ? 28 : (isRpg ? 32 : 11));
  const baseSpd = isTank ? 1.15 : (isArtillery ? 1.15 : (isRpg ? 1.65 : 1.85));
  enemies.push({
    id: type,
    name: ENEMY_NAMES[type] || FACTION_NAME,
    isEnemy: true,
    canHide: !isTank && !isArtillery,
    hidden: false,
    x: canvas.width - 125 - Math.random() * 35,
    y: 72 + Math.random() * (canvas.height - 144),
    angle: Math.PI,
    hp: Math.round(baseHp * hpMult),
    maxHp: Math.round(baseHp * hpMult),
    spd: +(baseSpd * spdMult * 0.6).toFixed(2),
    rng: isArtillery ? 315 : (isTank ? 185 : (isRpg ? 165 : 130)),
    dmg: Math.max(5, Math.round(baseDmg * ((isTank || isArtillery) ? heavyDmgMult : dmgMult))),
    rate: isTank ? 2.4 : (isArtillery ? 4.3 : (isRpg ? 2.6 : 1.0)),
    r: isTank ? 18 : (isArtillery ? 16 : 11),
    fireCd: 0.5 + Math.random() * 0.6,
    guardingHq: false
  });
}

function spawnEnemyWave() {
  if (enemyGold <= 0) return;
  spawnEnemyMiner();
  const modeCap = Math.min(STAGE.max_enemies, MAX_ENEMY_POP);
  const available = Math.min(modeCap - enemies.length, MAX_ENEMY_POP - getTotalEnemyCount());
  if (available <= 0) return;
  const batchSize = Math.min(available, STAGE.batch_min + Math.floor(Math.random() * (STAGE.batch_max - STAGE.batch_min + 1)));
  for (let i = 0; i < batchSize; i++) {
    if (enemyGold <= 0) break;
    const roll = Math.random();
    if (roll < STAGE.heavy_chance) spawnEnemy(Math.random() < 0.55 ? "Xe_Tang" : "MLRS");
    else if (roll < STAGE.heavy_chance + 0.28) spawnEnemy("RPG");
    else spawnEnemy("Bo_Binh");
  }
}

function updateEnemyHqDefense() {
  const threat = units.some(u => Math.hypot(u.x - redHQ.x, u.y - redHQ.y) <= 320);
  if (!threat) {
    enemies.forEach(en => en.guardingHq = false);
    return;
  }
  enemies.forEach((en, idx) => {
    if (idx % 2 === 0 || Math.hypot(en.x - redHQ.x, en.y - redHQ.y) <= 260) en.guardingHq = true;
  });
}

function endGame(playerWon) {
  if (gameOver) return;
  gameOver = true;
  placingFence = false;
  minimapDragging = false;
  canvas.classList.remove("placing");
  syncHudAndButtons();
  const overlay = document.getElementById("endOverlay");
  overlay.style.display = "flex";
  document.getElementById("endTitle").textContent = playerWon ? "🏆 CHIẾN THẮNG!" : "💥 THẤT BẠI!";
  document.getElementById("endTitle").style.color = playerWon ? "#38BDF8" : "#F87171";
  document.getElementById("endSubtitle").textContent = playerWon
    ? `${STAGE.name} • 💀 ${kills} • 🏅 ${STAGE.tech_name}`
    : `${STAGE.name} • 💀 ${kills}`;
}

function resetGame() {
  money = 240;
  enemyGold = STAGE.enemy_gold || 150;
  kills = 0;
  prepTimer = PREP_DURATION;
  centerIncomeTimer = 0;
  enemyTimer = 0;
  allyTimer = 0;
  hudTimer = 0;
  spawnSlotCounter = 0;
  gameOver = false;
  placingFence = false;
  fenceOrientation = "vertical";
  activeFormation = "arc";
  minimapDragging = false;
  canvas.classList.remove("placing");
  upgrades = { dmg: 0, hp: 0, mine: 0, vision: 0 };
  units = [];
  allies = [];
  enemies = [];
  enemyMiners = [];
  towers = [];
  fences = [];
  pendingFences = [];
  bullets = [];
  explosions = [];
  dragBox = null;
  hoveredUnit = null;
  fogDirty = true;
  lastFogSignature = "";
  document.getElementById("endOverlay").style.display = "none";
  UNIT_DEFS.forEach(d => cooldowns[d.id] = 0);
  initMapFeatures();
  const minerDef = UNIT_DEFS.find(u => u.id === "Tho_Mo");
  const infDef = UNIT_DEFS.find(u => u.id === "Bo_Binh");
  units.push(makeFriendlyUnit(minerDef, 132, canvas.height / 2));
  units.push(makeFriendlyUnit(infDef, 212, canvas.height / 2 - 24));
  units.push(makeFriendlyUnit(infDef, 212, canvas.height / 2 + 24));
  spawnSlotCounter = 2;
  if (ALLY) {
    spawnAllyUnit("Bo_Binh");
    spawnAllyUnit("RPG");
    spawnAllyUnit("Xe_Tang");
  }
  spawnEnemyMiner();
  spawnEnemy("Bo_Binh");
  syncUpgradesUI();
  syncStanceButtons();
  syncHudAndButtons();
}

window.addEventListener("keydown", e => {
  if (e.key === "Escape" && placingFence) {
    placingFence = false;
    canvas.classList.remove("placing");
    syncUpgradesUI();
    syncStanceButtons();
    return;
  }
  const k = e.key.toLowerCase();
  if (k === "r") { rotateFenceOrientation(); return; }
  const def = UNIT_DEFS.find(u => u.key === e.key);
  if (def) { buyUnit(def.id); return; }
  if (k === "a") setStanceForAllCombat("attack");
  if (k === "d") setStanceForAllCombat("defend");
  if (k === "h") orderAllCombatToDefendHQ();
});

canvas.addEventListener("contextmenu", e => e.preventDefault());
canvas.addEventListener("mousedown", e => {
  if (gameOver) return;
  const rect = canvas.getBoundingClientRect();
  const mx = (e.clientX - rect.left) * (canvas.width / rect.width);
  const my = (e.clientY - rect.top) * (canvas.height / rect.height);
  if (isPointInMinimap(mx, my)) {
    if (e.button === 0 && units.some(u => u.selected)) {
      minimapDragging = true;
      const wp = minimapToWorld(mx, my);
      issueMove(wp.x, wp.y);
      syncStanceButtons();
    }
    return;
  }
  if (placingFence) {
    if (e.button === 0) assignMinerToBuildFence(mx, my);
    else if (e.button === 2) {
      placingFence = false;
      canvas.classList.remove("placing");
      syncUpgradesUI();
      syncStanceButtons();
    }
    return;
  }
  if (e.button === 2 && units.some(u => u.selected)) {
    issueMove(mx, my);
    syncStanceButtons();
    return;
  }
  if (e.button === 0) dragBox = { startX: mx, startY: my, curX: mx, curY: my };
});

canvas.addEventListener("mousemove", e => {
  const rect = canvas.getBoundingClientRect();
  mousePos.x = (e.clientX - rect.left) * (canvas.width / rect.width);
  mousePos.y = (e.clientY - rect.top) * (canvas.height / rect.height);
  if (minimapDragging && units.some(u => u.selected)) {
    const wp = minimapToWorld(mousePos.x, mousePos.y);
    issueMove(wp.x, wp.y);
    return;
  }
  if (dragBox) {
    dragBox.curX = mousePos.x;
    dragBox.curY = mousePos.y;
  }
});

canvas.addEventListener("mouseleave", () => {
  mousePos.x = -999;
  mousePos.y = -999;
  hoveredUnit = null;
  minimapDragging = false;
});
window.addEventListener("mouseup", () => { minimapDragging = false; });

canvas.addEventListener("mouseup", e => {
  if (minimapDragging) minimapDragging = false;
  if (!dragBox || e.button !== 0 || gameOver) return;
  const x1 = Math.min(dragBox.startX, dragBox.curX);
  const y1 = Math.min(dragBox.startY, dragBox.curY);
  const x2 = Math.max(dragBox.startX, dragBox.curX);
  const y2 = Math.max(dragBox.startY, dragBox.curY);
  if (Math.hypot(x2 - x1, y2 - y1) > 8) {
    if (!e.shiftKey) units.forEach(u => u.selected = false);
    units.forEach(u => {
      if (u.x >= x1 && u.x <= x2 && u.y >= y1 && u.y <= y2) u.selected = true;
    });
  } else {
    const clicked = [...units].reverse().find(u => Math.hypot(u.x - x1, u.y - y1) <= u.r + 6);
    if (clicked) {
      if (!e.shiftKey) units.forEach(u => u.selected = false);
      clicked.selected = true;
    } else if (units.some(u => u.selected)) {
      units.forEach(u => u.selected = false);
    }
  }
  dragBox = null;
  syncStanceButtons();
});

function issueMove(tx, ty) {
  const sel = units.filter(u => u.selected);
  const offs = computeFormationOffsets(sel.length, activeFormation);
  sel.forEach((u, i) => {
    const o = offs[i] || { dx: 0, dy: 0 };
    u.targetX = Math.max(24, Math.min(canvas.width - 24, tx + o.dx));
    u.targetY = Math.max(24, Math.min(canvas.height - 24, ty + o.dy));
    if (u.id === "Tho_Mo") {
      u.buildTarget = null;
      u.buildTimer = 0;
      const nearMine = goldMines.find(m => m.goldLeft > 0 && Math.hypot(m.x - tx, m.y - ty) <= m.r + 45);
      u.assignedMineId = nearMine ? nearMine.id : null;
    }
  });
}

function dist(a, b) { return Math.hypot(a.x - b.x, a.y - b.y); }
function isInsideHideSpot(x, y) { return hideSpots.some(h => Math.hypot(x - h.x, y - h.y) <= h.r); }
function hitFenceBox(px, py, f, pad = 4) {
  return Math.abs(px - f.x) <= f.halfW + pad && Math.abs(py - f.y) <= f.halfH + pad;
}

function isRevealedToPlayer(x, y) {
  if (Math.hypot(x - blueHQ.x, y - blueHQ.y) <= blueHQ.vision) return true;
  for (const t of towers) if (!t.isEnemy && Math.hypot(x - t.x, y - t.y) <= t.rng + 35) return true;
  for (const cp of strongholds) if (cp.owner === "player" && Math.hypot(x - cp.x, y - cp.y) <= cp.r + 105) return true;
  for (const f of fences) if (Math.hypot(x - f.x, y - f.y) <= 130) return true;
  for (const u of units) if (Math.hypot(x - u.x, y - u.y) <= u.vision) return true;
  for (const al of allies) if (Math.hypot(x - al.x, y - al.y) <= 185) return true;
  return false;
}

function isUnitVisibleToEnemy(u) {
  if (!u.hidden) return true;
  return [...enemies, ...enemyMiners, ...towers.filter(t => t.isEnemy)].some(en => dist(en, u) <= 55);
}

function isEnemyVisibleToPlayer(en) {
  if (!isRevealedToPlayer(en.x, en.y)) return false;
  if (!en.hidden) return true;
  return units.some(u => dist(u, en) <= (u.id === "UAV" ? 140 : 65)) || allies.some(al => dist(al, en) <= 75);
}

function updateStealthStates() {
  units.forEach(u => u.hidden = u.canHide && isInsideHideSpot(u.x, u.y));
  enemies.forEach(en => en.hidden = en.canHide && isInsideHideSpot(en.x, en.y));
  enemyMiners.forEach(m => m.hidden = m.canHide && isInsideHideSpot(m.x, m.y));
}

function updateStrongholds(dt) {
  strongholds.forEach(cp => {
    const prev = cp.owner;
    const blueCount =
      units.filter(u => Math.hypot(u.x - cp.x, u.y - cp.y) <= cp.r).length +
      allies.filter(al => Math.hypot(al.x - cp.x, al.y - cp.y) <= cp.r).length;
    const redCount = enemies.filter(en => Math.hypot(en.x - cp.x, en.y - cp.y) <= cp.r).length;
    if (blueCount > 0 && redCount === 0) cp.progress = Math.min(100, cp.progress + dt * 22);
    else if (redCount > 0 && blueCount === 0) cp.progress = Math.max(-100, cp.progress - dt * 22);
    if (cp.progress >= 100) cp.owner = "player";
    else if (cp.progress <= -100) cp.owner = "enemy";
    else if (Math.abs(cp.progress) < 35) cp.owner = "neutral";
    if (cp.owner !== prev) fogDirty = true;
    if (cp.owner === "player") {
      units.forEach(u => {
        if (Math.hypot(u.x - cp.x, u.y - cp.y) <= cp.r && u.hp < u.maxHp) {
          u.hp = Math.min(u.maxHp, u.hp + dt * 5);
        }
      });
    }
  });
  const midCp = strongholds.find(cp => cp.id === "CP_MID");
  if (midCp && midCp.owner === "player") {
    centerIncomeTimer += dt;
    if (centerIncomeTimer >= 1) {
      centerIncomeTimer -= 1;
      money += CENTER_INCOME;
    }
  } else {
    centerIncomeTimer = 0;
  }
}

function updateMinerUnit(u, dt) {
  if (u.buildTarget) {
    const bt = u.buildTarget;
    const dSite = Math.hypot(bt.x - u.x, bt.y - u.y);
    if (dSite > 10) {
      u.angle = Math.atan2(bt.y - u.y, bt.x - u.x);
      u.x += Math.cos(u.angle) * u.spd;
      u.y += Math.sin(u.angle) * u.spd;
      return;
    }
    u.targetX = null;
    u.targetY = null;
    u.buildTimer += dt;
    bt.progress = Math.min(100, (u.buildTimer / 1.4) * 100);
    if (u.buildTimer >= 1.4) {
      fences.push({
        id: "F_" + Math.random().toString(36).slice(2, 7),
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
      });
      pendingFences = pendingFences.filter(p => p !== bt);
      u.buildTarget = null;
      u.buildTimer = 0;
      fogDirty = true;
    }
    return;
  }
  if (u.targetX !== null && u.targetY !== null) {
    const dx = u.targetX - u.x, dy = u.targetY - u.y, d = Math.hypot(dx, dy);
    if (d > 4) {
      u.angle = Math.atan2(dy, dx);
      u.x += Math.cos(u.angle) * u.spd;
      u.y += Math.sin(u.angle) * u.spd;
      return;
    } else {
      u.targetX = null;
      u.targetY = null;
    }
  }
  if (u.carryGold > 0) {
    const dHq = Math.hypot(blueHQ.x - u.x, blueHQ.y - u.y);
    if (dHq > blueHQ.r + 10) {
      u.angle = Math.atan2(blueHQ.y - u.y, blueHQ.x - u.x);
      u.x += Math.cos(u.angle) * u.spd;
      u.y += Math.sin(u.angle) * u.spd;
    } else {
      money += u.carryGold;
      u.carryGold = 0;
      u.mineTimer = 0;
    }
    return;
  }
  let mine = goldMines.find(m => m.id === u.assignedMineId && m.goldLeft > 0);
  if (!mine) {
    const avail = goldMines.filter(m => m.goldLeft > 0);
    if (!avail.length) return;
    avail.sort((a, b) => dist(u, a) - dist(u, b));
    mine = avail[0];
    u.assignedMineId = mine.id;
  }
  const dMine = Math.hypot(mine.x - u.x, mine.y - u.y);
  if (dMine > mine.r + 8) {
    u.angle = Math.atan2(mine.y - u.y, mine.x - u.x);
    u.x += Math.cos(u.angle) * u.spd;
    u.y += Math.sin(u.angle) * u.spd;
  } else {
    u.mineTimer += dt;
    if (u.mineTimer >= 1.8) {
      u.mineTimer = 0;
      const mined = Math.min(getMineYield(), mine.goldLeft);
      mine.goldLeft -= mined;
      u.carryGold = mined;
    }
  }
}

function updateEnemyMiner(m, dt) {
  if (m.carryGold > 0) {
    const dHq = Math.hypot(redHQ.x - m.x, redHQ.y - m.y);
    if (dHq > redHQ.r + 10) {
      m.angle = Math.atan2(redHQ.y - m.y, redHQ.x - m.x);
      m.x += Math.cos(m.angle) * m.spd;
      m.y += Math.sin(m.angle) * m.spd;
    } else {
      enemyGold += m.carryGold;
      m.carryGold = 0;
      m.mineTimer = 0;
    }
    return;
  }
  let mine = goldMines.find(g => g.id === m.assignedMineId && g.goldLeft > 0);
  if (!mine) {
    const pool = goldMines.filter(g => g.goldLeft > 0 && g.x >= canvas.width * 0.5);
    const src = pool.length ? pool : goldMines.filter(g => g.goldLeft > 0);
    if (!src.length) return;
    src.sort((a, b) => dist(m, a) - dist(m, b));
    mine = src[0];
    m.assignedMineId = mine.id;
  }
  const dMine = Math.hypot(mine.x - m.x, mine.y - m.y);
  if (dMine > mine.r + 8) {
    m.angle = Math.atan2(mine.y - m.y, mine.x - m.x);
    m.x += Math.cos(m.angle) * m.spd;
    m.y += Math.sin(m.angle) * m.spd;
  } else {
    m.mineTimer += dt;
    if (m.mineTimer >= 1.8) {
      m.mineTimer = 0;
      const mined = Math.min(70, mine.goldLeft);
      mine.goldLeft -= mined;
      m.carryGold = mined;
    }
  }
}

function updateAllies(dt) {
  if (!ALLY) return;
  allyTimer += dt;
  if (allyTimer >= 14 && allies.length < 8) {
    allyTimer = 0;
    const r = Math.random();
    spawnAllyUnit(r < 0.25 ? "Xe_Tang" : (r < 0.55 ? "RPG" : "Bo_Binh"));
  }
  allies.forEach(al => {
    if (al.fireCd > 0) al.fireCd -= dt;
    const targets = [...enemies, ...enemyMiners, ...towers.filter(t => t.isEnemy), redHQ];
    let best = null, bestD = Infinity;
    for (const t of targets) {
      const d = dist(al, t);
      if (d < bestD) { bestD = d; best = t; }
    }
    if (!best) return;
    if (bestD > al.rng * 0.85) {
      al.angle = Math.atan2(best.y - al.y, best.x - al.x);
      al.x += Math.cos(al.angle) * al.spd;
      al.y += Math.sin(al.angle) * al.spd;
    } else {
      al.angle = Math.atan2(best.y - al.y, best.x - al.x);
      if (al.fireCd <= 0) {
        al.fireCd = al.rate;
        pushBullet({
          team: "player", ownerId: al.id, x: al.x, y: al.y, angle: al.angle,
          dmg: al.dmg, speed: 9.5, splash: al.id === "RPG" ? 24 : 0,
          targetX: null, targetY: null, life: 75
        });
      }
    }
  });
}

function updateTowers(dt) {
  towers.forEach(t => {
    if (t.fireCd > 0) t.fireCd -= dt;
    let target = null, bestD = Infinity;
    if (!t.isEnemy) {
      for (const en of [...enemies, ...enemyMiners]) {
        if (!isEnemyVisibleToPlayer(en)) continue;
        const d = dist(t, en);
        if (d <= t.rng + en.r && d < bestD) { bestD = d; target = en; }
      }
    } else {
      for (const u of [...units, ...allies, ...fences]) {
        if (!u.isFence && !u.isAlly && !isUnitVisibleToEnemy(u)) continue;
        const d = dist(t, u);
        if (d <= t.rng + u.r && d < bestD) { bestD = d; target = u; }
      }
    }
    if (target) {
      t.angle = Math.atan2(target.y - t.y, target.x - t.x);
      if (t.fireCd <= 0) {
        t.fireCd = t.rate;
        pushBullet({
          team: t.isEnemy ? "enemy" : "player", ownerId: "Tower",
          x: t.x, y: t.y, angle: t.angle, dmg: t.dmg, speed: 11.5,
          splash: 0, targetX: null, targetY: null, life: 75
        });
      }
    }
  });
}

function updateHoveredUnit() {
  hoveredUnit = null;
  if (isPointInMinimap(mousePos.x, mousePos.y)) return;
  let bestDist = Infinity;
  const candidates = [blueHQ, ...goldMines, ...fences, ...units, ...allies, ...towers.filter(t => !t.isEnemy)];
  if (isRevealedToPlayer(redHQ.x, redHQ.y)) candidates.push(redHQ);
  towers.filter(t => t.isEnemy && isRevealedToPlayer(t.x, t.y)).forEach(t => candidates.push(t));
  enemies.forEach(en => { if (isEnemyVisibleToPlayer(en)) candidates.push(en); });
  enemyMiners.forEach(m => { if (isEnemyVisibleToPlayer(m)) candidates.push(m); });
  for (const obj of candidates) {
    const isHit = obj.isFence
      ? hitFenceBox(mousePos.x, mousePos.y, obj, 7)
      : Math.hypot(mousePos.x - obj.x, mousePos.y - obj.y) <= obj.r + 8;
    const d = Math.hypot(mousePos.x - obj.x, mousePos.y - obj.y);
    if (isHit && d < bestDist) { bestDist = d; hoveredUnit = obj; }
  }
}

function syncHudAndButtons() {
  const midCp = strongholds.find(cp => cp.id === "CP_MID");
  document.getElementById("centerIncome").textContent =
    (midCp && midCp.owner === "player") ? `+$${CENTER_INCOME}/s` : "+0/s";
  const pb = document.getElementById("phaseBadge");
  if (prepTimer > 0) {
    pb.textContent = `${prepTimer.toFixed(1)}s`;
    pb.classList.remove("combat");
  } else {
    pb.textContent = "⚔️";
    pb.classList.add("combat");
  }
  const usedPop = getUsedPop();
  document.getElementById("money").textContent = money;
  document.getElementById("pop").textContent = usedPop;
  document.getElementById("blueHqHp").textContent = Math.ceil(blueHQ.hp);
  document.getElementById("redHqHp").textContent = Math.ceil(redHQ.hp);
  document.getElementById("kills").textContent = kills;
  UNIT_DEFS.forEach(def => {
    const btn = document.getElementById("btn_" + def.id);
    const cdEl = document.getElementById("cd_" + def.id);
    const cd = cooldowns[def.id];
    cdEl.style.display = cd > 0 ? "flex" : "none";
    if (cd > 0) cdEl.textContent = cd.toFixed(1) + "s";
    btn.classList.toggle("disabled", money < def.cost || usedPop + def.pop > MAX_POP || cd > 0);
  });
  syncUpgradesUI();
  syncSingleUnitCard();
}

function update(dt) {
  if (gameOver) return;
  if (prepTimer > 0) {
    prepTimer = Math.max(0, prepTimer - dt);
    if (prepTimer === 0) { spawnEnemyWave(); enemyTimer = 0; }
  } else {
    enemyTimer += dt;
    if (enemyTimer >= STAGE.spawn_interval) { enemyTimer = 0; spawnEnemyWave(); }
  }
  updateStrongholds(dt);
  updateStealthStates();
  updateEnemyHqDefense();
  updateAllies(dt);
  updateTowers(dt);
  for (const k in cooldowns) {
    if (cooldowns[k] > 0) cooldowns[k] = Math.max(0, cooldowns[k] - dt);
  }

  units.forEach(u => {
    if (u.id === "Tho_Mo") { updateMinerUnit(u, dt); return; }
    if (u.fireCd > 0) u.fireCd -= dt;
    let nearestTarget = null, bestD = Infinity;
    const allHostiles = [...enemies, ...enemyMiners, ...towers.filter(t => t.isEnemy && isRevealedToPlayer(t.x, t.y))];
    for (const en of allHostiles) {
      if (!en.isTower && !isEnemyVisibleToPlayer(en)) continue;
      const d = dist(u, en);
      if (d < bestD) { bestD = d; nearestTarget = en; }
    }
    const redHqVisible = isRevealedToPlayer(redHQ.x, redHQ.y);
    const distToRedHq = dist(u, redHQ);
    if (!nearestTarget && redHqVisible) { nearestTarget = redHQ; bestD = distToRedHq; }

    if (u.targetX !== null && u.targetY !== null) {
      const dx = u.targetX - u.x, dy = u.targetY - u.y, d = Math.hypot(dx, dy);
      if (d > 4) {
        u.angle = Math.atan2(dy, dx);
        u.x += Math.cos(u.angle) * u.spd;
        u.y += Math.sin(u.angle) * u.spd;
      } else {
        u.targetX = null;
        u.targetY = null;
      }
    } else if (u.stance === "attack") {
      if (nearestTarget && bestD > Math.max(24, u.rng * 0.85)) {
        u.angle = Math.atan2(nearestTarget.y - u.y, nearestTarget.x - u.x);
        u.x += Math.cos(u.angle) * u.spd;
        u.y += Math.sin(u.angle) * u.spd;
      } else if (!nearestTarget && Math.hypot(redHQ.x - 45 - u.x, redHQ.y - u.y) > 30) {
        u.angle = Math.atan2(redHQ.y - u.y, redHQ.x - 45 - u.x);
        u.x += Math.cos(u.angle) * u.spd;
        u.y += Math.sin(u.angle) * u.spd;
      }
    }

    let shootTarget = null, shootDist = Infinity;
    for (const en of allHostiles) {
      if (!en.isTower && !isEnemyVisibleToPlayer(en)) continue;
      const d = dist(u, en);
      if (d <= u.rng + (en.r || 0) * 0.5 && d < shootDist) { shootDist = d; shootTarget = en; }
    }
    if (!shootTarget && redHqVisible && distToRedHq <= u.rng + redHQ.r * 0.6) {
      shootTarget = redHQ;
      shootDist = distToRedHq;
    }
    if (u.rng > 0 && shootTarget && !(u.id === "MLRS" && shootDist < 110)) {
      u.angle = Math.atan2(shootTarget.y - u.y, shootTarget.x - u.x);
      if (u.fireCd <= 0) {
        u.fireCd = u.rate;
        if (u.id === "MLRS") {
          for (let i = 0; i < 4; i++) {
            const jx = shootTarget.x + (Math.random() - 0.5) * 55;
            const jy = shootTarget.y + (Math.random() - 0.5) * 55;
            pushBullet({
              team: "player", ownerId: u.id, x: u.x, y: u.y,
              angle: Math.atan2(jy - u.y, jx - u.x), dmg: u.dmg, speed: 6.5,
              splash: 42, targetX: jx, targetY: jy, life: 80
            });
          }
        } else if (u.id === "Phao_Binh") {
          pushBullet({
            team: "player", ownerId: u.id, x: u.x, y: u.y, angle: u.angle,
            dmg: u.dmg, speed: 17.5, splash: 18, targetX: null, targetY: null,
            life: 70, fastTracer: true
          });
        } else {
          pushBullet({
            team: "player", ownerId: u.id, x: u.x, y: u.y, angle: u.angle,
            dmg: u.dmg, speed: 9.5, splash: u.id === "RPG" ? 28 : 0,
            targetX: null, targetY: null, life: 80
          });
        }
      }
    }
  });

  enemyMiners.forEach(m => updateEnemyMiner(m, dt));

  enemies.forEach((en, idx) => {
    if (en.fireCd > 0) en.fireCd -= dt;
    let nearest = null, bestD = Infinity;
    for (const u of [...units, ...allies, ...fences, ...towers.filter(t => !t.isEnemy)]) {
      if (!u.isTower && !u.isFence && !u.isAlly && !isUnitVisibleToEnemy(u)) continue;
      const d = dist(en, u);
      if (d < bestD) { bestD = d; nearest = u; }
    }
    const distToBlueHq = dist(en, blueHQ);
    if (!nearest || distToBlueHq < bestD) {
      if (distToBlueHq <= en.rng + blueHQ.r * 0.6) { nearest = blueHQ; bestD = distToBlueHq; }
    }
    if (nearest && bestD <= en.rng + (nearest.r || 0) * 0.55) {
      en.angle = Math.atan2(nearest.y - en.y, nearest.x - en.x);
      if (en.fireCd <= 0) {
        en.fireCd = en.rate;
        pushBullet({
          team: "enemy", ownerId: en.id, x: en.x, y: en.y, angle: en.angle,
          dmg: en.dmg, speed: 7.5, splash: en.id === "MLRS" ? 30 : 0,
          targetX: null, targetY: null, life: 80
        });
      }
    } else if (en.guardingHq) {
      const ang = (idx / Math.max(1, enemies.length)) * Math.PI * 2;
      const gx = redHQ.x + Math.cos(ang) * 62;
      const gy = redHQ.y + Math.sin(ang) * 62;
      if (Math.hypot(gx - en.x, gy - en.y) > 5) {
        en.angle = Math.atan2(gy - en.y, gx - en.x);
        en.x += Math.cos(en.angle) * en.spd;
        en.y += Math.sin(en.angle) * en.spd;
      }
    } else {
      const gx = nearest ? nearest.x : blueHQ.x;
      const gy = nearest ? nearest.y : blueHQ.y;
      en.angle = Math.atan2(gy - en.y, gx - en.x);
      en.x += Math.cos(en.angle) * en.spd;
      en.y += Math.sin(en.angle) * en.spd;
    }
  });

  for (let i = bullets.length - 1; i >= 0; i--) {
    const b = bullets[i];
    b.life--;
    b.x += Math.cos(b.angle) * b.speed;
    b.y += Math.sin(b.angle) * b.speed;
    let hit = (b.targetX !== null && Math.hypot(b.x - b.targetX, b.y - b.targetY) < 10);
    if (!hit) {
      if (b.team === "player") {
        hit =
          enemies.some(t => Math.hypot(b.x - t.x, b.y - t.y) <= t.r + 4) ||
          enemyMiners.some(t => Math.hypot(b.x - t.x, b.y - t.y) <= t.r + 4) ||
          towers.some(t => t.isEnemy && Math.hypot(b.x - t.x, b.y - t.y) <= t.r + 4) ||
          Math.hypot(b.x - redHQ.x, b.y - redHQ.y) <= redHQ.r;
      } else {
        hit =
          units.some(t => Math.hypot(b.x - t.x, b.y - t.y) <= t.r + 4) ||
          allies.some(al => Math.hypot(b.x - al.x, b.y - al.y) <= al.r + 4) ||
          fences.some(f => hitFenceBox(b.x, b.y, f, 4)) ||
          towers.some(t => !t.isEnemy && Math.hypot(b.x - t.x, b.y - t.y) <= t.r + 4) ||
          Math.hypot(b.x - blueHQ.x, b.y - blueHQ.y) <= blueHQ.r;
      }
    }
    if (hit) {
      if (b.splash > 0) pushExplosion({ x: b.x, y: b.y, r: b.splash, alpha: 0.85 });
      if (b.team === "player") {
        enemies.forEach(en => {
          if (Math.hypot(en.x - b.x, en.y - b.y) <= (b.splash || en.r + 8)) {
            en.hp -= (b.ownerId === "RPG" && en.id === "Xe_Tang") ? b.dmg * 4 : b.dmg;
          }
        });
        enemyMiners.forEach(m => {
          if (Math.hypot(m.x - b.x, m.y - b.y) <= (b.splash || m.r + 8)) m.hp -= b.dmg;
        });
        towers.forEach(t => {
          if (t.isEnemy && Math.hypot(t.x - b.x, t.y - b.y) <= (b.splash || t.r + 6)) {
            t.hp = Math.max(0, t.hp - b.dmg * 1.3);
          }
        });
        if (Math.hypot(redHQ.x - b.x, redHQ.y - b.y) <= (b.splash || redHQ.r + 6)) {
          redHQ.hp = Math.max(0, redHQ.hp - b.dmg);
        }
      } else {
        units.forEach(u => {
          if (Math.hypot(u.x - b.x, u.y - b.y) <= u.r + 8) {
            u.hp -= (u.id === "Xe_Tang" && b.ownerId === "Bo_Binh") ? 1 : b.dmg;
          }
        });
        allies.forEach(al => {
          if (Math.hypot(al.x - b.x, al.y - b.y) <= al.r + 8) al.hp -= b.dmg;
        });
        fences.forEach(f => {
          const hitF = b.splash > 0 ? Math.hypot(f.x - b.x, f.y - b.y) <= b.splash + 12 : hitFenceBox(b.x, b.y, f, 6);
          if (hitF) f.hp = Math.max(0, f.hp - b.dmg);
        });
        towers.forEach(t => {
          if (!t.isEnemy && Math.hypot(t.x - b.x, t.y - b.y) <= (b.splash || t.r + 6)) {
            t.hp = Math.max(0, t.hp - b.dmg * 1.3);
          }
        });
        if (Math.hypot(blueHQ.x - b.x, blueHQ.y - b.y) <= (b.splash || blueHQ.r + 6)) {
          blueHQ.hp = Math.max(0, blueHQ.hp - b.dmg);
        }
      }
      bullets.splice(i, 1);
      continue;
    }
    if (b.life <= 0 || b.x < 0 || b.x > canvas.width || b.y < 0 || b.y > canvas.height) bullets.splice(i, 1);
  }

  const prevF = fences.length;
  fences = fences.filter(f => {
    if (f.hp <= 0) { pushExplosion({ x: f.x, y: f.y, r: 24, alpha: 0.75 }); return false; }
    return true;
  });
  if (fences.length !== prevF) fogDirty = true;

  const prevU = units.length;
  units = units.filter(u => u.hp > 0);
  if (units.length !== prevU) fogDirty = true;

  allies = allies.filter(al => al.hp > 0);

  const prevT = towers.length;
  towers = towers.filter(t => {
    if (t.hp <= 0) {
      pushExplosion({ x: t.x, y: t.y, r: 44, alpha: 0.95 });
      if (t.isEnemy) money += 60;
      return false;
    }
    return true;
  });
  if (towers.length !== prevT) fogDirty = true;

  enemies = enemies.filter(en => {
    if (en.hp <= 0) { kills++; money += en.id === "Xe_Tang" ? 40 : 15; return false; }
    return true;
  });
  enemyMiners = enemyMiners.filter(m => {
    if (m.hp <= 0) { kills++; money += 15; return false; }
    return true;
  });
  explosions = explosions.filter(ex => { ex.alpha -= dt * 2.5; return ex.alpha > 0; });

  updateHoveredUnit();
  hudTimer += dt;
  if (hudTimer >= 0.1) { hudTimer = 0; syncHudAndButtons(); }
  if (redHQ.hp <= 0) endGame(true);
  else if (blueHQ.hp <= 0) endGame(false);
}

function drawSymmetryAxis() {
  ctx.save();
  ctx.setLineDash([6, 6]);
  ctx.beginPath();
  ctx.moveTo(canvas.width / 2, 10);
  ctx.lineTo(canvas.width / 2, canvas.height - 10);
  ctx.strokeStyle = "rgba(226, 232, 240, 0.22)";
  ctx.lineWidth = 1.5;
  ctx.stroke();
  ctx.restore();
}

function drawGoldMines() {
  goldMines.forEach(m => {
    if (m.goldLeft <= 0) return;
    const glow = ctx.createRadialGradient(m.x, m.y, 4, m.x, m.y, m.r + 12);
    glow.addColorStop(0, "rgba(250, 204, 21, 0.34)");
    glow.addColorStop(1, "rgba(250, 204, 21, 0)");
    ctx.fillStyle = glow;
    ctx.beginPath();
    ctx.arc(m.x, m.y, m.r + 12, 0, Math.PI * 2);
    ctx.fill();

    ctx.beginPath();
    ctx.arc(m.x, m.y, m.r, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(120, 83, 14, 0.55)";
    ctx.fill();
    ctx.strokeStyle = "#FACC15";
    ctx.lineWidth = 2;
    ctx.stroke();

    [[-6, -3, 5], [6, -2, 4.5], [0, 5, 5.5]].forEach(([ox, oy, rad]) => {
      ctx.beginPath();
      ctx.arc(m.x + ox, m.y + oy, rad, 0, Math.PI * 2);
      ctx.fillStyle = "#FDE047";
      ctx.fill();
    });

    ctx.font = "bold 10px system-ui, sans-serif";
    ctx.textAlign = "center";
    ctx.fillStyle = "#FEF08A";
    ctx.fillText(`$${m.goldLeft}`, m.x, m.y - m.r - 6);
  });
}

function drawHideSpots() {
  hideSpots.forEach(h => {
    ctx.save();
    ctx.beginPath();
    ctx.arc(h.x, h.y, h.r, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(22, 101, 52, 0.36)";
    ctx.fill();
    ctx.setLineDash([5, 4]);
    ctx.strokeStyle = "rgba(74, 222, 128, 0.58)";
    ctx.lineWidth = 1.6;
    ctx.stroke();
    ctx.setLineDash([]);

    [[-12, -8, 12], [11, -7, 11], [0, 10, 13]].forEach(([ox, oy, rad]) => {
      ctx.beginPath();
      ctx.arc(h.x + ox, h.y + oy, rad, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(34, 197, 94, 0.24)";
      ctx.fill();
    });

    ctx.font = "bold 10px system-ui, sans-serif";
    ctx.textAlign = "center";
    ctx.fillStyle = "#DCFCE7";
    ctx.fillText("Ẩn nấp", h.x, h.y + 3);
    ctx.restore();
  });
}

function drawFences() {
  pendingFences.forEach(p => {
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
    ctx.fillText(`${Math.round(p.progress)}%`, p.x, p.y - p.halfH - 5);
    ctx.restore();
  });
  fences.forEach(f => {
    if (hoveredUnit === f) {
      ctx.strokeStyle = "#FDE047";
      ctx.lineWidth = 2;
      ctx.strokeRect(f.x - f.halfW - 3, f.y - f.halfH - 3, (f.halfW + 3) * 2, (f.halfH + 3) * 2);
    }
    ctx.fillStyle = "#334155";
    ctx.strokeStyle = "#94A3B8";
    ctx.lineWidth = 2;
    ctx.fillRect(f.x - f.halfW, f.y - f.halfH, f.halfW * 2, f.halfH * 2);
    ctx.strokeRect(f.x - f.halfW, f.y - f.halfH, f.halfW * 2, f.halfH * 2);
    ctx.strokeStyle = "#38BDF8";
    ctx.lineWidth = 2;
    if (f.orientation === "horizontal") {
      for (let px = -f.halfW + 6; px <= f.halfW - 6; px += 8) {
        ctx.beginPath();
        ctx.moveTo(f.x + px, f.y - f.halfH + 2);
        ctx.lineTo(f.x + px, f.y + f.halfH - 2);
        ctx.stroke();
      }
    } else {
      for (let py = -f.halfH + 6; py <= f.halfH - 6; py += 8) {
        ctx.beginPath();
        ctx.moveTo(f.x - f.halfW + 2, f.y + py);
        ctx.lineTo(f.x + f.halfW - 2, f.y + py);
        ctx.stroke();
      }
    }
    const w = f.orientation === "horizontal" ? 42 : 34;
    const pct = Math.max(0, f.hp / f.maxHp);
    ctx.fillStyle = "rgba(0,0,0,0.75)";
    ctx.fillRect(f.x - w / 2, f.y - f.halfH - 7, w, 4);
    ctx.fillStyle = "#38BDF8";
    ctx.fillRect(f.x - w / 2, f.y - f.halfH - 7, w * pct, 4);
  });
  if (placingFence && mousePos.x >= 0 && mousePos.y >= 0 && !isPointInMinimap(mousePos.x, mousePos.y)) {
    const dims = getFenceDims(fenceOrientation);
    ctx.save();
    ctx.fillStyle = "rgba(56, 189, 248, 0.25)";
    ctx.strokeStyle = "#38BDF8";
    ctx.lineWidth = 2;
    ctx.setLineDash([5, 4]);
    ctx.fillRect(mousePos.x - dims.halfW, mousePos.y - dims.halfH, dims.halfW * 2, dims.halfH * 2);
    ctx.strokeRect(mousePos.x - dims.halfW, mousePos.y - dims.halfH, dims.halfW * 2, dims.halfH * 2);
    ctx.restore();
  }
}

function drawTowers() {
  towers.forEach(t => {
    if (t.isEnemy && !isRevealedToPlayer(t.x, t.y)) return;
    const isBlue = !t.isEnemy;
    if (hoveredUnit === t) {
      ctx.beginPath();
      ctx.arc(t.x, t.y, t.r + 7, 0, Math.PI * 2);
      ctx.strokeStyle = "#FDE047";
      ctx.lineWidth = 2;
      ctx.stroke();
    }
    ctx.beginPath();
    ctx.arc(t.x, t.y, t.r, 0, Math.PI * 2);
    ctx.fillStyle = isBlue ? "#1E3A8A" : FACTION_DARK;
    ctx.fill();
    ctx.strokeStyle = isBlue ? "#60A5FA" : FACTION_COLOR;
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
    ctx.fillStyle = isBlue ? "#38BDF8" : FACTION_COLOR;
    ctx.fillRect(t.x - w / 2, t.y - t.r - 11, w * pct, 5);
  });
}

function drawHQ(hq) {
  const isBlue = !hq.isEnemy;
  if (hoveredUnit === hq) {
    ctx.beginPath();
    ctx.arc(hq.x, hq.y, hq.r + 7, 0, Math.PI * 2);
    ctx.strokeStyle = "#FDE047";
    ctx.lineWidth = 2;
    ctx.stroke();
  }
  ctx.fillStyle = isBlue ? "#1D4ED8" : FACTION_DARK;
  ctx.strokeStyle = isBlue ? "#60A5FA" : FACTION_COLOR;
  ctx.lineWidth = 3;
  ctx.fillRect(hq.x - hq.r * 0.78, hq.y - hq.r * 0.78, hq.r * 1.56, hq.r * 1.56);
  ctx.strokeRect(hq.x - hq.r * 0.78, hq.y - hq.r * 0.78, hq.r * 1.56, hq.r * 1.56);
  ctx.font = "bold 11px system-ui, sans-serif";
  ctx.textAlign = "center";
  ctx.fillStyle = "#F8FAFC";
  ctx.fillText(isBlue ? "NHÀ CHÍNH TA" : `NHÀ CHÍNH (${FACTION_NAME.toUpperCase()})`, hq.x, hq.y - hq.r - 14);
  const w = 68, pct = Math.max(0, hq.hp / hq.maxHp);
  ctx.fillStyle = "rgba(0,0,0,0.75)";
  ctx.fillRect(hq.x - w / 2, hq.y - hq.r - 10, w, 6);
  ctx.fillStyle = isBlue ? "#38BDF8" : FACTION_COLOR;
  ctx.fillRect(hq.x - w / 2, hq.y - hq.r - 10, w * pct, 6);
}

function drawStrongholds() {
  const pulse = (performance.now() * 0.0012) % 1;
  strongholds.forEach(cp => {
    let ringColor = "rgba(148, 163, 184, 0.55)", fillColor = "rgba(148, 163, 184, 0.09)";
    if (cp.owner === "player") { ringColor = "#38BDF8"; fillColor = "rgba(56, 189, 248, 0.16)"; }
    else if (cp.owner === "enemy") { ringColor = FACTION_COLOR; fillColor = "rgba(239, 68, 68, 0.14)"; }

    if (cp.id === "CP_MID") {
      ctx.beginPath();
      ctx.arc(cp.x, cp.y, cp.r * (0.45 + pulse * 0.65), 0, Math.PI * 2);
      ctx.strokeStyle = cp.owner === "player"
        ? `rgba(56, 189, 248, ${(1 - pulse) * 0.5})`
        : `rgba(250, 204, 21, ${(1 - pulse) * 0.45})`;
      ctx.lineWidth = 2;
      ctx.stroke();
    }

    ctx.beginPath();
    ctx.arc(cp.x, cp.y, cp.r, 0, Math.PI * 2);
    ctx.fillStyle = fillColor;
    ctx.fill();
    ctx.strokeStyle = ringColor;
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.font = "bold 11px system-ui, sans-serif";
    ctx.textAlign = "center";
    ctx.fillStyle = cp.id === "CP_MID" ? "#FEF08A" : "#E2E8F0";
    ctx.fillText(cp.name, cp.x, cp.y - cp.r - 8);
    const barW = 46, barH = 4;
    ctx.fillStyle = "rgba(15, 23, 42, 0.85)";
    ctx.fillRect(cp.x - barW / 2, cp.y + 16, barW, barH);
    if (cp.progress > 0) {
      ctx.fillStyle = "#38BDF8";
      ctx.fillRect(cp.x - barW / 2, cp.y + 16, barW * (cp.progress / 100), barH);
    } else if (cp.progress < 0) {
      ctx.fillStyle = FACTION_COLOR;
      ctx.fillRect(cp.x - barW / 2, cp.y + 16, barW * (Math.abs(cp.progress) / 100), barH);
    }
  });
}

function drawAlly(al) {
  ctx.save();
  ctx.translate(al.x, al.y);
  if (hoveredUnit === al) {
    ctx.beginPath();
    ctx.arc(0, 0, al.r + 7, 0, Math.PI * 2);
    ctx.strokeStyle = "#FDE047";
    ctx.lineWidth = 2;
    ctx.stroke();
  }
  ctx.rotate(al.angle);
  ctx.fillStyle = ALLY_COLOR;
  ctx.strokeStyle = ALLY_DARK;
  ctx.lineWidth = 2;
  if (al.id === "Xe_Tang") {
    ctx.fillStyle = "#0F172A";
    ctx.fillRect(-al.r, -al.r * 0.85, al.r * 2, 4);
    ctx.fillRect(-al.r, al.r * 0.85 - 4, al.r * 2, 4);
    ctx.fillStyle = ALLY_COLOR;
    ctx.fillRect(-al.r + 2, -al.r * 0.7, al.r * 2 - 4, al.r * 1.4);
    ctx.strokeRect(-al.r + 2, -al.r * 0.7, al.r * 2 - 4, al.r * 1.4);
    ctx.beginPath();
    ctx.arc(0, 0, al.r * 0.52, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#F8FAFC";
    ctx.fillRect(0, -3, al.r + 10, 6);
  } else {
    ctx.beginPath();
    ctx.arc(0, 0, al.r, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#F8FAFC";
    ctx.fillRect(0, -2, al.r + (al.id === "RPG" ? 9 : 6), 4);
  }
  ctx.restore();
  const w = al.r * 2.2, pct = Math.max(0, al.hp / al.maxHp);
  ctx.fillStyle = "rgba(0,0,0,0.6)";
  ctx.fillRect(al.x - w / 2, al.y - al.r - 10, w, 4);
  ctx.fillStyle = ALLY_COLOR;
  ctx.fillRect(al.x - w / 2, al.y - al.r - 10, w * pct, 4);
}

function drawUnit(u, isEnemy) {
  ctx.save();
  ctx.translate(u.x, u.y);
  if (u.hidden) ctx.globalAlpha = 0.42;
  if (hoveredUnit === u) {
    ctx.beginPath();
    ctx.arc(0, 0, u.r + 8, 0, Math.PI * 2);
    ctx.strokeStyle = isEnemy ? FACTION_LIGHT : "#BAE6FD";
    ctx.lineWidth = 2;
    ctx.stroke();
  }
  if (!isEnemy && u.selected) {
    ctx.beginPath();
    ctx.arc(0, 0, u.r + 6, 0, Math.PI * 2);
    ctx.strokeStyle = u.stance === "defend" ? "#38BDF8" : "#60A5FA";
    ctx.lineWidth = 2;
    ctx.stroke();
  }
  ctx.rotate(u.angle);
  if (isEnemy) {
    ctx.fillStyle = FACTION_COLOR;
    ctx.strokeStyle = FACTION_DARK;
    ctx.lineWidth = 2;
    if (u.isMiner) {
      ctx.beginPath(); ctx.arc(0, 0, u.r - 1, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#FACC15"; ctx.beginPath(); ctx.arc(0, 0, 5, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = FACTION_LIGHT; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(4, -7); ctx.lineTo(11, 0); ctx.lineTo(4, 7); ctx.stroke();
    } else if (u.id === "Xe_Tang") {
      ctx.fillRect(-u.r, -u.r * 0.85, u.r * 2, u.r * 1.7);
      ctx.strokeRect(-u.r, -u.r * 0.85, u.r * 2, u.r * 1.7);
      ctx.fillRect(0, -3, u.r + 9, 6);
      ctx.beginPath(); ctx.arc(0, 0, u.r * 0.55, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    } else if (u.id === "MLRS") {
      ctx.fillRect(-u.r, -u.r * 0.75, u.r * 2, u.r * 1.5);
      ctx.strokeRect(-u.r, -u.r * 0.75, u.r * 2, u.r * 1.5);
      ctx.fillStyle = FACTION_DARK;
      ctx.fillRect(-u.r + 3, -u.r * 0.55, u.r * 1.1, u.r * 1.1);
    } else {
      ctx.beginPath(); ctx.arc(0, 0, u.r, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#22272c";
      ctx.fillRect(0, -2, u.id === "RPG" ? u.r + 10 : u.r + 6, 4);
    }
  } else {
    ctx.fillStyle = u.color;
    ctx.strokeStyle = "#0F172A";
    ctx.lineWidth = 2;
    if (u.id === "Tho_Mo") {
      ctx.beginPath(); ctx.arc(0, 0, u.r - 1, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = u.accent; ctx.beginPath(); ctx.arc(0, 0, 5, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = "#FACC15"; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(4, -7); ctx.lineTo(11, 0); ctx.lineTo(4, 7); ctx.stroke();
    } else if (u.id === "Phao_Binh") {
      ctx.fillStyle = "#0F172A";
      ctx.fillRect(-u.r + 1, -u.r * 0.72, u.r * 1.8, 3.5);
      ctx.fillRect(-u.r + 1, u.r * 0.72 - 3.5, u.r * 1.8, 3.5);
      ctx.fillStyle = u.color;
      ctx.fillRect(-u.r + 2, -u.r * 0.55, u.r * 1.4, u.r * 1.1);
      ctx.strokeRect(-u.r + 2, -u.r * 0.55, u.r * 1.4, u.r * 1.1);
      ctx.fillStyle = u.accent;
      ctx.fillRect(0, -2.5, u.r + 13, 5);
      ctx.strokeRect(0, -2.5, u.r + 13, 5);
    } else if (u.id === "Bo_Binh") {
      ctx.beginPath(); ctx.arc(-3, 0, u.r - 2, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = u.accent; ctx.beginPath(); ctx.arc(1, 0, u.r - 2, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#1E293B"; ctx.fillRect(4, -1.5, u.r + 5, 3);
    } else if (u.id === "UAV") {
      ctx.lineWidth = 2.5; ctx.strokeStyle = u.accent;
      ctx.beginPath(); ctx.moveTo(-u.r, -u.r); ctx.lineTo(u.r, u.r); ctx.moveTo(u.r, -u.r); ctx.lineTo(-u.r, u.r); ctx.stroke();
      ctx.strokeStyle = "rgba(147, 197, 253, 0.4)";
      [-u.r, u.r].forEach(cx => { [-u.r, u.r].forEach(cy => { ctx.beginPath(); ctx.arc(cx, cy, 5, 0, Math.PI * 2); ctx.stroke(); }); });
      ctx.fillStyle = u.color; ctx.beginPath(); ctx.arc(0, 0, 5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#00E5FF"; ctx.beginPath(); ctx.arc(3, 0, 2, 0, Math.PI * 2); ctx.fill();
    } else if (u.id === "RPG") {
      ctx.beginPath(); ctx.arc(-2, 0, u.r - 1, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#1E3A8A"; ctx.fillRect(-2, 2.5, u.r + 4, 4); ctx.strokeRect(-2, 2.5, u.r + 4, 4);
      ctx.fillStyle = u.accent;
      ctx.beginPath(); ctx.moveTo(u.r + 2, 1); ctx.lineTo(u.r + 8, 4.5); ctx.lineTo(u.r + 2, 8); ctx.closePath(); ctx.fill(); ctx.stroke();
    } else if (u.id === "Ban_Tia") {
      ctx.strokeStyle = "#1E293B"; ctx.fillStyle = "#1D4ED8";
      ctx.beginPath(); ctx.arc(-2, 0, u.r - 1, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#0F172A"; ctx.fillRect(0, -1.5, u.r + 14, 3);
      ctx.fillStyle = u.accent; ctx.fillRect(4, -3.5, 6, 2.5);
    } else if (u.id === "Xe_Tang") {
      ctx.fillStyle = "#0F172A";
      ctx.fillRect(-u.r, -u.r * 0.85, u.r * 2, 4);
      ctx.fillRect(-u.r, u.r * 0.85 - 4, u.r * 2, 4);
      ctx.fillStyle = u.color;
      ctx.fillRect(-u.r + 2, -u.r * 0.7, u.r * 2 - 4, u.r * 1.4);
      ctx.strokeRect(-u.r + 2, -u.r * 0.7, u.r * 2 - 4, u.r * 1.4);
      ctx.fillStyle = u.accent;
      ctx.beginPath(); ctx.arc(0, 0, u.r * 0.55, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#1E3A8A";
      ctx.fillRect(0, -3.5, u.r + 11, 7);
      ctx.strokeRect(0, -3.5, u.r + 11, 7);
    } else if (u.id === "MLRS") {
      ctx.fillStyle = "#0F172A";
      ctx.fillRect(-u.r, -u.r * 0.75, u.r * 2, u.r * 1.5);
      ctx.strokeRect(-u.r, -u.r * 0.75, u.r * 2, u.r * 1.5);
      ctx.fillStyle = u.accent;
      ctx.fillRect(u.r - 8, -u.r * 0.6, 7, u.r * 1.2);
      ctx.strokeRect(u.r - 8, -u.r * 0.6, 7, u.r * 1.2);
      ctx.fillStyle = u.color;
      ctx.fillRect(-u.r + 3, -u.r * 0.55, u.r * 1.2, u.r * 1.1);
      ctx.strokeRect(-u.r + 3, -u.r * 0.55, u.r * 1.2, u.r * 1.1);
      ctx.fillStyle = "#0F172A";
      for (let ox = -u.r + 5; ox <= -u.r + 14; ox += 4) {
        for (let oy = -u.r * 0.35; oy <= u.r * 0.35; oy += 5) {
          ctx.beginPath(); ctx.arc(ox, oy, 1.2, 0, Math.PI * 2); ctx.fill();
        }
      }
    }
  }
  ctx.restore();
  if (u.carryGold > 0) {
    ctx.beginPath(); ctx.arc(u.x, u.y - u.r - 15, 3.5, 0, Math.PI * 2); ctx.fillStyle = "#FACC15"; ctx.fill();
  } else if (!isEnemy && u.stance === "defend") {
    ctx.beginPath(); ctx.arc(u.x, u.y - u.r - 15, 2.5, 0, Math.PI * 2); ctx.fillStyle = "#38BDF8"; ctx.fill();
  }
  const w = u.r * 2.2, pct = Math.max(0, u.hp / u.maxHp);
  ctx.fillStyle = "rgba(0,0,0,0.6)";
  ctx.fillRect(u.x - w / 2, u.y - u.r - 10, w, 4);
  ctx.fillStyle = isEnemy ? FACTION_COLOR : "#38BDF8";
  ctx.fillRect(u.x - w / 2, u.y - u.r - 10, w * pct, 4);
}

function buildFogSignature() {
  return `${strongholds.map(c => c.owner).join(",")}#${towers.filter(t => !t.isEnemy).map(t => t.id).join(",")}#${fences.map(f => `${Math.round(f.x)}_${Math.round(f.y)}`).join("|")}#${units.map(u => `${Math.round(u.x / 6)}_${Math.round(u.y / 6)}_${u.vision}`).join("|")}`;
}

function drawFogOfWar() {
  const sig = buildFogSignature();
  if (fogDirty || sig !== lastFogSignature) {
    lastFogSignature = sig;
    fogDirty = false;
    fogCtx.globalCompositeOperation = "source-over";
    fogCtx.clearRect(0, 0, fogCanvas.width, fogCanvas.height);
    fogCtx.fillStyle = "rgba(9, 14, 22, 0.36)";
    fogCtx.fillRect(0, 0, fogCanvas.width, fogCanvas.height);
    fogCtx.globalCompositeOperation = "destination-out";
    fogCtx.fillStyle = "#000";
    const rev = (x, y, r) => {
      fogCtx.beginPath();
      fogCtx.arc(x, y, r, 0, Math.PI * 2);
      fogCtx.fill();
    };
    rev(blueHQ.x, blueHQ.y, blueHQ.vision);
    towers.forEach(t => { if (!t.isEnemy) rev(t.x, t.y, t.rng + 35); });
    strongholds.forEach(cp => { if (cp.owner === "player") rev(cp.x, cp.y, cp.r + 105); });
    fences.forEach(f => rev(f.x, f.y, 130));
    units.forEach(u => rev(u.x, u.y, u.vision));
    allies.forEach(al => rev(al.x, al.y, 185));
  }
  ctx.drawImage(fogCanvas, 0, 0);
}

function drawMinimap() {
  const r = getMinimapRect(), sx = r.w / canvas.width, sy = r.h / canvas.height;
  ctx.save();
  ctx.drawImage(terrainCanvas, r.x, r.y, r.w, r.h);
  miniFogCtx.globalCompositeOperation = "source-over";
  miniFogCtx.clearRect(0, 0, miniFogCanvas.width, miniFogCanvas.height);
  miniFogCtx.fillStyle = "rgba(7, 11, 18, 0.42)";
  miniFogCtx.fillRect(0, 0, miniFogCanvas.width, miniFogCanvas.height);
  miniFogCtx.globalCompositeOperation = "destination-out";
  miniFogCtx.fillStyle = "#000";
  const revM = (x, y, rad) => {
    miniFogCtx.beginPath();
    miniFogCtx.arc(x * sx, y * sy, Math.max(4, rad * sx), 0, Math.PI * 2);
    miniFogCtx.fill();
  };
  revM(blueHQ.x, blueHQ.y, blueHQ.vision);
  towers.forEach(t => { if (!t.isEnemy) revM(t.x, t.y, t.rng + 35); });
  strongholds.forEach(cp => { if (cp.owner === "player") revM(cp.x, cp.y, cp.r + 105); });
  fences.forEach(f => revM(f.x, f.y, 130));
  units.forEach(u => revM(u.x, u.y, u.vision));
  allies.forEach(al => revM(al.x, al.y, 185));
  ctx.drawImage(miniFogCanvas, r.x, r.y);

  strongholds.forEach(cp => {
    ctx.beginPath();
    ctx.arc(r.x + cp.x * sx, r.y + cp.y * sy, Math.max(3, cp.r * sx * 0.6), 0, Math.PI * 2);
    ctx.strokeStyle = cp.owner === "player" ? "#38BDF8" : (cp.owner === "enemy" ? FACTION_COLOR : "rgba(148,163,184,0.5)");
    ctx.lineWidth = 1.2;
    ctx.stroke();
  });
  goldMines.forEach(m => {
    if (m.goldLeft > 0) {
      ctx.fillStyle = "#FACC15";
      ctx.fillRect(r.x + m.x * sx - 1.5, r.y + m.y * sy - 1.5, 3, 3);
    }
  });
  fences.forEach(f => {
    ctx.fillStyle = "#94A3B8";
    ctx.fillRect(r.x + f.x * sx - 1.5, r.y + f.y * sy - 2.5, 3, 5);
  });
  ctx.fillStyle = "#3B82F6";
  ctx.fillRect(r.x + blueHQ.x * sx - 4, r.y + blueHQ.y * sy - 4, 8, 8);
  if (isRevealedToPlayer(redHQ.x, redHQ.y)) {
    ctx.fillStyle = FACTION_COLOR;
    ctx.fillRect(r.x + redHQ.x * sx - 4, r.y + redHQ.y * sy - 4, 8, 8);
  }
  towers.forEach(t => {
    if (t.isEnemy && !isRevealedToPlayer(t.x, t.y)) return;
    ctx.fillStyle = t.isEnemy ? FACTION_LIGHT : "#60A5FA";
    ctx.beginPath(); ctx.arc(r.x + t.x * sx, r.y + t.y * sy, 2.5, 0, Math.PI * 2); ctx.fill();
  });
  allies.forEach(al => {
    ctx.fillStyle = ALLY_COLOR;
    ctx.beginPath(); ctx.arc(r.x + al.x * sx, r.y + al.y * sy, 2.3, 0, Math.PI * 2); ctx.fill();
  });
  enemies.forEach(en => {
    if (!isEnemyVisibleToPlayer(en)) return;
    ctx.fillStyle = FACTION_COLOR;
    ctx.beginPath(); ctx.arc(r.x + en.x * sx, r.y + en.y * sy, 2.3, 0, Math.PI * 2); ctx.fill();
  });
  units.forEach(u => {
    ctx.fillStyle = u.selected ? "#FDE047" : "#38BDF8";
    ctx.beginPath(); ctx.arc(r.x + u.x * sx, r.y + u.y * sy, u.selected ? 3 : 2.3, 0, Math.PI * 2); ctx.fill();
  });
  ctx.strokeStyle = "#38BDF8";
  ctx.lineWidth = 1.5;
  ctx.strokeRect(r.x, r.y, r.w, r.h);
  ctx.font = "bold 9px system-ui, sans-serif";
  ctx.textAlign = "left";
  ctx.fillStyle = "#BAE6FD";
  ctx.fillText("BẢN ĐỒ NHỎ", r.x + 5, r.y + 11);
  ctx.restore();
}

function drawHoverTooltip() {
  if (!hoveredUnit) return;
  const u = hoveredUnit;
  let titleText = u.name, hpText = "", extraText = "";
  if (u.goldLeft !== undefined) {
    hpText = `Trữ lượng: $${u.goldLeft} / $${u.maxGold}`;
    extraText = "Chuột phải Thợ Mỏ để chỉ định đào";
  } else {
    hpText = `Máu: ${Math.ceil(u.hp)} / ${u.maxHp}`;
    if (u.isFence) extraText = `${u.name} • Chắn đường & chịu đòn`;
    else if (u.isTower) extraText = u.isEnemy ? `Trụ ${FACTION_NAME} • Phá hủy (+$60)` : "Trụ Thủ Phe Xanh";
    else if (u.isAlly) extraText = `Đồng minh ${ALLY_NAME} • Tự hỗ trợ`;
    else if (u.isMiner) extraText = u.carryGold > 0 ? `Thợ Mỏ • Chở $${u.carryGold} vàng` : `Thợ Mỏ ${FACTION_NAME}`;
    else if (u.isEnemy) extraText = u.guardingHq ? `${FACTION_NAME} • Thủ Nhà Chính` : FACTION_NAME;
    else extraText = u.id === "Tho_Mo"
      ? (u.buildTarget ? "Đang dựng Hàng Rào" : (u.carryGold > 0 ? `Chở $${u.carryGold} vàng` : "Khai thác vàng"))
      : (u.stance === "defend" ? "Phòng Thủ" : "Tấn Công");
    if (u.hidden) extraText += " • Ẩn nấp";
    if (u.id === "HQ_BLUE" || u.id === "HQ_RED") extraText = "Công trình trọng yếu";
  }
  const boxW = 232, boxH = 52;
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
}

function render() {
  ctx.drawImage(terrainCanvas, 0, 0);
  drawSymmetryAxis();
  drawHideSpots();
  drawGoldMines();
  drawStrongholds();
  drawFences();
  drawTowers();
  drawHQ(blueHQ);
  drawHQ(redHQ);
  units.forEach(u => {
    if (u.selected && u.targetX !== null) {
      ctx.beginPath(); ctx.arc(u.targetX, u.targetY, 4, 0, Math.PI * 2);
      ctx.fillStyle = "#60A5FA"; ctx.fill();
    }
    drawUnit(u, false);
  });
  allies.forEach(al => drawAlly(al));
  enemies.forEach(en => { if (isEnemyVisibleToPlayer(en)) drawUnit(en, true); });
  enemyMiners.forEach(m => { if (isEnemyVisibleToPlayer(m)) drawUnit(m, true); });
  bullets.forEach(b => {
    if (b.team === "enemy" && !isRevealedToPlayer(b.x, b.y)) return;
    if (b.fastTracer) {
      ctx.strokeStyle = "#7DD3FC"; ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(b.x, b.y);
      ctx.lineTo(b.x - Math.cos(b.angle) * 20, b.y - Math.sin(b.angle) * 20);
      ctx.stroke();
    } else {
      ctx.beginPath();
      ctx.arc(b.x, b.y, b.splash > 0 ? 4.5 : 3, 0, Math.PI * 2);
      ctx.fillStyle = b.team === "player" ? "#60A5FA" : FACTION_COLOR;
      ctx.fill();
    }
  });
  explosions.forEach(ex => {
    ctx.beginPath();
    ctx.arc(ex.x, ex.y, ex.r * (1.2 - ex.alpha * 0.2), 0, Math.PI * 2);
    ctx.strokeStyle = `rgba(147, 197, 253, ${ex.alpha})`;
    ctx.lineWidth = 2;
    ctx.stroke();
  });
  drawFogOfWar();
  drawMinimap();
  if (dragBox) {
    const x = Math.min(dragBox.startX, dragBox.curX);
    const y = Math.min(dragBox.startY, dragBox.curY);
    ctx.fillStyle = "rgba(56, 189, 248, 0.15)";
    ctx.strokeStyle = "#38BDF8";
    ctx.lineWidth = 1.5;
    ctx.fillRect(x, y, Math.abs(dragBox.curX - dragBox.startX), Math.abs(dragBox.curY - dragBox.startY));
    ctx.strokeRect(x, y, Math.abs(dragBox.curX - dragBox.startX), Math.abs(dragBox.curY - dragBox.startY));
  }
  drawHoverTooltip();
}

let last = performance.now();
function loop(now) {
  const dt = Math.min(0.05, (now - last) / 1000);
  last = now;
  update(dt);
  render();
  requestAnimationFrame(loop);
}
resetGame();
requestAnimationFrame(loop);
</script>
</body>
</html>
"""

html_game = (
    html_template
    .replace("__UNIT_JSON__", unit_json)
    .replace("__STAGE_JSON__", stage_json)
    .replace("__ALLY_JSON__", ally_json)
    .replace("__TECH_LV_JSON__", tech_lv_json)
    .replace("__MAX_POP__", str(MAX_POP))
    .replace("__MAX_ENEMY_POP__", str(MAX_ENEMY_POP))
    .replace("__MAX_UPGRADE_LV__", str(MAX_UPGRADE_LV))
    .replace("__CENTER_INCOME__", str(CENTER_CP_INCOME_PER_SEC))
    .replace("__PREP_DURATION__", str(PREP_DURATION))
)

components.html(html_game, height=960, scrolling=True)
