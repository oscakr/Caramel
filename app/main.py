from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os

from .database import engine, Base, SessionLocal
from .models import User
from .seed_data import seed_database
from .routes import auth, feed, documents, api_recommender

# se pone a verificar si el incremental de la columna existe antes de un ORM query
auth.ensure_notification_schema()

# inicializa las tablas y la seed data solo cuando es necesario 
try:
    _db = SessionLocal()
    _has_users = _db.query(User).first() is not None
    _db.close()
    if not _has_users:
        Base.metadata.create_all(bind=engine)
        seed_database()
except Exception:
    Base.metadata.create_all(bind=engine)
    seed_database()

app = FastAPI(
    title="Caramel - Plataforma de Recomendación de Documentos Académicos",
    description="Motor de recomendación híbrido para estudiantes universitarios con interfaz idéntica al prototipo de Figma.",
    version="1.0.0"
)

# activa el cors 
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# monta los archivos estaticos 
static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return FileResponse(os.path.join(static_dir, "favicon.ico"), media_type="image/x-icon")

@app.get("/healthz", include_in_schema=False)
async def healthz():
    return {"status": "ok"}

# monta el directorio para las subidas
uploads_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
os.makedirs(uploads_dir, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")

# incluye la ruta de autorizacion y documentos, y del algoritm
app.include_router(auth.router)
app.include_router(feed.router)
app.include_router(documents.router)
app.include_router(api_recommender.router)

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8001))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=False)
