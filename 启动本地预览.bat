@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo   好房子 · 三维可视化系统
echo   正在启动本地服务 http://localhost:8080
echo   关闭本窗口即停止服务
echo ============================================
echo.
echo 提示：Blender 精修模型（.glb）必须通过 http 加载，
echo       直接双击 index.html 会看不到精修模式。
echo.
start "" http://localhost:8080/index.html
python -m http.server 8080
if errorlevel 1 (
  echo.
  echo 未找到 python，尝试用 node...
  npx --yes http-server -p 8080 -c-1
)
pause
