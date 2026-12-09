@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo   好房子 · 三维可视化系统
echo   正在启动本地服务 http://localhost:8080
echo   关闭本窗口即停止服务
echo ============================================
echo.
echo 提示：直接双击 index.html 也能运行（使用内嵌模型）；
echo       通过 http 打开时直接读取 .glb，加载更快。
echo.
start "" http://localhost:8080/index.html
python -m http.server 8080
if errorlevel 1 (
  echo.
  echo 未找到 python，尝试用 node...
  npx --yes http-server -p 8080 -c-1
)
pause
