# Photo2BW - 彩色图片转黑白工具

## 运行方式

### 方式一：直接运行 Python 脚本
```bash
pip install pillow numpy
python main.py
```

### 方式二：打包成 .exe（Windows）

```bash
# 安装依赖
pip install pillow numpy pyinstaller

# 打包（使用 spec 文件自动处理 tkinter/PIL 依赖）
pyinstaller Photo2BW.spec --clean
```

或者直接双击运行 `build.bat`

打包完成后，exe 文件在 `dist/Photo2BW.exe`

## 功能说明

- 支持单张图片转换
- 支持文件夹批量转换
- 三种转换模式：细腻灰度、高对比度、缩图日记风
- 实时预览
- 输出目录可选

## 文件结构

```
photo2bw/
├── main.py          # 入口
├── src/
│   ├── converter.py  # 核心转换逻辑
│   └── gui.py       # GUI界面
├── requirements.txt # 依赖
├── build.bat       # 打包脚本
└── SPEC.md        # 设计文档