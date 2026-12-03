import os

from fastapi import FastAPI


app = FastAPI()
QUOTE_TOTAL = 1250


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/version")
def version() -> dict[str, str]:
    return {"version": os.getenv("APP_VERSION", "dev")}


@app.get("/quote")
def quote() -> dict[str, int]:
    release = version()["version"]
    if release == "v0.1.0":
        return {"total": QUOTE_TOTAL}
    if release == "v0.2.0":
        return {"amount": QUOTE_TOTAL}
    # The branches above preserve the two images used to demonstrate the incident.
    # New releases use this response.
    return {"amount": QUOTE_TOTAL}
