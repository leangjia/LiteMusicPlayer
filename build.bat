@echo off
echo 正在构建 悦音轻听 LiteMusic Player...

pip install pyinstaller -i https://mirrors.aliyun.com/pypi/simple
pyinstaller --onefile --noconsole --name LiteMusicPlayer ^
            --add-data "*.py;." ^
            --exclude-module PyQt5 ^
            --exclude-module matplotlib ^
            --hidden-import pygame.mixer ^
            main.py

echo 构建完成！输出文件: dist/LiteMusicPlayer.exe
echo 体积预估: 3-5MB
pause