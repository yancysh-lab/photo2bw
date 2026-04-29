"""
Photo2BW - 彩色图片转黑白工具
入口文件
"""
import sys
import os

# 判断是否为打包环境
if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
    # PyInstaller 打包后的环境
    base_path = sys._MEIPASS
else:
    # 开发环境
    base_path = os.path.dirname(__file__)

sys.path.insert(0, os.path.join(base_path, 'src'))

from gui import main

if __name__ == "__main__":
    main()