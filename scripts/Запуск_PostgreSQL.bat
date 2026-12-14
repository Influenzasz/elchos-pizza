@echo off
chcp 65001 > nul
echo Запуск локального сервера PostgreSQL 16 (Elcho's Pizza)...
"D:\projects\_deps\pgsql\bin\pg_ctl.exe" -D "D:\projects\_deps\pgdata" -l "D:\projects\_deps\pg.log" -o "-p 5432 -h 127.0.0.1" start
pause
