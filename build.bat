@echo off
echo ===== Photo2BW 打包脚本 =====
echo.
echo 正在安装依赖...
pip install Pillow numpy pyinstaller

echo.
echo 正在打包...
pyinstaller Photo2BW.spec --clean

echo.
echo ===== 打包完成 =====
echo 输出: dist\Photo2BW.exe
pause
