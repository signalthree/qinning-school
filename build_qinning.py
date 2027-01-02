"""秦宁中学低模 - Blender 建模脚本
运行: blender -b --python build_qinning.py
坐标: X=东西(右为东), Y=南北(正为北/校内), Z=上。单位: 米(近似比例, 非测绘)
校门在南侧 (Y 负), 主楼居中, 钟楼在西南, 操场在东, 教学楼群在北。
"""
import bpy, math, os

# 清空场景
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for coll in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
    pass

def mat(name, rgb, rough=0.85):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    return m

RED   = mat("红砖", (0.42, 0.10, 0.07))
WHITE = mat("白墙", (0.92, 0.92, 0.90))
ROOF  = mat("灰屋顶", (0.45, 0.46, 0.48))
GLASS = mat("玻璃幕墙", (0.25, 0.42, 0.52), 0.25)
DARK  = mat("窗洞", (0.12, 0.14, 0.16), 0.4)
PLAZA = mat("广场铺地", (0.80, 0.77, 0.70))
GREEN = mat("草坪", (0.10, 0.38, 0.10))
TRACK = mat("跑道", (0.55, 0.08, 0.06))
ROAD  = mat("道路", (0.25, 0.25, 0.27))
GOLD  = mat("金字", (0.85, 0.62, 0.20), 0.4)
CREAM = mat("米色", (0.90, 0.85, 0.72))

def box(name, x, y, z, sx, sy, sz, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=(x, y, z + sz / 2))
    o = bpy.context.object
    o.name = name
    o.dimensions = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        o.data.materials.append(material)
    if bevel:
        mod = o.modifiers.new("bev", 'BEVEL'); mod.width = bevel; mod.segments = 2
    return o

def building(name, x, y, sx, sy, floors, body=RED, fh=3.6):
    """红砖教学楼: 主体+灰屋顶+白色窗带(每层一条浅色带+窗洞条)"""
    h = floors * fh
    box(name, x, y, 0, sx, sy, h, body)
    box(name + "_屋顶", x, y, h, sx + 0.6, sy + 0.6, 0.5, ROOF)
    for f in range(floors):
        z = f * fh + 1.1
        # 南北两面窗带
        for sgn in (-1, 1):
            box(f"{name}_窗带{f}_{sgn}", x, y + sgn * (sy / 2 + 0.06), z, sx * 0.92, 0.12, 1.5, DARK)
    return h

# ---------- 地面 ----------
box("地面_石砖", 0, 30, -0.3, 340, 260, 0.3, mat("石砖", (0.72, 0.70, 0.66)))  # 用户2027-01-01: 绿地换石砖
for gx in range(-168, 169, 6):  # 石砖缝
    box(f"石砖缝X{gx}", gx, 30, 0.01, 0.18, 260, 0.03, mat("砖缝", (0.52, 0.50, 0.47)))
for gy in range(-98, 159, 6):
    box(f"石砖缝Y{gy}", 0, gy, 0.01, 340, 0.18, 0.03, mat("砖缝", (0.52, 0.50, 0.47)))
box("广场", 0, -18, 0, 110, 55, 0.25, PLAZA)
box("校门前广场", 0, -72, 0, 120, 38, 0.25, ROAD)
box("南侧道路", 0, -100, 0, 340, 18, 0.2, ROAD)
box("西侧道路", -150, 30, 0, 16, 260, 0.2, ROAD)

# ---------- 主楼 (中央, 玻璃幕墙) ----------
building("主楼", 0, 22, 78, 26, 5)
box("主楼_玻璃幕墙", 0, 8.8, 3.5, 44, 0.4, 13.5, GLASS)          # 南立面中部
box("主楼_门厅雨棚", 0, 6.5, 3.2, 30, 4, 0.4, WHITE)
# 旗杆+国旗
bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=16, location=(0, -2, 8))
bpy.context.object.name = "旗杆"; bpy.context.object.data.materials.append(WHITE)
box("国旗", 1.6, -2, 13.8, 3.2, 0.08, 2.0, mat("旗红", (0.8, 0.05, 0.05)))

# ---------- 东西连廊 + 侧楼 ----------
for sgn, nm in ((-1, "西"), (1, "东")):
    # 2027-01-01 用户纠正: 连廊位置偏南, 对照卫星图北移至y=29(原楼中部偏北/主楼西北侧)
    box(f"{nm}连廊", sgn * 52, 29, 3.6, 26, 6, 3.2, RED)  # 二楼(用户2027-01-01纠正, 原为三楼)
    box(f"{nm}连廊玻璃", sgn * 52, 25.9, 4.2, 26, 0.3, 2.0, GLASS)
    box(f"{nm}连廊顶", sgn * 52, 29, 6.8, 27, 7, 0.4, ROOF)
building("西侧教学楼", -82, 34, 52, 24, 5)
# 2026-12-27 用户标注: 红圈=西侧教学楼, 蓝圈=其北侧空地(主楼西北/圆形花园南侧)
# 复制一栋同尺寸(52x24, 5层)到蓝圈位置; 中心北移31m, 两楼间留7m空隙。
# 后用户要求沿西边界线对齐: 复制楼中心X与原楼同为-82(西墙同线), 北楼1东移避开重叠;
# 两楼之间的草地改铺地, 与道路同色。
# 2026-12-31 用户决定: 新楼按新闻建筑面积3760㎡改小, 约4层, 占地47x20=940㎡/层
# 西墙与原楼对齐(x=-108), 南墙y=57(两楼间11m铺地), 中心(-84.5,67) 2027-01-01用户: 复制楼往后(北)移一点, 北移4m
building("新建教学楼", -84.5, 67, 47, 20, 4)
box("两楼间铺地", -82, 51.5, 0, 60, 11, 0.25, ROAD)
# 原楼与新楼二楼连廊(层高3.6, 二楼为z=3.6~7.2), 位于东边(用户2026-12-31纠正), 东墙与新楼东墙齐平
box("两楼连廊", -63, 51.5, 3.6, 4, 11, 3.2, RED)  # 2027-01-01 用户: 连廊太宽, 10m->4m, 东墙齐平不变
for sgn in (-1, 1):  # 连廊东西两侧玻璃
    box(f"两楼连廊玻璃{sgn}", -63 + sgn * 2.06, 51.5, 4.2, 0.12, 10.4, 2.0, GLASS)
box("两楼连廊顶", -63, 51.5, 6.8, 5, 12, 0.4, ROOF)
# 原楼与钟楼/西南楼连廊: 东边, 二楼 (用户2027-01-01补充)
box("原楼钟楼连廊", -60, 8, 3.6, 4, 28, 3.2, RED)
for sgn in (-1, 1):
    box(f"原楼钟楼连廊玻璃{sgn}", -60 + sgn * 2.06, 8, 4.2, 0.12, 26, 2.0, GLASS)
box("原楼钟楼连廊顶", -60, 8, 6.8, 5, 29, 0.4, ROOF)
building("东侧教学楼", 86, 26, 52, 24, 5)  # 2027-01-01 东边楼群拉开间距
box("东侧教学楼_白墙段", 104, 26, 0, 16, 24.4, 18, WHITE)

# ---------- 西南: 图书馆/报告厅 + 钟楼 ----------
building("西南楼", -82, -12, 62, 34, 3)
# 钟楼
box("钟楼", -48, -12, 0, 10, 12, 34, RED)
box("钟楼_顶", -48, -12, 34, 11, 13, 1.2, ROOF)
box("钟楼_牌匾", -48, -18.3, 29, 8, 0.3, 3.2, CREAM)            # 秦宁中学 牌
for sgn in (-1, 1):  # 钟面(南北)
    bpy.ops.mesh.primitive_cylinder_add(radius=2.2, depth=0.3,
        location=(-48, -12 + sgn * 6.1, 30.5), rotation=(math.radians(90), 0, 0))
    o = bpy.context.object; o.name = f"钟面{sgn}"; o.data.materials.append(CREAM)
# 竖排金字条 (占位, 后期贴图/文字替换)
for i, dx in enumerate((-2.2, 2.2)):
    box(f"钟楼竖字{i}", -48 + dx, -18.25, 6, 1.6, 0.25, 20, GOLD)
# 西南楼前廊架
for i in range(7):
    box(f"廊架柱{i}", -104 + i * 7.5, -32, 0, 0.6, 0.6, 9, WHITE)
box("廊架顶", -82, -32, 9, 52, 8, 0.4, ROOF)

# ---------- 东南楼 (卫星图: 东南角是普通楼体, 体育馆在西北角) ----------
building("东南楼", 86, -14, 56, 36, 3)

# ---------- 北侧楼群 (2026-12-31 对照卫星图修正) ----------
# 最北排两栋长楼, 西栋屋顶有光伏带
building("北排西楼", -28, 106, 56, 20, 5)
box("北排西楼_光伏带", -28, 106, 18.6, 30, 12, 0.3, GLASS)
building("北排东楼", 54, 108, 56, 20, 5)
# 第二排: 西侧光伏楼(屋顶大面积光伏) + 东侧长楼
building("二排光伏楼", -28, 82, 44, 24, 4)
box("二排光伏楼_光伏顶", -20, 82, 15.0, 26, 20, 0.3, GLASS)
building("二排东楼", 54, 84, 56, 20, 5)
# 中央方形大屋顶楼 (主楼正北, 卫星图确认)
building("中央方楼", 2, 52, 40, 28, 4)
# 中东部庭院楼群: 北楼与东侧教学楼西侧连廊围合庭院
building("东中北楼", 80, 60, 48, 20, 5)
# 西北角体育馆: 蓝灰大跨度屋顶
building("体育馆", -88, 112, 48, 26, 3)
box("体育馆_蓝灰顶", -88, 112, 11.2, 50, 28, 1.0, mat("蓝灰屋顶", (0.36, 0.45, 0.55)))
# 圆形花园 (体育馆正南, 复制楼正北)
bpy.ops.mesh.primitive_cylinder_add(radius=12, depth=0.4, location=(-88, 90, 0.2))
o = bpy.context.object; o.name = "圆形花园"; o.data.materials.append(GREEN)
bpy.ops.mesh.primitive_cylinder_add(radius=4, depth=0.6, location=(-88, 90, 0.3))
o = bpy.context.object; o.name = "圆形花园_中心"; o.data.materials.append(PLAZA)

# ---------- 东操场 + 篮球场 (跑道正南, 卫星图确认) ----------
box("操场跑道", 138, 30, 0, 52, 96, 0.25, TRACK)
box("操场草坪", 138, 30, 0.25, 38, 80, 0.25, GREEN)
box("看台", 109, 30, 0, 6, 44, 5, WHITE)
box("篮球场区", 138, -38, 0, 52, 36, 0.2, PLAZA)
for i in range(3):
    for j in range(2):
        box(f"篮球场{i}{j}", 122 + i * 16, -47 + j * 18, 0.2, 14, 16, 0.1,
            mat("球场绿", (0.25, 0.5, 0.35)) if (i + j) % 2 else mat("球场红", (0.65, 0.35, 0.3)))

# ---------- 校门 ----------
box("校名墙", 0, -52, 0, 46, 2.5, 4.2, RED)
box("校名墙_金字条", 0, -53.4, 1.2, 40, 0.25, 1.8, GOLD)       # 陕西师范大学吴忠市秦宁中学
for sgn in (-1, 1):
    box(f"门卫室{sgn}", sgn * 34, -52, 0, 10, 8, 4.5, RED)
    box(f"门卫室顶{sgn}", sgn * 34, -52, 4.5, 11, 9, 0.5, ROOF)
    box(f"校门柱{sgn}", sgn * 27, -52, 0, 2.5, 2.5, 7, RED)
box("停车场西", -82, -52, 0, 60, 14, 0.2, PLAZA)
box("停车场东", 82, -52, 0, 60, 14, 0.2, PLAZA)

# ---------- 树 (简单低模) ----------
def tree(x, y, s=1.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.25 * s, depth=2.5 * s, location=(x, y, 1.25 * s))
    t = bpy.context.object; t.name = "树干"; t.data.materials.append(mat("树干", (0.35, 0.25, 0.18)))
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=2.2 * s, location=(x, y, 4.2 * s))
    c = bpy.context.object; c.name = "树冠"; c.data.materials.append(GREEN)
for x in range(-45, 50, 15):
    tree(x, -40); tree(x, 2)
for y in range(-30, 60, 18):
    tree(-58, y); tree(58, y)

# ---------- 细节优化 (2027-01-01) ----------
BLDGS = [  # name,x,y,sx,sy,floors
    ("主楼",0,22,78,26,5),("西侧教学楼",-82,34,52,24,5),("新建教学楼",-84.5,67,47,20,4),
    ("东侧教学楼",86,26,52,24,5),("西南楼",-82,-12,62,34,3),("东南楼",86,-14,56,36,3),
    ("北排西楼",-28,106,56,20,5),("北排东楼",54,108,56,20,5),("二排光伏楼",-28,82,44,24,4),
    ("二排东楼",54,84,56,20,5),("中央方楼",2,52,40,28,4),("东中北楼",80,60,48,20,5),
]
# 窗格竖框 + 屋顶女儿墙/设备箱/楼梯间 + 入口雨棚
for nm,x,y,sx,sy,fl in BLDGS:
    h = fl*3.6
    for f in range(fl):
        z = f*3.6+1.1
        nx = int(sx//4)
        for i in range(nx+1):
            wx = x - sx*0.46 + i*(sx*0.92/max(nx,1))
            box(f"{nm}_窗格{f}_{i}", wx, y-sy/2-0.14, z, 0.18, 0.1, 1.5, WHITE)
    for sgn in (-1,1):  # 女儿墙
        box(f"{nm}_女儿墙{sgn}", x, y+sgn*(sy/2+0.2), h+0.5, sx+0.8, 0.35, 0.7, RED)
        box(f"{nm}_女儿墙侧{sgn}", x+sgn*(sx/2+0.2), y, h+0.5, 0.35, sy+0.8, 0.7, RED)
    box(f"{nm}_楼梯间", x-sx/2+6, y, h+0.5, 7, 6, 2.6, RED)
    for i in range(3):  # 屋顶空调箱
        box(f"{nm}_空调{i}", x-8+i*9, y+sy/4, h+0.5, 2.2, 1.6, 1.1, mat("设备灰",(0.6,0.62,0.65)))
    if nm not in ("西侧教学楼", "新建教学楼"):  # 用户2027-01-01: 原楼和复制楼没有入口雨棚/台阶
        box(f"{nm}_入口雨棚", x, y-sy/2-1.6, 3.1, 10, 3.2, 0.35, WHITE)
        box(f"{nm}_入口台阶", x, y-sy/2-2.2, 0, 12, 4.4, 0.45, PLAZA)
# 主楼玻璃幕墙横竖框
for i in range(12):
    box(f"幕墙竖框{i}", -22+i*4, 8.55, 3.5, 0.22, 0.15, 13.5, WHITE)
for i in range(5):
    box(f"幕墙横框{i}", 0, 8.55, 3.5+i*3.3, 44, 0.15, 0.22, WHITE)
# 文字 (真实汉字, 替代金字条占位)
FONT = bpy.data.fonts.load("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc")
def text_obj(name, body, x, y, z, size, material=GOLD):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.font = FONT
    cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.12; cu.resolution_u = 3
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    o.location = (x, y, z); o.rotation_euler = (math.radians(90), 0, 0)
    cu.materials.append(material); return o
text_obj("校名墙文字", "陕西师范大学吴忠市秦宁中学", 0, -53.9, 2.1, 2.3)
text_obj("钟楼牌匾文字", "秦宁中学", -48, -18.7, 30.6, 2.0)
for i,ch in enumerate("学思并重持续发展"):
    text_obj(f"钟楼左联{i}", ch, -51.5, -18.7, 24-i*2.3, 1.7)
for i,ch in enumerate("面向全体关注个性"):
    text_obj(f"钟楼右联{i}", ch, -44.5, -18.7, 24-i*2.3, 1.7)
# 钟面指针
box("钟面时针", -48, -18.75, 30.6, 0.25, 0.1, 1.6, DARK)
o = box("钟面分针", -47.2, -18.75, 31.4, 1.8, 0.1, 0.25, DARK)
# 广场铺装格线 + 中心圆
for i in range(-5,6):
    box(f"广场格线X{i}", i*10, -18, 0.26, 0.25, 55, 0.04, mat("铺装线",(0.55,0.52,0.47)))
    box(f"广场格线Y{i}", 0, -18+i*5, 0.26, 110, 0.25, 0.04, mat("铺装线",(0.55,0.52,0.47)))
# 跑道分道线 + 足球场标线 + 球门
for i in range(6):
    lx = 138-22+i*8.8
    box(f"跑道线{i}", lx, 30, 0.52, 0.3, 78, 0.04, WHITE)
box("球场中线", 138, 30, 0.55, 36, 0.35, 0.04, WHITE)
bpy.ops.mesh.primitive_torus_add(major_radius=6, minor_radius=0.16, location=(138,30,0.6))
o=bpy.context.object; o.name="球场中圈"; o.data.materials.append(WHITE)
for sgn in (-1,1):
    box(f"球门横梁{sgn}", 138, 30+sgn*34, 2.4, 7.3, 0.25, 0.25, WHITE)
    for dx in (-3.65,3.65):
        box(f"球门柱{sgn}{dx}", 138+dx, 30+sgn*34, 0, 0.25, 0.25, 2.4, WHITE)
    box(f"禁区线{sgn}", 138, 30+sgn*24, 0.55, 24, 0.35, 0.04, WHITE)
# 篮球架
for i in range(3):
    for j in range(2):
        cx, cy = 122+i*16, -47+j*18
        box(f"篮架杆{i}{j}", cx, cy+7, 0, 0.3, 0.3, 3.9, DARK)
        box(f"篮板{i}{j}", cx, cy+6.6, 3.0, 1.8, 0.12, 1.1, WHITE)
# 体育馆屋顶肋条 + 光伏格线
for i in range(9):
    box(f"体育馆肋{i}", -110+i*5.5, 112, 12.25, 0.35, 28, 0.18, WHITE)
for i in range(7):
    box(f"光伏格{i}", -32+i*4, 82, 15.35, 0.2, 20, 0.06, WHITE)
# 校园围墙 (南侧留校门缺口)
box("围墙北", 0, 128, 0, 336, 0.6, 2.6, RED)
box("围墙西", -168, 30, 0, 0.6, 196, 2.6, RED)
box("围墙东", 168, 30, 0, 0.6, 196, 2.6, RED)
box("围墙南西", -98, -68, 0, 140, 0.6, 2.6, RED)
box("围墙南东", 98, -68, 0, 140, 0.6, 2.6, RED)
# 停车位线 + 简易车辆
CARCOL = [(0.7,0.7,0.72),(0.15,0.15,0.18),(0.6,0.1,0.1),(0.2,0.35,0.6),(0.85,0.85,0.85)]
for side,cx in (("西",-82),("东",82)):
    for i in range(10):
        px = cx-27+i*6
        box(f"车位线{side}{i}", px, -52, 0.22, 0.25, 12, 0.04, WHITE)
        if i%3!=2:
            cm = mat(f"车漆{side}{i}", CARCOL[(i+(0 if side=="西" else 2))%5], 0.35)
            box(f"车辆{side}{i}", px+3, -52, 0.25, 1.9, 4.6, 0.75, cm, bevel=0.18)
            box(f"车舱{side}{i}", px+3, -52.3, 1.0, 1.7, 2.4, 0.65, DARK, bevel=0.2)
# 道路标线 + 行道树补行
for x in range(-160,165,12):
    box(f"南路标线{x}", x, -100, 0.22, 6, 0.35, 0.04, WHITE)
for y in range(-55,125,16):
    tree(-140, y); tree(160, y)
for x in range(-150,155,18):
    if abs(x)>32: tree(x, -62)
# 圆形花园放射步道
for k in range(8):
    a = math.radians(k*45)
    o = box(f"花园步道{k}", -88+math.cos(a)*8, 90+math.sin(a)*8, 0.42, 9, 1.6, 0.08, PLAZA)
    o.rotation_euler = (0,0,a)

# ---------- 细节优化第二轮 (2027-01-01 晚) ----------
# 不动任何建筑位置/尺寸/连廊; 重复小件用合并网格(一个对象装很多盒子)控制对象数
def merged_boxes(name, boxes, material):
    """boxes: [(x,y,z底,sx,sy,sz), ...] 合并成单个网格对象"""
    verts, faces = [], []
    for (x, y, z, sx, sy, sz) in boxes:
        b = len(verts)
        for dx, dy, dz in ((-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0),
                           (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)):
            verts.append((x + dx*sx/2, y + dy*sy/2, z + dz*sz))
        faces += [(b,b+3,b+2,b+1),(b+4,b+5,b+6,b+7),(b,b+1,b+5,b+4),
                  (b+2,b+3,b+7,b+6),(b,b+4,b+7,b+3),(b+1,b+2,b+6,b+5)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if material: me.materials.append(material)
    return o

WOOD  = mat("木色", (0.45, 0.30, 0.18))
METAL = mat("深灰金属", (0.20, 0.21, 0.23), 0.5)
LGREEN = mat("浅绿树冠", (0.16, 0.48, 0.14))
EQUIP = mat("设备灰2", (0.62, 0.64, 0.67))
JOINT = mat("砖墙缝", (0.30, 0.07, 0.05))
LAMPHEAD = mat("灯头", (0.95, 0.90, 0.75), 0.4)
_bsdf = LAMPHEAD.node_tree.nodes["Principled BSDF"]
_bsdf.inputs["Emission Color"].default_value = (1.0, 0.92, 0.70, 1)
_bsdf.inputs["Emission Strength"].default_value = 0.6

# 北立面窗格竖框 + 东西山墙窗带/竖框 + 楼层分格线 + 南立面伸缩缝
# 入口玻璃门/门框/台阶扶手 + 南立面空调外机(带格栅)
door_frames, doors, rails, ac_units, ac_grilles = [], [], [], [], []
for nm, x, y, sx, sy, fl in BLDGS:
    h = fl * 3.6
    north_mull, side_bands, side_mull, slab_lines, joints = [], [], [], [], []
    nx = int(sx // 5)
    ny = int(sy // 5)
    for f in range(fl):
        z = f * 3.6 + 1.1
        for i in range(nx + 1):  # 北面竖框(与南面同密度)
            wx = x - sx*0.46 + i * (sx*0.92 / max(nx, 1))
            north_mull.append((wx, y + sy/2 + 0.14, z, 0.18, 0.1, 1.5))
        for sgn in (-1, 1):  # 东西山墙窗带+竖框
            side_bands.append((x + sgn*(sx/2 + 0.06), y, z, 0.12, sy*0.8, 1.5))
            for i in range(ny + 1):
                wy = y - sy*0.4 + i * (sy*0.8 / max(ny, 1))
                side_mull.append((x + sgn*(sx/2 + 0.14), wy, z, 0.1, 0.18, 1.5))
        if f >= 1:  # 楼层分格线(四面浅色横带)
            lz = f * 3.6 - 0.15
            slab_lines += [(x, y - sy/2 - 0.04, lz, sx, 0.16, 0.3),
                           (x, y + sy/2 + 0.04, lz, sx, 0.16, 0.3),
                           (x - sx/2 - 0.04, y, lz, 0.16, sy, 0.3),
                           (x + sx/2 + 0.04, y, lz, 0.16, sy, 0.3)]
    jx = x - sx/2 + 13  # 南立面竖向伸缩缝
    while jx < x + sx/2 - 4:
        joints.append((jx, y - sy/2 - 0.03, 0, 0.15, 0.06, h))
        jx += 13
    merged_boxes(f"{nm}_北窗格", north_mull, WHITE)
    merged_boxes(f"{nm}_山墙窗带", side_bands, DARK)
    merged_boxes(f"{nm}_山墙窗格", side_mull, WHITE)
    merged_boxes(f"{nm}_分格线", slab_lines, CREAM)
    merged_boxes(f"{nm}_伸缩缝", joints, JOINT)
    # 入口: 门框+玻璃门+台阶两侧扶手(西侧原楼/新建楼无台阶扶手, 门落地)
    dz = 0.0 if nm in ("西侧教学楼", "新建教学楼") else 0.45
    door_frames.append((x, y - sy/2 - 0.06, dz, 6.6, 0.12, 3.0))
    doors.append((x, y - sy/2 - 0.13, dz, 6.0, 0.1, 2.8))
    doors.append((x, y - sy/2 - 0.19, dz, 0.18, 0.06, 2.8))  # 门中缝
    for sgn in (() if dz == 0.0 else (-1, 1)):
        rx = x + sgn * 5.6
        rails.append((rx, y - sy/2 - 2.2, 1.35, 0.09, 4.2, 0.09))  # 扶手横杆
        for dy in (-4.1, -2.2, -0.3):
            rails.append((rx, y - sy/2 + dy, 0.45, 0.09, 0.09, 0.9))  # 立柱
    # 南立面空调外机两台(主楼避开玻璃幕墙, 放两侧)
    offs = (-30, 30) if nm == "主楼" else (-sx/4, sx/4)
    for dx in offs:
        ac_units.append((x + dx, y - sy/2 - 0.38, 2.85, 1.1, 0.65, 0.8))
        for k in range(3):  # 格栅横条
            ac_grilles.append((x + dx, y - sy/2 - 0.72, 3.0 + k*0.22, 0.95, 0.04, 0.09))
merged_boxes("入口门框", door_frames, WHITE)
merged_boxes("入口玻璃门", doors, GLASS)
merged_boxes("台阶扶手", rails, METAL)
merged_boxes("空调外机", ac_units, EQUIP)
merged_boxes("空调格栅", ac_grilles, METAL)

# 屋顶水箱(圆筒+锥顶) + 通风管
TANK_POS = {"二排光伏楼": (-44, 74)}  # 避开光伏顶的特例位置
for nm, x, y, sx, sy, fl in BLDGS:
    h = fl * 3.6
    tx, ty = TANK_POS.get(nm, (x + sx/2 - 6, y - sy/4))
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=1.7, depth=2.2, location=(tx, ty, h + 1.6))
    o = bpy.context.object; o.name = f"{nm}_水箱"; o.data.materials.append(EQUIP)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=1.95, radius2=0.15, depth=0.85, location=(tx, ty, h + 3.1))
    o = bpy.context.object; o.name = f"{nm}_水箱顶"; o.data.materials.append(ROOF)
    for i, dx in enumerate((-2, 3)):  # 通风管两根
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.28, depth=1.5,
            location=(x + sx/4 + dx, y - sy/4, h + 1.25))
        o = bpy.context.object; o.name = f"{nm}_通风管{i}"; o.data.materials.append(METAL)
        bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.45, radius2=0.05, depth=0.4,
            location=(x + sx/4 + dx, y - sy/4, h + 2.2))
        o = bpy.context.object; o.name = f"{nm}_通风帽{i}"; o.data.materials.append(METAL)

# 钟楼钟面: 刻度 + 外圈(南北两面)
ticks = []
for k in range(12):
    a = math.radians(k * 30)
    tx, tz = -48 + math.sin(a) * 1.78, 30.5 + math.cos(a) * 1.78
    s = 0.34 if k % 3 == 0 else 0.2
    ticks.append((tx, -18.32, tz - s/2, 0.14, 0.08, s))   # 南钟面
    ticks.append((tx, -5.68, tz - s/2, 0.14, 0.08, s))    # 北钟面
merged_boxes("钟面刻度", ticks, DARK)
for sgn, cy in ((-1, -18.3), (1, -5.7)):
    bpy.ops.mesh.primitive_torus_add(major_segments=36, minor_segments=8, major_radius=2.2, minor_radius=0.14,
        location=(-48, cy, 30.5), rotation=(math.radians(90), 0, 0))
    o = bpy.context.object; o.name = f"钟面外圈{sgn}"; o.data.materials.append(GOLD)
box("钟楼尖顶", -48, -12, 35.2, 3.2, 3.2, 1.6, RED)       # 塔顶小方台
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.4, radius2=0.1, depth=2.2, location=(-48, -12, 37.9), rotation=(0, 0, math.radians(45)))
o = bpy.context.object; o.name = "钟楼尖顶锥"; o.data.materials.append(ROOF)

# 国旗改波浪形(同位置同尺寸, 替换平板旗) + 旗杆金球/基座台阶
_old_flag = bpy.data.objects.get("国旗")
if _old_flag:
    bpy.data.objects.remove(_old_flag, do_unlink=True)
_fv, _ff = [], []
SEG_X, SEG_Z = 16, 4
for iz in range(SEG_Z + 1):
    for ix in range(SEG_X + 1):
        fx = ix / SEG_X * 3.2
        fy = -2 + math.sin(fx * 2.3) * 0.20 * (fx / 3.2)
        _fv.append((fx, fy, 13.8 + iz / SEG_Z * 2.0))
for iz in range(SEG_Z):
    for ix in range(SEG_X):
        a = iz * (SEG_X + 1) + ix
        _ff.append((a, a + 1, a + SEG_X + 2, a + SEG_X + 1))
        _ff.append((a, a + SEG_X + 1, a + SEG_X + 2, a + 1))  # 背面
_fme = bpy.data.meshes.new("国旗")
_fme.from_pydata(_fv, [], _ff); _fme.update()
_flag = bpy.data.objects.new("国旗", _fme)
bpy.context.collection.objects.link(_flag)
_fme.materials.append(mat("旗红2", (0.8, 0.05, 0.05)))
bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=0.24, location=(0, -2, 16.2))
o = bpy.context.object; o.name = "旗杆金球"; o.data.materials.append(GOLD)
merged_boxes("旗杆基座", [(0, -2, 0.25, 4.4, 4.4, 0.35), (0, -2, 0.6, 3.0, 3.0, 0.35),
                          (0, -2, 0.95, 1.6, 1.6, 0.5)], PLAZA)

# 校门: 伸缩门(名墙与门柱之间缺口) + 柱帽灯 + 名墙压顶/勒脚 + 斑马线
gate_bars = []
for sgn in (-1, 1):
    gx = sgn * 24.4
    for i in range(7):
        gate_bars.append((gx - 1.2 + i * 0.4, -52, 0.25, 0.09, 0.09, 1.55))
    gate_bars.append((gx, -52, 1.72, 2.7, 0.12, 0.14))   # 上横杆
    gate_bars.append((gx, -52, 0.85, 2.7, 0.1, 0.1))     # 中横杆
    gate_bars.append((gx, -52, 0.18, 3.4, 0.5, 0.08))    # 地面轨道
merged_boxes("校门伸缩门", gate_bars, METAL)
merged_boxes("校门柱帽", [(-27, -52, 7, 3.3, 3.3, 0.45), (27, -52, 7, 3.3, 3.3, 0.45)], CREAM)
for sgn in (-1, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=0.48, location=(sgn * 27, -52, 8.05))
    o = bpy.context.object; o.name = f"校门柱灯{sgn}"; o.data.materials.append(LAMPHEAD)
merged_boxes("校名墙压顶勒脚", [(0, -52, 4.2, 47, 3.1, 0.35), (0, -52, 0, 47, 3.1, 0.5)], CREAM)
merged_boxes("南路斑马线", [(0, -106 + i * 2.1, 0.22, 5.2, 0.85, 0.04) for i in range(7)], WHITE)

# 路灯: 广场两侧 + 南侧道路(灯杆/灯臂合并, 灯头发光材质)
poles, heads = [], []
def streetlight(x, y, z0, arm_dx, arm_dy):
    poles.append((x, y, z0, 0.22, 0.22, 6.0))
    poles.append((x + arm_dx/2, y + arm_dy/2, z0 + 5.85, abs(arm_dx) + 0.22, abs(arm_dy) + 0.22, 0.16))
    heads.append((x + arm_dx, y + arm_dy, z0 + 5.72, 0.95, 0.4, 0.18))
for sgn in (-1, 1):
    for ly in (-40, -20, 0):
        streetlight(sgn * 52, ly, 0.25, -sgn * 1.8, 0)
for lx in range(-120, 121, 40):
    streetlight(lx, -93, 0.2, 0, -1.8)
merged_boxes("路灯杆", poles, METAL)
merged_boxes("路灯头", heads, LAMPHEAD)

# 广场长椅 + 花坛(砖砌边+绿篱+彩色花点)
bench_wood, bench_legs = [], []
for sgn in (-1, 1):
    for by in (-35, -20, -5):
        bx = sgn * 45
        bench_wood.append((bx, by, 0.72, 0.6, 2.4, 0.12))            # 座面
        bench_wood.append((bx + sgn * 0.32, by, 0.95, 0.12, 2.4, 0.55))  # 靠背
        for dy in (-0.95, 0.95):
            bench_legs.append((bx, by + dy, 0.25, 0.5, 0.12, 0.47))
merged_boxes("广场长椅", bench_wood, WOOD)
merged_boxes("长椅腿", bench_legs, METAL)
bed_base, bed_green = [], []
flower_cols = [mat("花红", (0.75, 0.15, 0.2)), mat("花黄", (0.9, 0.75, 0.15)),
               mat("花粉", (0.9, 0.5, 0.65))]
flower_boxes = [[], [], []]
for fx in (-40, -20, 20, 40):
    bed_base.append((fx, -43, 0.25, 8, 2.0, 0.5))
    bed_green.append((fx, -43, 0.75, 7.6, 1.6, 0.28))
    for i in range(9):
        for j in range(2):
            flower_boxes[(i + j) % 3].append(
                (fx - 3.4 + i * 0.85, -43.4 + j * 0.8, 1.03, 0.3, 0.3, 0.22))
merged_boxes("花坛边", bed_base, RED)
merged_boxes("花坛绿篱", bed_green, GREEN)
for i, fb in enumerate(flower_boxes):
    merged_boxes(f"花坛花{i}", fb, flower_cols[i])

# 行道树树冠加一层(小一号浅绿球偏移叠放)
for _t in list(bpy.data.objects):
    if _t.name.startswith("树冠") and not _t.name.startswith("树冠层"):
        _r = _t.dimensions.x / 2
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=_r * 0.62,
            location=(_t.location.x + _r * 0.45, _t.location.y + _r * 0.2,
                      _t.location.z + _r * 0.55))
        _c = bpy.context.object; _c.name = "树冠层"; _c.data.materials.append(LGREEN)

# 看台座椅排(红蓝相间台阶) + 看台顶棚
seat_red, seat_blue = [], []
for i in range(5):
    row = (111.3 - i * 1.05, 30, 5 + i * 0.55, 1.0, 40, 0.5)
    (seat_red if i % 2 == 0 else seat_blue).append(row)
merged_boxes("看台座椅红", seat_red, mat("座椅红", (0.65, 0.12, 0.12)))
merged_boxes("看台座椅蓝", seat_blue, mat("座椅蓝", (0.15, 0.3, 0.65)))
merged_boxes("看台棚柱", [(106.4, 12 + i * 9, 5, 0.3, 0.3, 4.6) for i in range(5)], METAL)
box("看台顶棚", 109, 30, 9.6, 7.6, 46, 0.35, mat("蓝灰顶2", (0.36, 0.45, 0.55)))

# 篮球场边线/中圈 + 篮筐圈
court_lines = []
for i in range(3):
    for j in range(2):
        cx, cy = 122 + i * 16, -47 + j * 18
        court_lines += [(cx, cy - 7.6, 0.32, 13.6, 0.28, 0.04),
                        (cx, cy + 7.6, 0.32, 13.6, 0.28, 0.04),
                        (cx - 6.6, cy, 0.32, 0.28, 15.5, 0.04),
                        (cx + 6.6, cy, 0.32, 0.28, 15.5, 0.04),
                        (cx, cy, 0.32, 13.6, 0.28, 0.04)]
        bpy.ops.mesh.primitive_torus_add(major_segments=28, minor_segments=6, major_radius=1.8, minor_radius=0.09,
            location=(cx, cy, 0.38))
        o = bpy.context.object; o.name = f"篮球中圈{i}{j}"; o.data.materials.append(WHITE)
        bpy.ops.mesh.primitive_torus_add(major_segments=16, minor_segments=6, major_radius=0.24, minor_radius=0.035,
            location=(cx, cy + 6.15, 3.05))
        o = bpy.context.object; o.name = f"篮筐{i}{j}"
        o.data.materials.append(mat("篮筐橙", (0.85, 0.4, 0.1)))
merged_boxes("篮球场线", court_lines, WHITE)

# 围墙柱帽(沿四面墙等距)
caps = []
for wx in range(-162, 163, 12):
    caps.append((wx, 128, 2.6, 0.95, 0.95, 0.35))
    if abs(wx) > 30:
        caps.append((wx, -68, 2.6, 0.95, 0.95, 0.35))
for wy in range(-62, 123, 12):
    caps.append((-168, wy, 2.6, 0.95, 0.95, 0.35))
    caps.append((168, wy, 2.6, 0.95, 0.95, 0.35))
merged_boxes("围墙柱帽", caps, CREAM)


# ---------- 细节优化第三轮 (2027-01-01 晚, 用户: 能加的都加) ----------
# 不动建筑位置/尺寸/连廊, 不删已有细节; 小件全部合并网格
import random as _random
_rng = _random.Random(20270101)

def merged_beams(name, beams, material):
    """beams: [(p1,p2,thickness)] 两点间方梁, 合并成单对象(自行车架/扶手等)"""
    verts, faces = [], []
    for (p1, p2, t) in beams:
        ax = [p2[i] - p1[i] for i in range(3)]
        L = math.sqrt(sum(v * v for v in ax)) or 1.0
        ax = [v / L for v in ax]
        ref = (0, 0, 1) if abs(ax[2]) < 0.9 else (1, 0, 0)
        u = [ax[1]*ref[2]-ax[2]*ref[1], ax[2]*ref[0]-ax[0]*ref[2], ax[0]*ref[1]-ax[1]*ref[0]]
        ul = math.sqrt(sum(v*v for v in u)) or 1.0
        u = [v/ul*t/2 for v in u]
        v = [ax[1]*u[2]-ax[2]*u[1], ax[2]*u[0]-ax[0]*u[2], ax[0]*u[1]-ax[1]*u[0]]
        vl = math.sqrt(sum(c*c for c in v)) or 1.0
        v = [c/vl*t/2 for c in v]
        b = len(verts)
        for p in (p1, p2):
            for su, sv in ((-1,-1),(1,-1),(1,1),(-1,1)):
                verts.append(tuple(p[i] + su*u[i] + sv*v[i] for i in range(3)))
        faces += [(b,b+3,b+2,b+1),(b+4,b+5,b+6,b+7),(b,b+1,b+5,b+4),
                  (b+2,b+3,b+7,b+6),(b,b+4,b+7,b+3),(b+1,b+2,b+6,b+5)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if material: me.materials.append(material)
    return o

def merged_spheres(name, spheres, material, seg=10, rings=7):
    """spheres: [(x,y,z,r)] 低模球合并(学生头)"""
    verts, faces = [], []
    for (cx, cy, cz, r) in spheres:
        b = len(verts)
        for ri in range(rings + 1):
            phi = math.pi * ri / rings
            for si in range(seg):
                th = 2 * math.pi * si / seg
                verts.append((cx + r*math.sin(phi)*math.cos(th),
                              cy + r*math.sin(phi)*math.sin(th),
                              cz + r*math.cos(phi)))
        for ri in range(rings):
            for si in range(seg):
                a = b + ri*seg + si
                c = b + ri*seg + (si + 1) % seg
                faces.append((a, c, c + seg, a + seg))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if material: me.materials.append(material)
    return o

# 0) 修 preview 左下黑矩形: 西侧道路与南侧道路同高(z顶0.2)重叠面共面闪烁,
#    在交叉口覆一层同色薄面(顶0.23)消除共面
merged_boxes("西路南路交叉口覆面", [(-150, -100, 0.2, 16.4, 18.4, 0.03)], ROAD)

# 1) 红砖砖缝(几何线, GLB可导出): 横缝每0.9m四面 + 南北竖缝错缝
MORTAR = mat("砖缝砂浆", (0.58, 0.34, 0.27))
_brick_h, _brick_v = [], []
_BRICK_BLDGS = BLDGS + [("体育馆", -88, 112, 48, 26, 3)]
for nm, x, y, sx, sy, fl in _BRICK_BLDGS:
    h = fl * 3.6
    row = 0
    z = 1.2
    while z < h - 0.2:
        _brick_h += [(x, y - sy/2 - 0.02, z, sx, 0.05, 0.09),
                     (x, y + sy/2 + 0.02, z, sx, 0.05, 0.09),
                     (x - sx/2 - 0.02, y, z, 0.05, sy, 0.09),
                     (x + sx/2 + 0.02, y, z, 0.05, sy, 0.09)]
        # 竖缝: 南北面, 每5.4m一格, 相邻行错开2.7m
        off = 5.4 if row % 2 else 0.0
        vx = x - sx/2 + 5.4 + off
        while vx < x + sx/2 - 1:
            _brick_v.append((vx, y - sy/2 - 0.02, z - 1.15, 0.09, 0.05, 1.1))
            vx += 16.2
        z += 1.2; row += 1
# 钟楼四面横缝
z = 1.2
while z < 33.8:
    _brick_h += [(-48, -18.02, z, 10, 0.05, 0.09), (-48, -5.98, z, 10, 0.05, 0.09),
                 (-53.02, -12, z, 0.05, 12, 0.09), (-42.98, -12, z, 0.05, 12, 0.09)]
    z += 1.2
merged_boxes("红砖横缝", _brick_h, MORTAR)
merged_boxes("红砖竖缝", _brick_v, MORTAR)

# 2) 窗户透光: 约30%窗格暖黄发光(材质名"窗户灯光", 查看器夜景调强)
LITWIN = mat("窗户灯光", (1.0, 0.80, 0.45), 0.4)
_lb = LITWIN.node_tree.nodes["Principled BSDF"]
_lb.inputs["Emission Color"].default_value = (1.0, 0.72, 0.32, 1)
_lb.inputs["Emission Strength"].default_value = 0.55
_lit = []
for nm, x, y, sx, sy, fl in _BRICK_BLDGS:
    nx = int(sx // 4); ny = int(sy // 5)
    for f in range(fl):
        z = f * 3.6 + 1.22
        for sgn in (-1, 1):  # 南北面
            for i in range(nx):
                if _rng.random() < 0.30:
                    wx = x - sx*0.46 + (i + 0.5) * (sx*0.92 / max(nx, 1))
                    if nm == "主楼" and sgn < 0 and abs(wx - x) < 23:
                        continue  # 主楼南面中部是玻璃幕墙, 单独处理
                    _lit.append((wx, y + sgn*(sy/2 + 0.14), z, sx*0.92/max(nx,1)*0.72, 0.05, 1.28))
            for i in range(ny):  # 东西山墙
                if _rng.random() < 0.25:
                    wy = y - sy*0.4 + (i + 0.5) * (sy*0.8 / max(ny, 1))
                    _lit.append((x + sgn*(sx/2 + 0.14), wy, z, 0.05, sy*0.8/max(ny,1)*0.7, 1.28))
# 主楼玻璃幕墙部分格发光(11列x4层)
for ci in range(11):
    for ri in range(4):
        if _rng.random() < 0.35:
            _lit.append((-20 + ci*4, 8.5, 3.7 + ri*3.3, 3.4, 0.06, 2.9))
merged_boxes("透光窗户", _lit, LITWIN)

# 3) 停车场补满: 填空车位 + 南北两排紧凑车, 按颜色合并+车舱+车轮
_car_body = {}
_car_cabin, _car_wheel = [], []
_CAR_PALETTE = [(0.72,0.72,0.74),(0.14,0.14,0.17),(0.62,0.12,0.12),(0.18,0.34,0.62),
                (0.88,0.88,0.88),(0.25,0.45,0.35),(0.75,0.55,0.20),(0.45,0.20,0.55)]
def _add_car(cx, cy, length=4.6):
    col = _CAR_PALETTE[_rng.randrange(len(_CAR_PALETTE))]
    _car_body.setdefault(col, []).append((cx, cy, 0.28, 1.85, length, 0.72))
    _car_cabin.append((cx, cy - 0.25, 1.0, 1.65, length*0.52, 0.62))
    for dx in (-0.82, 0.82):
        for dy in (-length/2 + 0.75, length/2 - 0.75):
            _car_wheel.append((cx + dx, cy + dy, 0.06, 0.24, 0.62, 0.56))
for side, cx in (("西", -82), ("东", 82)):
    for i in range(10):
        px = cx - 27 + i * 6
        if i % 3 == 2:
            _add_car(px + 3, -52)               # 原空车位
        if i % 2 == 0:
            _add_car(px + 3, -47.2, 4.1)        # 北排
        if i % 2 == 1:
            _add_car(px + 3, -56.8, 4.1)        # 南排
for idx, (col, boxes_) in enumerate(sorted(_car_body.items())):
    merged_boxes(f"补充车辆{idx}", boxes_, mat(f"补充车漆{idx}", col, 0.35))
merged_boxes("补充车舱", _car_cabin, DARK)
merged_boxes("补充车轮", _car_wheel, mat("轮胎", (0.05, 0.05, 0.06)))

# 4) 学生小人: 腿+躯干(校服色)+头+发, 广场/操场/楼前散布
_people = {}   # material -> boxes
_heads, _hair = [], []
_UNIFORMS = [((0.16,0.30,0.65),(0.12,0.14,0.30)), ((0.85,0.85,0.88),(0.16,0.30,0.65)),
             ((0.70,0.15,0.15),(0.15,0.15,0.18)), ((0.20,0.45,0.40),(0.85,0.85,0.88)),
             ((0.90,0.70,0.20),(0.20,0.20,0.35))]
_SKIN = mat("肤色", (0.92, 0.72, 0.58))
_HAIRM = mat("头发", (0.08, 0.06, 0.05))
def _person(px, py, pz=0.25):
    top_c, leg_c = _UNIFORMS[_rng.randrange(len(_UNIFORMS))]
    s = _rng.uniform(0.92, 1.05)
    yaw = _rng.uniform(0, math.pi)
    w = 0.42 * s if abs(math.sin(yaw)) < 0.7 else 0.26 * s
    d = 0.26 * s if abs(math.sin(yaw)) < 0.7 else 0.42 * s
    _people.setdefault(leg_c, []).append((px, py, pz, w*0.8, d*0.8, 0.78*s))
    _people.setdefault(top_c, []).append((px, py, pz + 0.78*s, w, d, 0.62*s))
    _heads.append((px, py, pz + 1.55*s, 0.155*s))
    _hair.append((px, py, pz + 1.63*s, 0.30*s, 0.30*s, 0.13*s))
# 广场(避开旗杆基座/花坛y=-43/长椅x=±45)
_n = 0
while _n < 34:
    px, py = _rng.uniform(-50, 50), _rng.uniform(-38, 4)
    if abs(px) < 4 and abs(py + 2) < 4: continue
    if abs(abs(px) - 45) < 2: continue
    _person(px, py); _n += 1
# 操场草坪+跑道边
for _ in range(14):
    _person(_rng.uniform(122, 154), _rng.uniform(-2, 62), 0.5)
for _ in range(6):
    _person(_rng.choice([114.5, 161.5]), _rng.uniform(-8, 68), 0.25)
# 篮球场
for _ in range(8):
    _person(_rng.uniform(114, 162), _rng.uniform(-54, -22), 0.32)
# 教学楼前
for nm, x, y, sx, sy, fl in BLDGS[:6]:
    for _ in range(3):
        _person(x + _rng.uniform(-sx/3, sx/3), y - sy/2 - _rng.uniform(4, 8), 0.0)
# 校门口
for _ in range(6):
    _person(_rng.uniform(-20, 20), _rng.uniform(-66, -58), 0.25)
for idx, (col, boxes_) in enumerate(sorted(_people.items())):
    merged_boxes(f"学生校服{idx}", boxes_, mat(f"校服{idx}", col))
merged_spheres("学生头", _heads, _SKIN, seg=6, rings=4)
merged_boxes("学生头发", _hair, _HAIRM)

# 5) 宣传栏: 广场东西/主楼前/西侧楼前, 立柱+框+彩色海报+顶棚
_board_frame, _board_post = [], []
_poster_cols = [(0.75,0.20,0.20),(0.20,0.40,0.75),(0.25,0.60,0.35),(0.90,0.70,0.20)]
_posters = {c: [] for c in _poster_cols}
def _notice_board(bx, by, along_x=True):
    L, H = 6.0, 2.2
    if along_x:
        _board_frame.append((bx, by, 0.85, L, 0.18, H))
        _board_frame.append((bx, by, 3.15, L + 0.7, 0.9, 0.14))
        for dx in (-L/2 + 0.4, L/2 - 0.4):
            _board_post.append((bx + dx, by, 0.25, 0.22, 0.22, 2.95))
        for i in range(3):
            _posters[_poster_cols[i % 4]].append(
                (bx - 1.9 + i*1.9, by - 0.13, 1.05, 1.65, 0.06, 1.75))
    else:
        _board_frame.append((bx, by, 0.85, 0.18, L, H))
        _board_frame.append((bx, by, 3.15, 0.9, L + 0.7, 0.14))
        for dy in (-L/2 + 0.4, L/2 - 0.4):
            _board_post.append((bx, by + dy, 0.25, 0.22, 0.22, 2.95))
        for i in range(3):
            _posters[_poster_cols[(i + 1) % 4]].append(
                (bx - 0.13, by - 1.9 + i*1.9, 1.05, 0.06, 1.65, 1.75))
_notice_board(-38, -14); _notice_board(38, -14)
_notice_board(-24, 0); _notice_board(24, 0)
_notice_board(-58, -28, along_x=False); _notice_board(58, -28, along_x=False)
merged_boxes("宣传栏框", _board_frame, mat("宣传栏蓝", (0.16, 0.32, 0.55)))
merged_boxes("宣传栏柱", _board_post, METAL)
for idx, (col, boxes_) in enumerate(sorted(_posters.items())):
    if boxes_:
        merged_boxes(f"宣传海报{idx}", boxes_, mat(f"海报{idx}", col, 0.5))

# 6) 垃圾桶: 分类双桶(绿+灰)沿广场/道路/操场
_bin_green, _bin_grey, _bin_lid = [], [], []
def _bins(bx, by, bz=0.25):
    _bin_green.append((bx - 0.42, by, bz, 0.72, 0.62, 0.95))
    _bin_grey.append((bx + 0.42, by, bz, 0.72, 0.62, 0.95))
    _bin_lid.append((bx, by, bz + 0.95, 1.65, 0.72, 0.1))
for sgn in (-1, 1):
    for by in (-36, -16, 4):
        _bins(sgn * 49, by)
    _bins(sgn * 30, -60)
    _bins(sgn * 58, 12, 0.0)
_bins(110, -16, 0.2); _bins(110, 76, 0.0); _bins(-58, 49.5, 0.25)
_bins(-116, 30, 0.0); _bins(20, -60); _bins(-20, -60)
merged_boxes("垃圾桶绿", _bin_green, mat("分类绿", (0.15, 0.50, 0.28)))
merged_boxes("垃圾桶灰", _bin_grey, mat("分类灰", (0.45, 0.47, 0.50)))
merged_boxes("垃圾桶盖", _bin_lid, METAL)

# 7) 自行车棚: 西侧空地(-128,85), 棚顶+立柱+12辆简易自行车
_SHED_X, _SHED_Y = -128, 85
merged_boxes("车棚立柱", [(_SHED_X + dx, _SHED_Y + dy, 0, 0.22, 0.22, 2.7)
                          for dx in (-11, -3.7, 3.7, 11) for dy in (-2.6, 2.6)], METAL)
_shed_roof = box("车棚顶", _SHED_X, _SHED_Y, 2.7, 25, 6.6, 0.18, mat("车棚蓝顶", (0.30, 0.48, 0.68), 0.5))
_shed_roof.rotation_euler = (math.radians(4), 0, 0)
_bike_beams, _bike_seats = [], []
for i in range(12):
    bx = _SHED_X - 10.2 + i * 1.85
    by = _SHED_Y + (0.5 if i % 2 else -0.5)
    # 两轮(八边形轮圈) 车轮平面沿Y
    for wy in (by - 0.52, by + 0.52):
        pts = [(bx, wy + 0.34*math.cos(k*math.pi/4), 0.36 + 0.34*math.sin(k*math.pi/4))
               for k in range(8)]
        for k in range(8):
            _bike_beams.append((pts[k], pts[(k + 1) % 8], 0.045))
    # 车架: 后轴-座-把-前轴三角
    _bike_beams += [((bx, by - 0.52, 0.36), (bx, by - 0.12, 0.92), 0.05),
                    ((bx, by - 0.12, 0.92), (bx, by + 0.38, 0.95), 0.05),
                    ((bx, by + 0.38, 0.95), (bx, by + 0.52, 0.36), 0.05),
                    ((bx, by - 0.52, 0.36), (bx, by + 0.05, 0.34), 0.05),
                    ((bx, by + 0.05, 0.34), (bx, by + 0.38, 0.95), 0.05),
                    ((bx - 0.26, by + 0.38, 1.0), (bx + 0.26, by + 0.38, 1.0), 0.045)]
    _bike_seats.append((bx, by - 0.14, 0.94, 0.24, 0.34, 0.07))
merged_beams("自行车架轮", _bike_beams, mat("自行车色", (0.25, 0.28, 0.35), 0.45))
merged_boxes("自行车座", _bike_seats, mat("车座黑", (0.08, 0.08, 0.09)))



# ---------- 细节优化第四轮 (2027-01-02) ----------
# 铁律: 不动建筑位置/尺寸/连廊, 不新增建筑结构; 只加装饰性小品, 合并网格为主
from mathutils import Matrix as _Matrix

def merged_ellipsoids(name, ells, material, seg=12, rings=8):
    """ells: [(x,y,z,rx,ry,rz)] 低模椭球合并(云朵)"""
    verts, faces = [], []
    for (cx, cy, cz, rx, ry, rz) in ells:
        b = len(verts)
        for ri in range(rings + 1):
            phi = math.pi * ri / rings
            for si in range(seg):
                th = 2 * math.pi * si / seg
                verts.append((cx + rx*math.sin(phi)*math.cos(th),
                              cy + ry*math.sin(phi)*math.sin(th),
                              cz + rz*math.cos(phi)))
        for ri in range(rings):
            for si in range(seg):
                a = b + ri*seg + si
                c = b + ri*seg + (si + 1) % seg
                faces.append((a, c, c + seg, a + seg))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if material: me.materials.append(material)
    return o

def flat_text(name, body, x, y, z, size, material):
    """平躺在地面上的文字(跑道号码), 北为上"""
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.font = FONT
    cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.04; cu.resolution_u = 3
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    o.location = (x, y, z)
    cu.materials.append(material); return o

def facing_text(name, body, loc, size, material, xdir, ydir, zdir):
    """任意朝向文字: xdir=阅读方向, ydir=上, zdir=法线"""
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.font = FONT
    cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.08; cu.resolution_u = 3
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    o.matrix_basis = _Matrix(((xdir[0], ydir[0], zdir[0], loc[0]),
                              (xdir[1], ydir[1], zdir[1], loc[1]),
                              (xdir[2], ydir[2], zdir[2], loc[2]),
                              (0, 0, 0, 1)))
    cu.materials.append(material); return o

HEDGE = mat("绿篱", (0.08, 0.32, 0.10))
SAND = mat("沙坑", (0.85, 0.75, 0.52))
BANNER = mat("横幅红", (0.72, 0.08, 0.08))
CURTAIN = mat("窗帘", (0.78, 0.84, 0.88), 0.6)
STONE = mat("文化石", (0.48, 0.44, 0.40))
CLOUDMAT = mat("云朵白", (0.97, 0.98, 1.0), 1.0)

# --- 绿化: 灌木球 + 绿篱墙 + 补行道树 ---
_shrubs = []
for sgn in (-1, 1):  # 广场两侧
    for sy_ in range(-42, 7, 6):
        _shrubs.append((sgn * 53.5, sy_, 0.95, 0.72))
for sx_ in list(range(-36, -17, 5)) + list(range(19, 37, 5)):  # 主楼前(避开雨棚台阶)
    _shrubs.append((sx_, 6.5, 0.72, 0.72))
for sx_ in (-104, -96, -72, -64):  # 西侧原楼前(避开入口门)
    _shrubs.append((sx_, 20.4, 0.72, 0.72))
for sx_ in (-104, -95, -77, -68):  # 新建楼前铺地边
    _shrubs.append((sx_, 55.4, 0.97, 0.72))
for sx_ in (64, 72, 100, 108):  # 东侧教学楼前
    _shrubs.append((sx_, 12.4, 0.72, 0.72))
for sx_ in (64, 72, 100, 108):  # 东南楼前
    _shrubs.append((sx_, -33.6, 0.72, 0.72))
for k in range(8):  # 圆形花园边缘(避开北侧体育馆)
    a = math.radians(k * 45)
    if 45 < k * 45 < 135:
        continue
    _shrubs.append((-88 + math.cos(a) * 11, 90 + math.sin(a) * 11, 1.05, 0.82))
merged_spheres("灌木球", _shrubs, HEDGE, seg=6, rings=4)
merged_boxes("绿篱墙", [
    (-100, -65.8, 0, 120, 1.2, 0.85), (108, -65.8, 0, 104, 1.2, 0.85),   # 南墙内(留校门/校车)
    (-138, 125.5, 0, 44, 1.2, 0.85), (50, 125.5, 0, 220, 1.2, 0.85),     # 北墙内(避开体育馆)
    (166, 30, 0, 1.2, 180, 0.85), (-165.5, 30, 0, 1.2, 180, 0.85),       # 东西墙内
], HEDGE)
_new_trees = [(x, 122) for x in (-50, -30, -10, 10, 30, 50, 70)] + \
             [(-122, y) for y in (-40, -20, 0, 20, 40, 60)] + [(-20, -60), (20, -60)]
for _tx, _ty in _new_trees:
    tree(_tx, _ty)
merged_spheres("新树冠层", [(x + 1.0, y + 0.44, 5.41, 1.36) for x, y in _new_trees],
               LGREEN, seg=6, rings=4)
# 校门内两侧花坛(复用花坛样式)
_bed2_base, _bed2_green = [], []
_flower2 = [[], [], []]
for fx in (-38, 38):
    _bed2_base.append((fx, -60, 0.25, 8, 2.0, 0.5))
    _bed2_green.append((fx, -60, 0.75, 7.6, 1.6, 0.28))
    for i in range(9):
        for j in range(2):
            _flower2[(i + j) % 3].append(
                (fx - 3.4 + i * 0.85, -60.4 + j * 0.8, 1.03, 0.3, 0.3, 0.22))
merged_boxes("校门花坛边", _bed2_base, RED)
merged_boxes("校门花坛绿篱", _bed2_green, GREEN)
for i, fb in enumerate(_flower2):
    merged_boxes(f"校门花坛花{i}", fb, flower_cols[i])
# 圆形花园花环(两圈彩色花点) + 升旗台周边花环
_garden_flowers = [[], [], []]
for ring_r, n in ((9.5, 44), (6.5, 30)):
    for k in range(n):
        a = 2 * math.pi * k / n
        _garden_flowers[k % 3].append(
            (-88 + math.cos(a) * ring_r, 90 + math.sin(a) * ring_r, 0.42, 0.42, 0.42, 0.3))
for k in range(28):
    a = 2 * math.pi * k / 28
    _garden_flowers[k % 3].append(
        (math.cos(a) * 3.6, -2 + math.sin(a) * 3.6, 0.25, 0.4, 0.4, 0.32))
for i, fb in enumerate(_garden_flowers):
    merged_boxes(f"花环花{i}", fb, flower_cols[i])
merged_spheres("升旗台灌木", [(math.cos(2*math.pi*k/14) * 4.4,
                                -2 + math.sin(2*math.pi*k/14) * 4.4, 0.62, 0.42)
                               for k in range(14)], HEDGE, seg=6, rings=4)

# --- 操场: 起跑线/道次号码/跳远沙坑/铅球区/球门网/看台横幅旗帜 ---
merged_boxes("跑道起跑线", [(138, -12, 0.26, 50, 0.55, 0.05),
                            (138, 72, 0.26, 50, 0.55, 0.05)], WHITE)
for i in range(6):
    flat_text(f"道次号码{i+1}", str(i + 1), 116 + i * 8.8, -15.6, 0.28, 2.4, WHITE)
merged_boxes("跳远沙坑", [(113.8, 46, 0.26, 3.6, 10, 0.14)], SAND)
merged_boxes("跳远助跑道", [(113.8, 33, 0.26, 1.4, 15, 0.06)], TRACK)
merged_boxes("跳远起跳板", [(113.8, 40.6, 0.3, 1.6, 0.35, 0.08)], WHITE)
bpy.ops.mesh.primitive_torus_add(major_segments=28, minor_segments=6, major_radius=1.07,
    minor_radius=0.09, location=(160, 60, 0.34))
o = bpy.context.object; o.name = "铅球投掷圈"; o.data.materials.append(WHITE)
merged_beams("铅球扇区线", [((160, 60, 0.36), (156.2, 71, 0.36), 0.16),
                             ((160, 60, 0.36), (163.6, 71, 0.36), 0.16)], WHITE)
_net_beams = []
for sgn in (-1, 1):  # 两端球门网(后框+顶网+侧网格)
    gy = 30 + sgn * 34
    by = gy + sgn * 1.9
    _net_beams += [((134.35, by, 0.5), (134.35, by, 2.4), 0.07),
                   ((141.65, by, 0.5), (141.65, by, 2.4), 0.07),
                   ((134.35, by, 2.4), (141.65, by, 2.4), 0.07),
                   ((134.35, gy, 2.4), (134.35, by, 2.4), 0.07),
                   ((141.65, gy, 2.4), (141.65, by, 2.4), 0.07)]
    for i in range(9):  # 后网竖线
        nx_ = 134.35 + i * 0.9125
        _net_beams.append(((nx_, by, 0.5), (nx_, by, 2.4), 0.035))
    for zz in (1.0, 1.5, 2.0):  # 后网横线
        _net_beams.append(((134.35, by, zz), (141.65, by, zz), 0.035))
merged_beams("足球门网", _net_beams, mat("球网灰", (0.82, 0.84, 0.86), 0.6))
box("看台横幅", 112.95, 30, 7.75, 0.16, 32, 1.65, BANNER)
facing_text("看台横幅字", "拼搏进取 勇创佳绩", (113.1, 30, 8.58), 1.18, WHITE,
            (0, 1, 0), (0, 0, 1), (1, 0, 0))
_flag_poles, _flags = [], {}
_FLAG_COLS = [(0.75,0.15,0.15),(0.15,0.35,0.75),(0.95,0.75,0.15),(0.20,0.60,0.30),(0.90,0.45,0.10)]
for i, fy in enumerate((12, 21, 30, 39, 48)):
    _flag_poles.append((109, fy, 9.95, 0.12, 0.12, 2.3))
    _flags.setdefault(_FLAG_COLS[i], []).append((109.8, fy, 11.35, 1.55, 0.06, 0.85))
merged_boxes("看台旗杆", _flag_poles, METAL)
for idx, (col, boxes_) in enumerate(sorted(_flags.items())):
    merged_boxes(f"看台彩旗{idx}", boxes_, mat(f"彩旗{idx}", col, 0.6))

# --- 广场地面拼花(灰色系环+放射线, 不用红圆) ---
for ri, rr in enumerate((7, 11, 15)):
    bpy.ops.mesh.primitive_torus_add(major_segments=48, minor_segments=5, major_radius=rr,
        minor_radius=0.17, location=(0, -22, 0.3))
    o = bpy.context.object; o.name = f"广场拼花环{ri}"
    o.data.materials.append(mat("拼花灰", (0.42, 0.42, 0.44)))
_radial = []
for k in range(12):
    a = math.radians(k * 30)
    _radial.append(((math.cos(a)*7, -22 + math.sin(a)*7, 0.32),
                    (math.cos(a)*15, -22 + math.sin(a)*15, 0.32), 0.2))
merged_beams("广场拼花放射线", _radial, mat("拼花灰2", (0.42, 0.42, 0.44)))

# --- 道路: 减速带/路缘石/残疾人车位/校车 ---
_bump_y, _bump_b = [], []
for i in range(15):  # 校门内减速带(黄黑相间)
    (_bump_y if i % 2 == 0 else _bump_b).append((-8.4 + i * 1.2, -60, 0.25, 1.2, 0.95, 0.18))
for i in range(13):  # 西侧道路减速带
    (_bump_y if i % 2 == 0 else _bump_b).append((-157.2 + i * 1.2, -20, 0.2, 1.2, 0.95, 0.18))
merged_boxes("减速带黄", _bump_y, mat("减速带黄", (0.92, 0.72, 0.12)))
merged_boxes("减速带黑", _bump_b, mat("减速带黑", (0.10, 0.10, 0.11)))
merged_boxes("路缘石", [(-116, -91.5, 0.2, 108, 0.55, 0.32), (116, -91.5, 0.2, 108, 0.55, 0.32),
                        (-141.5, 15, 0.2, 0.55, 210, 0.32)], mat("路缘石色", (0.62, 0.62, 0.60)))
merged_boxes("残疾人车位", [(58, -52, 0.21, 5.4, 11, 0.05), (-55, -52, 0.21, 5.4, 11, 0.05)],
             mat("无障碍蓝", (0.15, 0.35, 0.75)))
# 校车(黄色大巴, 停校门内东侧)
BUS = mat("校车黄", (0.95, 0.72, 0.10), 0.4)
box("校车车身", 46, -64.85, 0.8, 11, 2.6, 2.55, BUS, bevel=0.22)
box("校车车顶", 46, -64.85, 3.35, 10.4, 2.3, 0.28, mat("校车顶黄", (0.96, 0.84, 0.45), 0.45))
merged_boxes("校车车窗", [(46, -66.18, 2.15, 10.2, 0.08, 0.95), (46, -63.52, 2.15, 10.2, 0.08, 0.95),
                          (51.52, -64.85, 2.0, 0.08, 2.2, 1.1)], DARK)
merged_boxes("校车腰线", [(46, -66.2, 1.55, 10.6, 0.06, 0.3), (46, -63.5, 1.55, 10.6, 0.06, 0.3)], BANNER)
for wx in (42.5, 49.5):
    for wy in (-66.0, -63.7):
        bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.5, depth=0.35,
            location=(wx, wy, 0.75), rotation=(math.radians(90), 0, 0))
        o = bpy.context.object; o.name = "校车轮"; o.data.materials.append(mat("轮胎2", (0.05, 0.05, 0.06)))
text_obj("校车字", "校 车", 46, -66.45, 1.12, 0.8, DARK)

# --- 建筑装饰: 窗帘/走廊栏杆/太阳能热水器/空调管线/墙面标语 ---
_rng2 = _random.Random(20270102)
_curtains, _rails_h, _rails_v, _ac_pipes = [], [], [], []
for nm, x, y, sx, sy, fl in BLDGS:
    nx = int(sx // 4)
    for f in range(fl):
        z = f * 3.6 + 1.22
        for i in range(nx):  # 南面约25%窗挂窗帘
            if _rng2.random() < 0.25:
                wx = x - sx*0.46 + (i + 0.5) * (sx*0.92 / max(nx, 1))
                if nm == "主楼" and abs(wx - x) < 23:
                    continue
                _curtains.append((wx, y - sy/2 - 0.115, z, sx*0.92/max(nx,1)*0.6, 0.04, 1.28))
        if nm != "主楼" and f >= 1:  # 南面走廊栏杆(横杆+立柱)
            ry = y - sy/2 - 0.3
            for rz in (f * 3.6 + 0.35, f * 3.6 + 0.78):
                _rails_h.append((x, ry, rz, sx * 0.94, 0.07, 0.07))
            px = x - sx/2 + 2
            while px < x + sx/2 - 1:
                _rails_v.append((px, ry, f * 3.6 + 0.08, 0.06, 0.06, 0.78))
                px += 6.5
    offs = (-30, 30) if nm == "主楼" else (-sx/4, sx/4)  # 空调排水管
    for dx in offs:
        _ac_pipes.append((x + dx + 0.72, y - sy/2 - 0.5, 0.3, 0.11, 0.11, 2.55))
merged_boxes("窗帘", _curtains, CURTAIN)
merged_boxes("走廊栏杆横杆", _rails_h, METAL)
merged_boxes("走廊栏杆立柱", _rails_v, METAL)
merged_boxes("空调管线", _ac_pipes, EQUIP)
_heater_stands = []
for nm, x, y, sx, sy, fl in BLDGS:  # 屋顶太阳能热水器(横置水箱+斜板)
    h = fl * 3.6
    hx, hy = x - sx/4 + 1.5, y - sy/4
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.55, depth=2.4,
        location=(hx, hy + 0.95, h + 1.8), rotation=(0, math.radians(90), 0))
    o = bpy.context.object; o.name = f"{nm}_太阳能水箱"; o.data.materials.append(EQUIP)
    _panel = box(f"{nm}_太阳能板", hx, hy - 0.1, h + 0.95, 2.4, 1.7, 0.12, GLASS)
    _panel.rotation_euler = (math.radians(28), 0, 0)
    for dx in (-1.0, 1.0):
        _heater_stands.append((hx + dx, hy + 0.8, h + 0.5, 0.14, 0.14, 0.85))
        _heater_stands.append((hx + dx, hy - 0.7, h + 0.5, 0.14, 0.14, 0.35))
merged_boxes("太阳能支架", _heater_stands, METAL)
text_obj("主楼标语左", "学思并重", -30.5, 8.72, 14.45, 2.1)
text_obj("主楼标语右", "持续发展", 30.5, 8.72, 14.45, 2.1)
text_obj("东楼标语左", "面向全体", 73, 13.62, 14.45, 2.1)
text_obj("东楼标语右", "关注个性", 99, 13.62, 14.45, 2.1)

# --- 小品: 文化石/石桌石凳/健身器材/乒乓球台/篮板方框 ---
box("文化石底座", 38, -2, 0.25, 5.2, 2.6, 0.45, PLAZA)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(38, -2, 1.35))
_rock = bpy.context.object; _rock.name = "文化石"
_rock.dimensions = (4.6, 2.0, 2.5); _rock.rotation_euler = (0, 0, math.radians(-6))
_rock.data.materials.append(STONE)
text_obj("文化石字", "秦宁", 38, -3.25, 1.35, 1.05)
def _stone_table(cx, cy, cz):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.95, depth=0.16,
        location=(cx, cy, cz + 0.72))
    o = bpy.context.object; o.name = "石桌"; o.data.materials.append(STONE)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.32, depth=0.64,
        location=(cx, cy, cz + 0.32))
    o = bpy.context.object; o.name = "石桌柱"; o.data.materials.append(STONE)
    for dx, dy in ((1.45, 0), (-1.45, 0), (0, 1.45), (0, -1.45)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.34, depth=0.45,
            location=(cx + dx, cy + dy, cz + 0.225))
        o = bpy.context.object; o.name = "石凳"; o.data.materials.append(STONE)
_stone_table(-88, 90, 0.6)    # 圆形花园中心
_stone_table(-118, 30, 0.0)   # 西侧空地
_fit_beams, _fit_boxes = [], []
for dx in (-0.55, 0.55):  # 双杠
    _fit_beams.append(((-130 + dx, 6.5, 1.55), (-130 + dx, 9.5, 1.55), 0.09))
    for dy in (6.7, 9.3):
        _fit_boxes.append((-130 + dx, dy, 0, 0.1, 0.1, 1.55))
for dx in (-1.3, 1.3):  # 单杠
    _fit_boxes.append((-126 + dx, 13.5, 0, 0.12, 0.12, 2.5))
_fit_beams.append(((-127.3, 13.5, 2.5), (-124.7, 13.5, 2.5), 0.08))
for dx in (-0.8, 0.8):  # 扭腰器
    _fit_boxes.append((-128 + dx, 17.5, 0, 0.12, 0.12, 1.05))
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.42, depth=0.1,
        location=(-128 + dx, 17.5, 1.12))
    o = bpy.context.object; o.name = "扭腰盘"
    o.data.materials.append(mat("健身蓝", (0.16, 0.38, 0.72), 0.5))
merged_beams("健身器材杠", _fit_beams, mat("健身蓝2", (0.16, 0.38, 0.72), 0.5))
merged_boxes("健身器材柱", _fit_boxes, mat("健身蓝3", (0.16, 0.38, 0.72), 0.5))
_tt_tops, _tt_lines, _tt_legs, _tt_nets = [], [], [], []
for tx in (120, 138, 156):  # 乒乓球台(篮球场南侧)
    _tt_tops.append((tx, -62, 0.72, 2.74, 1.53, 0.09))
    _tt_lines += [(tx, -62, 0.82, 2.74, 0.05, 0.02), (tx, -62.74, 0.82, 2.74, 0.05, 0.02),
                  (tx, -61.26, 0.82, 2.74, 0.05, 0.02)]
    _tt_nets.append((tx, -62, 0.81, 0.05, 1.7, 0.16))
    for dx in (-1.15, 1.15):
        for dy in (-0.6, 0.6):
            _tt_legs.append((tx + dx, -62 + dy, 0, 0.09, 0.09, 0.72))
merged_boxes("乒乓球台面", _tt_tops, mat("乒乓蓝", (0.12, 0.30, 0.62), 0.45))
merged_boxes("乒乓球台线", _tt_lines, WHITE)
merged_boxes("乒乓球网", _tt_nets, mat("球网深", (0.15, 0.20, 0.28), 0.6))
merged_boxes("乒乓球台腿", _tt_legs, METAL)
_board_frames = []
for i in range(3):  # 篮板红色方框
    for j in range(2):
        cx, cy = 122 + i * 16, -47 + j * 18
        fy = cy + 6.5
        _board_frames += [(cx - 0.32, fy, 3.12, 0.07, 0.05, 0.62),
                          (cx + 0.32, fy, 3.12, 0.07, 0.05, 0.62),
                          (cx, fy, 3.7, 0.71, 0.05, 0.07),
                          (cx, fy, 3.12, 0.71, 0.05, 0.07)]
merged_boxes("篮板方框", _board_frames, BANNER)

# --- 人物追加: 看台观众/跑道学生/校门口值日/乒乓球/健身/花园 ---
_people.clear(); _heads.clear(); _hair.clear()
for _ in range(26):  # 看台观众
    _row = _rng.randrange(5)
    _person(111.3 - _row * 1.05, _rng.uniform(12, 48), 5.5 + _row * 0.55)
for _ry in (-6, 14, 30, 58):  # 西侧跑道(避开沙坑)
    _person(114.5, _ry + _rng.uniform(-2, 2), 0.25)
for _ry in (2, 22, 44, 66):  # 东侧跑道
    _person(161.5, _ry + _rng.uniform(-2, 2), 0.25)
for _px, _py in ((-10, -57), (10, -57), (-16, -63), (16, -63)):  # 校门口值日生
    _person(_px, _py, 0.25)
for tx in (120, 138, 156):  # 乒乓球对打
    _person(tx - 1.9, -62, 0.0); _person(tx + 1.9, -62, 0.0)
_person(-128.6, 8, 0.0); _person(-126, 12.2, 0.0); _person(-127.2, 17.5, 0.0)  # 健身区
for _px, _py in ((-91.5, 87), (-84.5, 87), (-91.5, 93), (-84.5, 93)):  # 花园石桌边
    _person(_px, _py, 0.42)
for idx, (col, boxes_) in enumerate(sorted(_people.items())):
    if boxes_:
        merged_boxes(f"学生校服追加{idx}", boxes_, mat(f"校服追加{idx}", col))
merged_spheres("学生头追加", _heads, _SKIN, seg=6, rings=4)
merged_boxes("学生头发追加", _hair, _HAIRM)
_people.clear(); _heads.clear(); _hair.clear()

# --- 低模云朵(高空球团; 查看器夜景隐藏, 俯视渲染隐藏) ---
_cloud_ells = []
for (cx, cy, cz, s) in ((-178, -82, 132, 1.0), (-72, 158, 142, 1.15), (56, -128, 126, 0.9),
                         (152, 122, 138, 1.05), (188, -42, 122, 0.85), (-188, 78, 146, 1.1),
                         (98, 168, 132, 0.95), (-142, -128, 140, 0.85)):
    for (dx, dy, dz, r) in ((0, 0, 0, 8.5), (-7.5, 1.5, -0.8, 6.0), (7.5, -1.0, -0.6, 6.4),
                            (-3.5, -2.5, 1.6, 5.2), (4.0, 2.5, 1.4, 5.6), (0.5, 0, 2.6, 5.8)):
        _cloud_ells.append((cx + dx * s, cy + dy * s, cz + dz * s,
                            r * s * 1.45, r * s * 0.95, r * s * 0.52))
merged_ellipsoids("云朵", _cloud_ells, CLOUDMAT, seg=8, rings=5)


# ---------- 相机 + 灯光 + 世界 ----------
bpy.ops.object.camera_add(location=(185, -245, 175), rotation=(math.radians(58), 0, math.radians(38)))
cam = bpy.context.object; cam.name = "航拍相机"; cam.data.lens = 30
bpy.context.scene.camera = cam
bpy.ops.object.light_add(type='SUN', location=(80, -60, 160), rotation=(math.radians(50), 0, math.radians(35)))
bpy.context.object.data.energy = 4
world = bpy.data.worlds['World']; world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.76, 0.90, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.45

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT' if hasattr(scene, 'eevee') else 'BLENDER_EEVEE'
try:
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception:
    scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1920; scene.render.resolution_y = 1080

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "qinning_school.blend")
bpy.ops.wm.save_as_mainfile(filepath=out)
print("SAVED", out, "objects:", len(bpy.data.objects))
