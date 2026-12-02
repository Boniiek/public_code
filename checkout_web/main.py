import json
import os
from pathlib import Path
from urllib.request import urlopen

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse


app = FastAPI()
PAGE = Path(__file__).with_name("index.html")


@app.get("/")
def checkout_page() -> FileResponse:
    return FileResponse(PAGE, media_type="text/html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/checkout")
def calculate_total() -> dict[str, int]:
    pricing_url = os.getenv("PRICING_URL", "http://127.0.0.1:8000").rstrip("/")
    try:
        with urlopen(f"{pricing_url}/quote", timeout=3) as response:
            quote = json.load(response)
    except (OSError, ValueError) as error:
        raise HTTPException(status_code=502, detail="Pricing API did not return a valid quote") from error

    if not isinstance(quote, dict) or type(quote.get("total")) is not int:
        raise HTTPException(status_code=502, detail="Pricing API response must contain integer field 'total'")
    return {"total": quote["total"]}
