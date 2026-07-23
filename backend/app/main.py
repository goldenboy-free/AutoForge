from fastapi import FastAPI
from app.core.logging import setup_logging
from app.api.v1.research import router as research_router
from app.api.v1.icp import router as icp_router
from app.api.v1.leads import router as leads_router
from app.api.v1.contacts import router as contacts_router

# Initialize logging for the app
setup_logging()

app = FastAPI(title="AutoForge API")

# Include routers
app.include_router(research_router)
app.include_router(icp_router, prefix="/api/v1")
app.include_router(leads_router, prefix="/api/v1")
app.include_router(contacts_router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {"status": "ok", "message": "AutoForge API Foundation running."}
