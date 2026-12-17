from fastapi import FastAPI

from src.api.routes import router


app = FastAPI(title="HealthBridge FHIR API")
app.include_router(router)