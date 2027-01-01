# 秦宁中学 3D 模型

陕西师范大学吴忠市秦宁中学 Blender 低模，比例近似，非测绘。

## 内容

- `index.html` — 单文件 3D 查看页（内嵌 GLB 模型，浏览器打开即可旋转/缩放，含视角切换与新楼高亮；首次打开需联网加载 three.js）
- `build_qinning.py` — Blender 建模脚本，运行后生成 `qinning_school.blend`
- `make_viewer.py` — 把导出的 `qinning_school.glb` 打包成单文件 HTML 查看页

## 重建模型

```sh
blender -b --python build_qinning.py
```

## 说明

- 布局对照 2026 年公开卫星影像修正；西侧新建教学楼按新闻报道建筑面积 3760㎡ 建模（4 层），二楼连廊位于东边。
- 校名墙与钟楼文字为真实汉字文本对象（Noto Sans CJK）。
