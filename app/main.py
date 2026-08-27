from fastapi import FastAPI
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.database import Base, engine
from app.limiter import limiter
from app.routers import auth_router, links_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="LinkShrink API",
    description="A small, well-tested URL shortener API built with FastAPI, SQLAlchemy and JWT auth.",
    version="1.0.0",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok"}


app.include_router(auth_router.router)
# links_router registers a catch-all GET /{code} redirect, so it must be
# included last or it will shadow every route registered after it.
app.include_router(links_router.router)
