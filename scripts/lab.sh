#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "$0")/.."

case "${1:-}" in
  build)
    docker compose build checkout-web
    for version in v0.1.0 v0.2.0; do
      IMAGE="public-code-pricing:$version" PRICING_VERSION="$version" docker compose build pricing-api
    done
    ;;
  build-candidate)
    IMAGE=public-code-pricing:v0.3.0 PRICING_VERSION=v0.3.0 docker compose build pricing-api
    ;;
  use)
    case "${2:-}" in
      v0.1.0|v0.2.0|v0.3.0) ;;
      *) echo "Выберите версию: v0.1.0, v0.2.0 или v0.3.0" >&2; exit 2 ;;
    esac
    IMAGE="public-code-pricing:$2" PRICING_VERSION="$2" docker compose up --no-build --pull never --wait
    ;;
  down)
    docker compose down
    ;;
  *)
    echo "Использование: ./scripts/lab.sh {build|build-candidate|use <версия>|down}" >&2
    exit 2
    ;;
esac
