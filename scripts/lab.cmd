@echo off
setlocal
pushd "%~dp0.." || exit /b 1

if "%~1"=="build" goto build
if "%~1"=="build-candidate" goto build_candidate
if "%~1"=="use" goto use
if "%~1"=="down" goto down
echo Usage: scripts\lab.cmd {build^|build-candidate^|use ^<version^>^|down} >&2
set "lab_status=2"
goto finish

:build
docker compose build checkout-web || goto docker_failed
for %%V in (v0.1.0 v0.2.0) do (
    set "IMAGE=public-code-pricing:%%V"
    set "PRICING_VERSION=%%V"
    docker compose build pricing-api || goto docker_failed
)
goto success

:build_candidate
set "IMAGE=public-code-pricing:v0.3.0"
set "PRICING_VERSION=v0.3.0"
docker compose build pricing-api || goto docker_failed
goto success

:use
if "%~2"=="v0.1.0" goto start
if "%~2"=="v0.2.0" goto start
if "%~2"=="v0.3.0" goto start
echo Choose a version: v0.1.0, v0.2.0 or v0.3.0 >&2
set "lab_status=2"
goto finish

:start
set "IMAGE=public-code-pricing:%~2"
set "PRICING_VERSION=%~2"
docker compose up --no-build --pull never --wait || goto docker_failed
goto success

:down
docker compose down || goto docker_failed

:success
set "lab_status=0"
goto finish

:docker_failed
set "lab_status=1"

:finish
popd
exit /b %lab_status%
