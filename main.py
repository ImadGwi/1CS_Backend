from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import IntegrityError, SQLAlchemyError


from  core.config import settings
from core.security import configure_swagger


from db.database import create_tables
from contextlib import asynccontextmanager

import routers
import models
from routers.session import router as session_router
from routers.year import router as year_router

from error.exceptions import AppException
from error.handlers import (
    validation_exception_handler,
    integrity_error_handler,
    sqlalchemy_error_handler,
    general_exception_handler
)



@asynccontextmanager
async def lifespan(app: FastAPI):
    # 🔹 Startup logic
    # await create_tables()
    yield


app = FastAPI(
    title="PFE Managment API",
    description="Api to manage PFE ",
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

app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(IntegrityError, integrity_error_handler)
# app.add_exception_handler(SQLAlchemyError, sqlalchemy_error_handler)
app.add_exception_handler(Exception, general_exception_handler)


app.include_router(routers.annonce.router ,prefix=settings.API_PREFIX)
app.include_router(routers.room.router ,prefix=settings.API_PREFIX)
app.include_router(routers.defense.router ,prefix=settings.API_PREFIX)
app.include_router(routers.advance.router ,prefix=settings.API_PREFIX) 
app.include_router(routers.auth.router ,prefix=settings.API_PREFIX) 
app.include_router(routers.admin.router ,prefix=settings.API_PREFIX) 
app.include_router(routers.hope_topic ,prefix=settings.API_PREFIX) 

app.include_router(routers.group.router ,prefix=settings.API_PREFIX) 
app.include_router(routers.reqJoin.router ,prefix=settings.API_PREFIX) 
app.include_router(routers.topic_router , prefix=settings.API_PREFIX)

app.include_router(routers.document.router ,prefix=settings.API_PREFIX) 
app.include_router(routers.uploadFile.router ,prefix=settings.API_PREFIX) 
app.include_router(routers.message_router ,prefix=settings.API_PREFIX)
app.include_router(routers.otp_router ,prefix=settings.API_PREFIX) 

app.include_router(routers.specialty_router ,prefix=settings.API_PREFIX) 
app.include_router(routers.management.router ,prefix=settings.API_PREFIX) 

app.include_router(session_router ,prefix=settings.API_PREFIX) 
app.include_router(year_router ,prefix=settings.API_PREFIX )

app.include_router(routers.notification.router ,prefix=settings.API_PREFIX) 


@app.get("/", tags=["root"])
async def root():
    return {"message": "Welcome to PFE API"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT ,reload=settings.DEBUG) 
