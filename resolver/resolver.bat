@echo off
rem
rem Purpose: to run a standalone resolver
rem   or to connect to a CDS and control the resolution
rem   or to connect to a CDS and view the resolution
rem

set LIBDIR=%~dp0\lib

set params=
set has_speed=
set has_single_step=

:loop
if "%~1"=="" goto :continue
set "arg=%~1"
if "%arg%"=="--speed" set "has_speed=1"
if "%arg:~0,8%"=="--speed=" set "has_speed=1"
if "%arg%"=="--singleStep" set "has_single_step=1"
if "%arg:~0,13%"=="--singleStep=" set "has_single_step=1"
set params=%params% %1
shift
goto :loop

:continue

if not defined has_speed set params=%params% --speed 1.3
if not defined has_single_step set params=%params% --singleStep

java -Xmx4096m -cp "%LIBDIR%\*" org.icpc.tools.resolver.Resolver %params%
