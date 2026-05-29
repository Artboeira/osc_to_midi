"""Adapter de entrada OSC.

Detalhe de infraestrutura: recebe os pacotes OSC/UDP do ESP32 e alimenta o
USE CASE (TriggerLogic). Os eventos resultantes são entregues a um callback,
mantendo este módulo desacoplado da saída MIDI.
"""

from __future__ import annotations

import time
from collections.abc import Callable

from pythonosc.dispatcher import Dispatcher
from pythonosc.osc_server import BlockingOSCUDPServer

from .trigger import TriggerEvent, TriggerLogic

# Endereços OSC enviados pelo firmware do ESP32.
ADDR_DISTANCE = "/sensor/distance"
ADDR_NORMALIZED = "/sensor/normalized"

EventHandler = Callable[[TriggerEvent], None]


class OscInput:
    def __init__(
        self,
        host: str,
        port: int,
        source: str,
        trigger: TriggerLogic,
        on_event: EventHandler,
        now_fn: Callable[[], float] = time.monotonic,
    ) -> None:
        self._trigger = trigger
        self._on_event = on_event
        self._now_fn = now_fn

        dispatcher = Dispatcher()
        # Registramos apenas o endereço da fonte configurada; o outro é ignorado.
        address = ADDR_DISTANCE if source == "distance" else ADDR_NORMALIZED
        dispatcher.map(address, self._handle)

        self._server = BlockingOSCUDPServer((host, port), dispatcher)

    @property
    def server_address(self) -> tuple[str, int]:
        return self._server.server_address

    def _handle(self, address: str, *args: object) -> None:
        if not args:
            return
        try:
            value = float(args[0])  # type: ignore[arg-type]
        except (TypeError, ValueError):
            return
        event = self._trigger.update(value, self._now_fn())
        if event is not None:
            self._on_event(event)

    def serve_forever(self) -> None:
        self._server.serve_forever()

    def shutdown(self) -> None:
        self._server.shutdown()
        self._server.server_close()
