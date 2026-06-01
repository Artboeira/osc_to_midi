"""Adapter de entrada OSC.

Detalhe de infraestrutura: recebe os pacotes OSC/UDP do ESP32 e alimenta o
USE CASE (TriggerLogic). Os eventos resultantes são entregues a um callback,
mantendo este módulo desacoplado da saída MIDI.
"""

from __future__ import annotations

import errno
import time
from collections.abc import Callable

from pythonosc.dispatcher import Dispatcher
from pythonosc.osc_server import BlockingOSCUDPServer

from .trigger import TriggerEvent, TriggerLogic

# Endereços OSC enviados pelo firmware do ESP32.
ADDR_DISTANCE = "/sensor/distance"
ADDR_NORMALIZED = "/sensor/normalized"

EventHandler = Callable[[TriggerEvent], None]


class OscPortInUse(Exception):
    """A porta OSC já está ocupada por outro processo."""

    def __init__(self, port: int) -> None:
        self.port = port
        super().__init__(port)


class _ReusableOSCUDPServer(BlockingOSCUDPServer):
    """Servidor OSC com reuso de endereço/porta.

    Permite que a bridge faça bind mesmo quando a porta ficou em TIME_WAIT após
    um fechamento, e que coexista com outros receptores do mesmo broadcast UDP
    (ex.: TouchDesigner) que também habilitem reuso de porta.
    """

    allow_reuse_address = True
    allow_reuse_port = True


class OscInput:
    def __init__(
        self,
        host: str,
        port: int,
        source: str,
        trigger: TriggerLogic,
        on_event: EventHandler,
        now_fn: Callable[[], float] = time.monotonic,
        debug: bool = False,
    ) -> None:
        self._trigger = trigger
        self._on_event = on_event
        self._now_fn = now_fn
        self._debug = debug

        dispatcher = Dispatcher()
        # Registramos apenas o endereço da fonte configurada; o outro é ignorado.
        address = ADDR_DISTANCE if source == "distance" else ADDR_NORMALIZED
        dispatcher.map(address, self._handle)
        if debug:
            # No modo debug, registra um handler "pega-tudo" para os demais
            # endereços, ajudando a descobrir o que o TouchDesigner reenvia
            # (ex.: se o endereço chega como "/distance" em vez de "/sensor/distance").
            dispatcher.set_default_handler(self._debug_handler)

        try:
            self._server = _ReusableOSCUDPServer((host, port), dispatcher)
        except OSError as exc:
            if exc.errno == errno.EADDRINUSE:
                raise OscPortInUse(port) from exc
            raise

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
        if self._debug:
            print(f"[osc] {address} {list(args)}")
        event = self._trigger.update(value, self._now_fn())
        if event is not None:
            self._on_event(event)

    def _debug_handler(self, address: str, *args: object) -> None:
        # Mostra endereços que NÃO casam com a fonte configurada — útil para
        # detectar quando o TouchDesigner reenvia com outro nome de endereço.
        print(f"[osc] {address} {list(args)}  (ignorado — não é a fonte do trigger)")

    def serve_forever(self) -> None:
        self._server.serve_forever()

    def shutdown(self) -> None:
        self._server.shutdown()
        self._server.server_close()
