import asyncio
import os
import uvicorn
from .app import create_app

if __name__ == "__main__":
    host = "0.0.0.0" if os.environ.get("LAB_CONTAINER") == "1" else "127.0.0.1"
    server = uvicorn.Server(
        uvicorn.Config(create_app(), host=host, port=8000, access_log=False, proxy_headers=False)
    )
    asyncio.run(server.serve())
