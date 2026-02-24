from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exception_handlers import HTTPException ,request_validation_exception_handler


from  core.config import settings
from core.security import configure_swagger


from db.database import create_tables
from contextlib import asynccontextmanager

import routers


import models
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

app.include_router(routers.auth.router ,prefix=settings.API_PREFIX) 


@app.get("/", tags=["root"])
async def root():
    return {"message": "Welcome to Job Story API"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT ,reload=True) 
