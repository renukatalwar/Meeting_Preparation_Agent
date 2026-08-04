import sys

# Suppress harmless Windows asyncio Proactor socket connection reset logs (WinError 10054)
if sys.platform == "win32":
    try:
        from asyncio.proactor_events import _ProactorBasePipeTransport
        _orig_call_connection_lost = _ProactorBasePipeTransport._call_connection_lost
        def _silent_call_connection_lost(self, exc=None):
            try:
                _orig_call_connection_lost(self, exc)
            except (ConnectionResetError, OSError):
                pass
        _ProactorBasePipeTransport._call_connection_lost = _silent_call_connection_lost
    except Exception:
        pass

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import Base, engine
from routers.meetings import router as meetings_router
from routers.research import router as research_router
from routers.auth import router as auth_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Meeting Intelligence Agent")

# Allow CORS for web/Streamlit frontends
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(meetings_router)
app.include_router(research_router)


@app.get("/")
@app.head("/")
def root():
    return {"status": "ok", "message": "Meeting Intelligence Agent Backend is running"}