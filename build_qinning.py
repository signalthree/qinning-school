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
# 西墙与原楼对齐(x=-108), 南墙y=53(两楼间7m铺地), 中心(-84.5,63)
building("新建教学楼", -84.5, 63, 47, 20, 4)
box("两楼间铺地", -82, 49.5, 0, 60, 7, 0.25, ROAD)
# 原楼与新楼二楼连廊(层高3.6, 二楼为z=3.6~7.2), 位于东边(用户2026-12-31纠正), 东墙与新楼东墙齐平
box("两楼连廊", -63, 49.5, 3.6, 4, 7, 3.2, RED)  # 2027-01-01 用户: 连廊太宽, 10m->4m, 东墙齐平不变
for sgn in (-1, 1):  # 连廊东西两侧玻璃
    box(f"两楼连廊玻璃{sgn}", -63 + sgn * 2.06, 49.5, 4.2, 0.12, 6.4, 2.0, GLASS)
box("两楼连廊顶", -63, 49.5, 6.8, 5, 8, 0.4, ROOF)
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
box("东庭院连廊", 60, 44, 3.6, 6, 20, 3.2, RED)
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
    bpy.ops.mesh.primitive_cylinder_add(radius=0.25 * s, depth=2.5 * s, location=(x, y, 1.25 * s))
    t = bpy.context.object; t.name = "树干"; t.data.materials.append(mat("树干", (0.35, 0.25, 0.18)))
    bpy.ops.mesh.primitive_ico_sphere_add(radius=2.2 * s, location=(x, y, 4.2 * s))
    c = bpy.context.object; c.name = "树冠"; c.data.materials.append(GREEN)
for x in range(-45, 50, 15):
    tree(x, -40); tree(x, 2)
for y in range(-30, 60, 18):
    tree(-58, y); tree(58, y)

# ---------- 细节优化 (2027-01-01) ----------
BLDGS = [  # name,x,y,sx,sy,floors
    ("主楼",0,22,78,26,5),("西侧教学楼",-82,34,52,24,5),("新建教学楼",-84.5,63,47,20,4),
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
    cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.12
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
bpy.ops.mesh.primitive_torus_add(major_radius=7, minor_radius=0.18, location=(0,-18,0.35))
o=bpy.context.object; o.name="广场中心圆"; o.data.materials.append(RED)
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
