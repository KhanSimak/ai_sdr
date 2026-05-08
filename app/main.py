from fastapi import FastAPI
from app.database import engine, Base
from app.routes.webhook import router as webhook_router
from app.services.scheduler import start_scheduler
from app.routes.leads import router as leads_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI SDR")

app.include_router(leads_router)
app.include_router(webhook_router)
@app.on_event("startup")
def startup_event():
    start_scheduler()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)