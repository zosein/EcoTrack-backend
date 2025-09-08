from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from app.api import consumo_routes, meta_routes, dashboard_routes, stats_routes

app = FastAPI(title="EcoTrack API", version="1.0.0")


# Configure CORS
cors_origins = os.getenv("CORS_ALLOW_ORIGINS", "*")
origins_list = [o.strip() for o in cors_origins.split(",") if o.strip()] if cors_origins else ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rotas
app.include_router(consumo_routes.router)
app.include_router(meta_routes.router)
app.include_router(dashboard_routes.router)
app.include_router(stats_routes.router)


@app.get("/")
async def read_root():
    return {"message": "EcoTrack API - Monitoramento de consumo sustentável"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)