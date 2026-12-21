from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from src.api.routes import router


app = FastAPI(
    title="HealthBridge FHIR API",
    version="1.0.0",
)
app.include_router(router)


@app.get("/", include_in_schema=False)
def redirect_to_docs() -> RedirectResponse:
    return RedirectResponse(url="/docs")