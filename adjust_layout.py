import json
import copy

with open('/home/ubuntu/.cursor/projects/workspace/uploads/E1-4F-Seats-Status-layout_22bd.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Work on topic 0 (the main one)
topic = data['topics'][0]
children = topic['components'][0]['children']  # children of 底图

# Helper to find component by name
def find_by_name(components, name):
    for c in components:
        if c.get('name') == name:
            return c
    return None

def find_by_id(components, cid):
    for c in components:
        if c.get('id') == cid:
            return c
    return None

# ─────────────────────────────────────────────────────────────────────────────
# LAYOUT PLAN (1920 × 1080 canvas, all values in px)
#   Top padding: 16
#   Header  (标题区):          y=16,  h=72
#   gap: 12
#   Stats row:                  y=100, h=106
#   gap: 12
#   Middle charts row:          y=218, h=324
#   gap: 12
#   Floor Plan:                 y=554, h=510
#   Bottom padding: 16  → total = 16+72+12+106+12+324+12+510+16 = 1080 ✓
# ─────────────────────────────────────────────────────────────────────────────

# ── 1. Header (标题区) – keep y=16, h=72, inner unchanged ──────────────────
header = find_by_name(children, '标题区')
header['position']['y'] = 16
header['position']['h'] = 72  # already 72

# ── 2. Stat cards – move y from 104→100, shrink h 118→106 ─────────────────
NEW_STAT_Y = 100
NEW_STAT_H = 106

stat_names = ['工位总数', '已使用工位', '未使用工位']
for name in stat_names:
    card = find_by_name(children, name)
    card['position']['y'] = NEW_STAT_Y
    card['position']['height'] = NEW_STAT_H

    # Adjust inner children to fit h=106
    # Label (标签): y=9→9, h=35.56→26
    # Chart (图表/big number): y=25.6→26, h=35.56→38
    # English (英文): y=62→74, h=50→26
    for child in card.get('children', []):
        n = child.get('name', '')
        pos = child['position']
        if n == '标签':
            pos['y'] = 9
            pos['height'] = 26
        elif n == '英文':
            pos['y'] = 74
            pos['height'] = 26
        elif n == '图表':
            pos['y'] = 26
            pos['height'] = 38

# ── 3. 工位使用概况 – move y 238→218, grow h 293→324 ─────────────────────
NEW_MID_Y = 218
NEW_MID_H = 324
DELTA_H = NEW_MID_H - 293  # +31

left_panel = find_by_name(children, '工位使用概况')
left_panel['position']['y'] = NEW_MID_Y
left_panel['position']['height'] = NEW_MID_H

# Inner: 使用率 (y=0, h=96) stays; 工位使用情况 (y=96, h=197→228)
for child in left_panel.get('children', []):
    n = child.get('name', '')
    if n == '工位使用情况':
        child['position']['height'] = 197 + DELTA_H  # 228
        # Inside: 面板标题 stays; 各楼组工位使用情况内容 h=145→176
        for gc in child.get('children', []):
            gn = gc.get('name', '')
            if gn == '各楼组工位使用情况内容':
                gc['position']['height'] = 145 + DELTA_H  # 176
                # Inside: 工位使用饼图 h=141→172
                for ggc in gc.get('children', []):
                    if ggc.get('name') == '工位使用饼图':
                        ggc['position']['height'] = 141 + DELTA_H  # 172

# ── 4. 各学域工位使用情况 – move y 238→218, grow h 293→324 ────────────────
right_panel = find_by_name(children, '各学域工位使用情况')
right_panel['position']['y'] = NEW_MID_Y
right_panel['position']['height'] = NEW_MID_H

# Inner: 面板标题 stays; 各学域工位使用情况内容 h=231→262; 学域详细表 h=269→300
for child in right_panel.get('children', []):
    n = child.get('name', '')
    if n == '各学域工位使用情况内容':
        child['position']['height'] = 231 + DELTA_H  # 262
        for gc in child.get('children', []):
            if gc.get('name') == '学域工位柱状图':
                gc['position']['height'] = 226 + DELTA_H  # 257
    elif n == '学域详细表':
        child['position']['height'] = 269 + DELTA_H  # 300
        # Grow each inner chart (SYSH, SOCH, INFH, FUNH)
        for gc in child.get('children', []):
            gn = gc.get('name', '')
            pos = gc['position']
            if gn in ('SYSH', 'SOCH', 'INFH', 'FUNH'):
                pos['height'] = round(pos['height'] + DELTA_H, 2)
            # 下拉选择 stays

# ── 5. Floor Plan – move y 547→554, shrink h 516→510; children UNCHANGED ──
floor_plan = find_by_name(children, 'Floor Plan')
floor_plan['position']['y'] = 554
floor_plan['position']['height'] = 510

# ── 6. Verify totals ──────────────────────────────────────────────────────
header_y   = header['position']['y']
header_h   = header['position']['height']
stats_y    = NEW_STAT_Y
stats_h    = NEW_STAT_H
mid_y      = left_panel['position']['y']
mid_h      = left_panel['position']['height']
fp_y       = floor_plan['position']['y']
fp_h       = floor_plan['position']['height']

print(f"Header:     y={header_y}, h={header_h},  bottom={header_y+header_h}")
print(f"Stats:      y={stats_y}, h={stats_h}, bottom={stats_y+stats_h}")
print(f"Middle:     y={mid_y}, h={mid_h},  bottom={mid_y+mid_h}")
print(f"Floor Plan: y={fp_y}, h={fp_h},  bottom={fp_y+fp_h}")
print(f"Canvas: 1920x1080,  floor plan bottom + margin = {fp_y+fp_h} + {1080-(fp_y+fp_h)} = 1080")

# Save
out_path = '/workspace/E1-4F-Seats-Status-layout_optimized.json'
with open(out_path, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print(f"\nSaved to: {out_path}")
