from fastapi import FastAPI

from app.api.trips import router as trips_router

app = FastAPI(title="KEMET Trip Planning (example)", version="0.1.0")
app.include_router(trips_router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
