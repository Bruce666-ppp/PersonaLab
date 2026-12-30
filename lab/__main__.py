import asyncio
import os
import argparse
from threading import Thread
from .fixture import ThreadingHTTPServer, Handler
import uvicorn
from .app import create_app

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Serve and authorize only the local Northline fixture on 127.0.0.1:8765",
    )
    args = parser.parse_args()
    if args.demo:
        fixture = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
        Thread(target=fixture.serve_forever, daemon=True).start()
        os.environ["LAB_LOOPBACK"] = "http://127.0.0.1:8765"
        os.environ["LAB_FIXTURE"] = "1"
    host = "0.0.0.0" if os.environ.get("LAB_CONTAINER") == "1" else "127.0.0.1"
    app = create_app()
    server = uvicorn.Server(
        uvicorn.Config(app, host=host, port=8000, access_log=False, proxy_headers=False)
    )
    app.state.server = server
    try:
        asyncio.run(server.serve())
    except KeyboardInterrupt:
        pass
    finally:
        if args.demo:
            fixture.shutdown()
            fixture.server_close()
