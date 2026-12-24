import asyncio
import socket
from functools import partial

import websockets

import config
from communication.http_handler import make_http_handler
from communication.hub import ReactorHub
from communication.websocket_handler import handle_client
from ml.model_loader import load_models


def _local_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


async def main():
    transcriber, classifier = load_models()
    hub = ReactorHub(model_name=config.SOUND_MODEL)
    handler = partial(handle_client, transcriber=transcriber, classifier=classifier, hub=hub)
    http_handler = make_http_handler(hub)

    async with websockets.serve(
        handler,
        config.HOST,
        config.PORT,
        max_size=None,
        process_request=http_handler,
    ):
        ip = _local_ip()
        print(f"Server ready on port {config.PORT}")
        print(f"  Website (local) : http://localhost:{config.PORT}")
        print(f"  Website (Wi-Fi) : http://{ip}:{config.PORT}")
        print(f"  ESP32 WebSocket : ws://{ip}:{config.PORT}/")
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
