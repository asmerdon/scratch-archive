@echo off
rem Rebuild the site from raw\ (needs Python with Pillow)
cd /d "%~dp0"
python rebuild_text.py && python watchers.py && python build.py
