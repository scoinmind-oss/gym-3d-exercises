# 健身空间 3D 动作教练

交互式网站覆盖胸、背、肩、手臂和腿部共 22 个动作。网站使用原生 WebGL 绘制动作模型，提供分步提示、关节说明、动作轨迹和正误对照。

## 网站使用

打开 `web/index.html`，或将整个 `web/` 目录部署到静态网站。主页面的样式和脚本都在本地。浏览器需支持 WebGL。

- 选择部位和动作，先看推荐机位。也可拖动模型旋转，使用俯视、侧面等机位观察。
- 用「分段学」逐步观察，用「单次」播放一遍，用「循环」连续播放。
- 切换「起止对照」查看动作两端，或用「正误同屏」比较动作表现。
- 绿圈标示目标发力区域，黄圈提示错误示范中需要留意的部位。点击关节说明查看对应提示。

生成单文件离线版时，在项目根目录运行

```bash
python3 build_offline.py 健身动作教练.html
```

生成的 HTML 已包含主页面所需的样式和脚本，可直接打开。`web/rowing-compare.html` 是独立的划船专题页，仍需联网加载 Tailwind CDN。

## 目录

```text
├── README.md
├── CODEX_REVIEW_PROMPT.md
├── build_offline.py             # 主页面离线打包
├── data/
│   └── exercises.json           # 22 个动作的结构化数据
├── web/
│   ├── index.html               # 3D 动作教练
│   ├── coach-data.js            # 分步与关节提示
│   ├── effort.js                # 发力区域与错误提示
│   ├── range.js                 # 动作范围与轨迹
│   ├── utilities.css            # 本地 Tailwind 样式
│   ├── coach.css
│   ├── player.css
│   ├── trajectory.css
│   ├── comparison.css
│   └── rowing-compare.html      # 划船专题页
└── blender/                     # Blender 建模与动画脚本
    ├── build_all_blender.py
    ├── blender_core.py
    ├── chest_blender.py
    ├── back_blender.py
    ├── rowing_3d_blender.py
    ├── shoulders_blender.py
    ├── arms_blender.py
    └── legs_blender.py
```

## Blender

在 Blender 3.6 或 4.x 的 Scripting 工作区运行 `blender/build_all_blender.py`，或执行 `blender --python blender/build_all_blender.py`。总脚本生成 19 个动作，另外 3 个划船动作可运行 `blender/rowing_3d_blender.py`。如需导出总脚本生成的动画，将其中的 `EXPORT_GLB` 设为 `True`，导出文件将写入 `blender/glb_exports/`。

## 动作清单

- 胸（5）跪姿俯卧撑、史密斯卧推、上斜哑铃卧推、夹胸（蝴蝶机）、低位绳索夹胸
- 背（5）高位下拉、窄距下拉、坐姿窄距划船、坐姿宽距划船、哑铃划船
- 肩（4）坐姿史密斯推肩、侧平举、面拉、蝴蝶机反向飞鸟
- 手臂（3）三头下压、哑铃二头弯举、锤式弯举
- 腿（5）深蹲、腿屈伸、腿弯举、臀桥、站姿提踵
