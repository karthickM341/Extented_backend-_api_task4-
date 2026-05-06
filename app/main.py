from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError
import logging

from app.database import engine, Base
from app.models import *
from app.routers import auth, doctors, appointments, files, admin

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Hospital Management API",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(doctors.router)
app.include_router(appointments.router)
app.include_router(files.router)
app.include_router(admin.router)


@app.get("/", tags=["Health"])
def root():
    return {"success": True, "message": "Hospital Management API v2.0 is running 🏥"}


