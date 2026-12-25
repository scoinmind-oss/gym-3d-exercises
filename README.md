# 健身空间 3D 动作建模库（v1.0）

本压缩包整合了健身空间全部 **5 大部位 · 22 个动作** 的 **Web 交互式 3D 演示页面**、**Blender 3.6/4.x 原生建模与动画脚本**，以及结构化动作数据 `exercises.json`，可直接交付给 **Muse 空间部署** 或交给 **ChatGPT Codex 审阅与二次开发**。

---

## 目录结构

```text
gym_3d_package/
├── README.md                     # 本说明文档
├── CODEX_REVIEW_PROMPT.md        # 可直接发给 ChatGPT Codex 的审阅与改进提示词
├── data/
│   └── exercises.json            # 22 个动作的结构化数据（部位/器材/要点/发力感/自检/机位）
├── web/                          # 可直接放进 Muse 空间或任意静态托管的独立网页
│   ├── index.html                # 主入口：5 大部位 · 22 动作完整 3D 交互库（内置浅/深色主题）
│   └── rowing-compare.html       # 专题页：背部 3 个划船动作 + 「2 vs 3 同屏对比」
└── blender/                      # Blender 3.6 / 4.x 原生 Python 建模与关键帧脚本
    ├── build_all_blender.py      # 总入口：一键按 Collection 生成 19 个新动作 + 支持批量导出 .glb
    ├── blender_core.py           # 共享内核（2-Bone IK、发力节奏曲线、材质、人体与器械构建器）
    ├── chest_blender.py          # 胸（5）：跪姿俯卧撑、史密斯卧推、上斜哑铃卧推、蝴蝶机夹胸、低位绳索夹胸
    ├── back_blender.py           # 背（2新）：高位下拉、窄距下拉
    ├── rowing_3d_blender.py      # 背（3已有）：坐姿窄距划船、坐姿宽距划船、单臂哑铃划船
    ├── shoulders_blender.py      # 肩（4）：坐姿史密斯推肩、侧平举、面拉、蝴蝶机反向飞鸟
    ├── arms_blender.py           # 手臂（3）：三头下压、哑铃二头弯举、锤式弯举
    └── legs_blender.py           # 腿（5）：深蹲、腿屈伸、腿弯举、臀桥、站姿提踵
```

---

## 1. 给 Muse：如何直接放进空间

- **最省事（纯静态即开即用）**：直接把 `web/` 文件夹上传到 Muse 的静态空间 / 网站目录，访问 `web/index.html` 即可交互体验全部 22 个 3D 动作（支持 PC 鼠标拖拽旋转、手机双指缩放、慢放、进度条拖动、标准/错误动作切换、浅/深色切换）。
- **无后端依赖、无 Three.js 外链风险**：3D 渲染采用手写原生 WebGL1 引擎（零第三方 3D 库依赖），样式使用标准 `cdn.tailwindcss.com` + 内置完整 CSS 变量，脱离任何特定平台也能直接打开。
- **二次嵌入日常健身网站**：`data/exercises.json` 已抽离好全部 22 个动作的元数据；如需把单个动作的 3D 视口嵌入到训练计划卡片里，可将 `web/index.html` 中的 `buildScene(exId, rep, wrong)` 与 WebGL 引擎封装为独立 JS 模块或组件。

---

## 2. 给 Blender：如何生成 `.blend` 或批量导出 `.glb`

1. 打开 Blender 3.6 或 4.x，切换到顶部 **Scripting** 工作区。
2. 打开 `blender/build_all_blender.py`，点击 **Run Script**（或在命令行运行 `blender --python blender/build_all_blender.py`）。
3. 视口切换到 **Material Preview / Rendered (EEVEE)**，按空格键播放全部 19 个动作的循环动画（背部 3 个划船动作可单独运行 `blender/rowing_3d_blender.py`）。
4. 如需为网站导出独立 3D 模型资产，将 `build_all_blender.py` 中的 `EXPORT_GLB = True` 后再运行，即可在 `blender/glb_exports/` 自动按动作导出 `.glb` 动画文件。

---

## 3. 动作清单统计（共 22 个）

- **胸（5）**：跪姿俯卧撑、史密斯卧推、上斜哑铃卧推、夹胸（蝴蝶机）、低位绳索夹胸
- **背（5）**：高位下拉、窄距下拉、坐姿窄距划船、坐姿宽距划船、哑铃划船
- **肩（4）**：坐姿史密斯推肩、侧平举、面拉、蝴蝶机反向飞鸟
- **手臂（3）**：三头下压、哑铃二头弯举、锤式弯举
- **腿（5）**：深蹲、腿屈伸、腿弯举、臀桥、站姿提踵
