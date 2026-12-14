@echo off
chcp 65001 > nul
echo Остановка сервера PostgreSQL 16...
"D:\projects\_deps\pgsql\bin\pg_ctl.exe" -D "D:\projects\_deps\pgdata" stop -m fast
pause
