from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI

from config.buses import register_all_handlers


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    register_all_handlers()
    yield


def create_app() -> FastAPI:
    app = FastAPI(lifespan=lifespan)

    # Mount context routers here as they are created.
    # Example:
    #
    # from contexts.ordering.ports.urls import router as ordering_router
    # app.include_router(ordering_router, prefix="/api/v1")

    return app


app = create_app()
