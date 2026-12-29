from threading import Thread, Event
import pytest
from lab.fixture import Handler, ThreadingHTTPServer


@pytest.fixture(scope="session")
def release_result():
    return Event()


@pytest.fixture(scope="session")
def site(release_result):
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        server.release_result = release_result
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        yield "http://127.0.0.1:" + str(server.server_port)
        server.shutdown()
        thread.join()
