from __future__ import annotations

from fastapi import FastAPI

from app.api.routes_books import router as books_router
from app.api.routes_review import router as review_router


app = FastAPI(title="kdp-book-factory")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(books_router)
app.include_router(review_router)
