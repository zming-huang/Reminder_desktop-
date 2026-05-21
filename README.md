# 桌面长效提醒

一个基于 Python tkinter 的桌面提醒工具，支持添加定时提醒、自动到期弹窗、过期高亮和状态持久化。

## 功能

- **添加提醒** — 输入提醒内容并设置日期和时间（精确到分钟）
- **到期弹窗** — 每 30 秒后台检查一次，到点自动弹出提醒
- **颜色标记**
  - 🟢 黑色 — 待提醒（未过期）
  - 🔴 红色 — 已过期未确认
  - ⚫ 灰色 — 已提醒（标记 ✅）
- **自动排序** — 按时间先后排列，已提醒的项目排后
- **数据持久化** — 提醒数据自动保存到 `reminders_v6.json`，重启不丢失
- **置顶窗口** — 始终保持在桌面最前
- **DPI 自适应** — 支持高分辨率屏幕

## 截图

<!-- 如需添加截图，可将截图放入仓库并在此引用 -->

## 使用方法

### 方式一：直接运行 exe

下载 `dist/reminder.exe`，双击运行即可。数据文件自动生成在同目录下。

### 方式二：源码运行

需要 Python 3.6 以上版本，无需额外依赖（仅使用标准库 `tkinter`）。

```bash
python reminder.pyw
```

### 打包为 exe

项目使用 PyInstaller 打包，现有打包配置可直接使用：

```bash
pip install pyinstaller
pyinstaller reminder.spec
```

## 项目结构

```
reminder_Zming/
├── reminder.pyw       # 主程序
├── reminder.spec      # PyInstaller 打包配置
├── ICON.ico           # 程序图标
├── README.md          # 本文件
├── dist/
│   └── reminder.exe   # 打包好的可执行文件
├── build/             # 打包临时文件
└── reminders_v6.json  # 运行时自动生成的提醒数据（首次运行后出现）
```

## 数据存储

提醒数据以 JSON 格式存储在程序同目录下的 `reminders_v6.json` 文件中。格式如下：

```json
[
  "2026-05-21 14:30 | 开会",
  "✅ 已提醒 2026-05-20 10:00 | 买咖啡"
]
```

## 技术实现

- **界面** — `tkinter` 标准库实现 GUI
- **定时检查** — `root.after(30000, self.check_loop)` 每 30 秒轮询
- **数据持久化** — `json` 模块序列化到本地文件
- **排序逻辑** — 按提醒时间升序排列，已提醒项目保留 **✅** 标记并置灰
- **打包** — PyInstaller，`console=False` 隐藏控制台窗口

## License

MIT
