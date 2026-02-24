from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exception_handlers import HTTPException ,request_validation_exception_handler

from contextlib import asynccontextmanager


from  core.config import settings
from core.security import configure_swagger

import routers
import routers


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 🔹 Startup logic
    # await create_tables()
    yield


app = FastAPI(
    title="Job Story API",
    description="Api to generate posts ",
    version="0.0.1",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Configure Swagger UI with both authentication options
configure_swagger(app)


app.add_middleware(
    CORSMiddleware,
    # allow_origins=settings.BACKEND_CORS_ORIGINS, # for production
    allow_origins=["*"], # for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.incl


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001 ,reload=True) 
