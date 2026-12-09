@echo off
setlocal
set "VIDEO_HOME=%~dp0"

rem Video launcher (CLI-only, no web server / lifecycle).
rem   video.cmd --help                          -> show video CLI help
rem   video.cmd new [path] [--title ...]        -> create empty VideoProject
rem   video.cmd create "intent" -o video.json   -> plan from intent
rem   video.cmd show video.json                 -> summarize a project
rem   video.cmd validate video.json             -> deterministic validation
rem   video.cmd revise video.json "..." --scene <id> [--apply] -> bounded revision
rem   video.cmd render video.json -o out.mp4 [--renderer ffmpeg^|remotion]
rem
rem All args are forwarded to venv\Scripts\video.exe.
rem The caller's working directory is preserved so relative
rem paths (video.json, output.mp4) resolve where you run it.

if not exist "%VIDEO_HOME%venv\Scripts\video.exe" (
    echo [video] video.exe not found under "%VIDEO_HOME%venv\Scripts".
    echo [video] Run "pip install -e ." from "%VIDEO_HOME%" to create it.
    exit /b 1
)

"%VIDEO_HOME%venv\Scripts\video.exe" %*
exit /b %ERRORLEVEL%
