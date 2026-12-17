@echo off
rem Rebuilds "Scratch Archive.exe". Close the archive first (tray icon, Exit).
cd /d "%~dp0"
C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /nologo /target:winexe /out:"..\Scratch Archive.exe" Launcher.cs
