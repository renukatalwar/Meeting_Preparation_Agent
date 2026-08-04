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
from database import Base
from database import engine
from routers.meetings import router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Meeting Intelligence Agent")

app.include_router(router)

from routers.research import router as research_router

app.include_router(research_router)