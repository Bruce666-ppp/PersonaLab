from threading import Thread
import pytest
from lab.fixture import Handler, ThreadingHTTPServer


@pytest.fixture(scope="session")
def site():
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        yield "http://127.0.0.1:" + str(server.server_port)
        server.shutdown()
        thread.join()
