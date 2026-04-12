from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth, simulation


app = FastAPI(
    title="Simulador de riesgo Trinity",
    description="Simulador de perfiles de riesgo en portafolios de inversión de pensión voluntaria",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Acá debemos definir los routers 
#app.include_router(portfolio.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")
app.include_router(simulation.router, prefix="/api/v1")


@app.get("/health")
async def health():
    return {"status": "ok"}