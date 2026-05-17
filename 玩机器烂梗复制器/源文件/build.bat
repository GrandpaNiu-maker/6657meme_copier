@echo off
chcp 65001 >nul
echo ================================
echo   玩机器烂梗复制器 - 打包构建
echo ================================
echo.

pyinstaller ^
    --onefile ^
    --windowed ^
    --name "MemeCopier" ^
    --icon=6657.ico ^
    --add-data "6657.ico;." ^
    --hidden-import tkinter ^
    --hidden-import tkinter.ttk ^
    --hidden-import urllib.request ^
    --hidden-import json ^
    --hidden-import ssl ^
    --hidden-import threading ^
    --hidden-import socket ^
    --clean ^
    --noconfirm ^
    meme_copier.py

echo.
echo ================================
echo   构建完成!
echo   输出文件: dist\MemeCopier.exe
echo ================================
pause
