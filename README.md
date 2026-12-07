# Практика по CI/CD. Зелёный пайплайн, сломанный релиз

За два часа расследуйте сбой после обновления API, откатите сервис, добавьте проверку совместимости в GitHub Actions и выпустите исправленный релиз.

## Что у вас есть

- `checkout-web` показывает экран заказа и получает стоимость из `pricing-api`. Кнопка вызывает `GET /api/checkout`, а за ним следует запрос `GET /quote`. Зафиксируйте `checkout-web` как сервис другой команды. Его версия одинакова во всех прогонах.
- `v0.1.0` и `v0.2.0` воспроизводят два исходных релиза `pricing-api`. Смена формата ответа в `v0.2.0` проходит модульные тесты, но расчёт заказа перестаёт работать. Образ `v0.3.0` собирается из текущего кода и до исправления тоже воспроизводит сбой.
- Базовый workflow запускает `pytest`. При пуше Git-тега `v*` он также собирает образ для Linux x86-64 и ARM64 и отправляет его в GitHub Container Registry (GHCR). Оттуда другая машина или окружение может скачать готовый образ нужной версии без повторной сборки.

## Подготовка

Для локального стенда нужны Docker и Docker Compose. На macOS и Windows запустите Docker Desktop. На Windows выберите режим Linux-контейнеров. На Linux подойдёт Docker Engine с плагином Compose. Для шагов с GitHub Actions нужен свой публичный репозиторий с включённым Actions.

1. Создайте [форк public_code](https://github.com/kaldihin/public_code/fork) в аккаунте одного участника команды. На странице **Create a new fork** можно указать имя `ci-cd-lab`.
2. Откройте вкладку **Actions** в своём форке и нажмите кнопку включения workflows. [Документация GitHub](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflows-in-forked-repositories)
3. Клонируйте форк команды. Возьмите адрес через **Code → HTTPS** на странице форка.

```bash
git clone https://github.com/YOUR_LOGIN/ci-cd-lab.git
cd ci-cd-lab
```

После коммита отправляйте изменения через `git push origin main`. `origin` уже указывает на форк команды. Релизные теги также отправляйте в `origin`.

## 1. Воспроизведите сбой · 20 минут

В корне проекта соберите экран заказа и образы API `v0.1.0`, `v0.2.0` и `v0.3.0` одной командой `build`. Затем запустите `v0.1.0`.

**macOS и Linux**

```bash
./scripts/lab.sh build
./scripts/lab.sh use v0.1.0
```

**Windows (PowerShell)**

```powershell
.\scripts\lab.cmd build
.\scripts\lab.cmd use v0.1.0
```

Откройте [экран заказа](http://127.0.0.1:8080) и нажмите **Рассчитать стоимость**. Затем переключите API на `v0.2.0` через `./scripts/lab.sh use v0.2.0` или `.\scripts\lab.cmd use v0.2.0`. Повторите расчёт. Сравните ответы двух сервисов. В PowerShell используйте `curl.exe`.

```bash
curl -i http://127.0.0.1:8000/health
curl -sS http://127.0.0.1:8000/quote
curl -i http://127.0.0.1:8080/api/checkout
```

Если порты `8000` или `8080` заняты, задайте `PRICING_PORT` и `CHECKOUT_PORT` до запуска. В Bash используйте `export CHECKOUT_PORT=8081`, в PowerShell — `$env:CHECKOUT_PORT = "8081"`. Подставьте новый порт в адрес браузера и команды проверки.

## 2. Восстановите расчёт · 15 минут

Переключите стенд на ранее собранный образ `v0.1.0` через `use v0.1.0`. Проверьте версию через `GET http://127.0.0.1:8000/version` и подтвердите расчёт в браузере.

## 3. Добавьте проверку совместимости · 45 минут

Дополните workflow `.github/workflows/ci-cd.yml`. На релизном теге он должен поднять в Compose собранный API нужной версии и готовый `checkout-web`. Проверьте, что `GET /api/checkout` возвращает HTTP `200` и ожидаемую стоимость. Сбой этой проверки должен блокировать `publish`. В `compose.yml` образ и версию для сборки можно задать через `IMAGE` и `PRICING_VERSION`.

Закоммитьте и отправьте изменение workflow в свой репозиторий. Затем отправьте тег `v0.2.0` на коммит с проверкой.

```bash
git tag v0.2.0
git push origin v0.2.0
```

Во вкладке **Actions** у этого запуска должны быть успешные модульные тесты, упавшая проверка совместимости и пропущенная публикация.

## 4. Выпустите совместимую версию · 25 минут

Измените ответ для новых версий `pricing-api` так, чтобы сервис поддерживал оба поля, `total` и `amount`. Исторический формат `v0.1.0` и `v0.2.0` нужен для повторного прогона инцидента. Проверьте новый образ локально.

**macOS и Linux**

```bash
./scripts/lab.sh build
./scripts/lab.sh use v0.3.0
```

**Windows (PowerShell)**

```powershell
.\scripts\lab.cmd build
.\scripts\lab.cmd use v0.3.0
```

После успешного расчёта закоммитьте и отправьте исправление. Выпустите `v0.3.0`.

```bash
git tag v0.3.0
git push origin v0.3.0
```

Проверьте успешную проверку совместимости и наличие образа `v0.3.0` в **Packages**.

### Скачайте и разверните опубликованный образ

Откройте пакет в **Packages** и найдите тег `v0.3.0`. При первой публикации GHCR создаёт приватный пакет, даже если исходный репозиторий публичный. Для публичного учебного образа можно включить **Public** в **Package settings → Change visibility**. Если пакет приватный, войдите через `docker login ghcr.io -u YOUR_LOGIN` и введите в поле пароля токен GitHub classic с правом `read:packages`. [Документация GitHub Container Registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry)

Подставьте имя владельца и репозитория в нижнем регистре. Команда одинаковая в Bash и PowerShell.

```bash
docker pull ghcr.io/your_login/your_repo:v0.3.0
```

Передайте Compose тот же адрес образа. Compose возьмёт уже скачанный `pricing-api` и локальный `checkout-web`, который был собран на первом шаге.

**macOS и Linux**

```bash
IMAGE=ghcr.io/your_login/your_repo:v0.3.0 docker compose up --no-build --pull never --wait
```

**Windows (PowerShell)**

```powershell
$env:IMAGE = "ghcr.io/your_login/your_repo:v0.3.0"
docker compose up --no-build --pull never --wait
Remove-Item Env:IMAGE
```

Проверьте через `docker compose images pricing-api`, что контейнер запущен из `ghcr.io/…:v0.3.0`. В браузере стоимость заказа должна составить **1 250 ₽**.

## Приёмка · 15 минут

Покажите расчёт на `v0.1.0` после отката, неуспешный запуск Actions на `v0.2.0` с пропущенной публикацией и работающий расчёт с образом `v0.3.0`, скачанным из GHCR.

После демонстрации остановите стенд через `./scripts/lab.sh down` на macOS и Linux или `.\scripts\lab.cmd down` на Windows.

## 5. Дополнительное задание. Проверьте Dockerfile с Trivy · 20 минут

Добавьте в `.github/workflows/ci-cd.yml` отдельную job, которая запускает Trivy на корневом `Dockerfile` сервиса `pricing-api`. Проверка должна запускаться на pull request и релизных тегах `v*`. Добавьте её в зависимости `publish` наряду с тестами и проверкой совместимости.

1. Сначала запустите workflow с исходным `Dockerfile`. В логе Trivy должно быть замечание `AVD-DS-0002` уровня `HIGH`. Убедитесь, что job завершилась с ошибкой. При таком результате на релизном теге `publish` должна получить статус `Skipped`.
2. Исправьте `Dockerfile`, чтобы приложение запускалось от пользователя без прав root. Пересоберите образ, запустите стенд и проверьте расчёт в браузере.
3. Покажите два запуска GitHub Actions. В первом job с Trivy падает с `AVD-DS-0002`, во втором она проходит после исправления.

Подсказка. Используйте `trivy config` и найдите в документации параметры `--severity` и `--exit-code`. Ограничьте проверку корневым `Dockerfile`, чтобы в неё не попал `checkout_web/Dockerfile`. [Документация Trivy](https://trivy.dev/docs/latest/guide/scanner/misconfiguration/)
