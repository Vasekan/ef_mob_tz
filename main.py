from fastapi import FastAPI

from api.routes import api_router

app = FastAPI(title="Budget")

app.include_router(api_router)
