from fastapi import FastAPI, HTTPException

from health import HealthChecker
from models import Server, ServerIn, ServerOut

app = FastAPI(title="DevOps Monitoring API", version="1.0")

_store: dict[int, Server] = {}
_counter = 0
checker = HealthChecker()


@app.get("/health")
async def health_check():
    return {"status": "ok", "servers_monitored": len(_store)}


@app.post("/servers", response_model=ServerOut, status_code=201)
async def register_server(server: ServerIn):
    global _counter

    _counter += 1
    record = Server(
        id=_counter,
        name=server.name,
        host=server.host,
        port=server.port,
        tags=server.tags,
    )
    _store[record.id] = record
    return record


@app.get("/servers", response_model=list[ServerOut])
async def list_servers(status: str | None = None):
    servers = list(_store.values())

    if status is None:
        return servers

    normalized_status = status.upper()
    return [server for server in servers if server.status.upper() == normalized_status]


@app.get("/servers/{server_id}", response_model=ServerOut)
async def get_server(server_id: int):
    if server_id not in _store:
        raise HTTPException(status_code=404, detail="Server not found")

    return _store[server_id]


@app.delete("/servers/{server_id}", status_code=204)
async def delete_server(server_id: int):
    if server_id not in _store:
        raise HTTPException(status_code=404, detail="Server not found")

    del _store[server_id]
    return None


@app.post("/servers/{server_id}/check", response_model=ServerOut)
async def trigger_health_check(server_id: int):
    if server_id not in _store:
        raise HTTPException(status_code=404, detail="Server not found")

    server = await checker.check(_store[server_id])
    _store[server_id] = server
    return server
