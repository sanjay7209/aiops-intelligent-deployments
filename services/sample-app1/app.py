from fastapi import FastAPI
import uvicorn
import os
import random

app = FastAPI(title="sample-app")

VERSION = os.getenv("VERSION", "dev")
FAIL_RATE = float(os.getenv("FAIL_RATE", "0.0"))  # e.g. 0.2 to simulate errors

@app.get("/health")
def health():
    return {"status": "ok", "version": VERSION}

@app.get("/api")
def api():
    if random.random() < FAIL_RATE:
        return {"error": "simulated failure", "version": VERSION}
    return {"message": "hello from sample-app", "version": VERSION}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)
