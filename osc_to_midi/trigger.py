"""Lógica de trigger — USE CASE puro.

Esta é a regra de negócio: converte uma sequência de leituras de sensor em
eventos de "ligar" / "desligar", aplicando histerese e debounce.

NÃO importa nada de OSC, MIDI ou rede — recebe (valor, instante) e devolve um
evento. Isso permite testá-la isoladamente, sem framework, rede ou hardware.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class TriggerKind(Enum):
    NOTE_ON = "note_on"
    NOTE_OFF = "note_off"


@dataclass(frozen=True)
class TriggerEvent:
    kind: TriggerKind
    value: float  # valor do sensor no instante da transição (para log/velocity)


class TriggerLogic:
    """Máquina de estado de 2 posições com histerese e debounce temporal.

    Modos:
      - "distance" (invertido): perto = valor menor.
            ON  quando value <= enter_threshold
            OFF quando value >= exit_threshold
        (espera-se enter <= exit, ex.: enter=15, exit=20)

      - "normalized" (direto): perto = valor maior.
            ON  quando value >= enter_threshold
            OFF quando value <= exit_threshold
        (espera-se enter >= exit, ex.: enter=0.30, exit=0.20)
    """

    def __init__(
        self,
        source: str,
        enter_threshold: float,
        exit_threshold: float,
        debounce_ms: int,
    ) -> None:
        if source not in ("distance", "normalized"):
            raise ValueError(f"trigger_source inválido: {source!r}")
        self._inverted = source == "distance"
        self._enter = enter_threshold
        self._exit = exit_threshold
        self._debounce_s = debounce_ms / 1000.0

        self._is_on = False
        self._last_change_ts: float = float("-inf")

    @property
    def is_on(self) -> bool:
        return self._is_on

    def _wants_on(self, value: float) -> bool:
        if self._inverted:
            return value <= self._enter
        return value >= self._enter

    def _wants_off(self, value: float) -> bool:
        if self._inverted:
            return value >= self._exit
        return value <= self._exit

    def update(self, value: float, now: float) -> TriggerEvent | None:
        """Processa uma leitura. Retorna um evento na transição, senão None."""
        if not self._is_on:
            if self._wants_on(value) and self._debounced(now):
                self._is_on = True
                self._last_change_ts = now
                return TriggerEvent(TriggerKind.NOTE_ON, value)
        else:
            if self._wants_off(value) and self._debounced(now):
                self._is_on = False
                self._last_change_ts = now
                return TriggerEvent(TriggerKind.NOTE_OFF, value)
        return None

    def _debounced(self, now: float) -> bool:
        return (now - self._last_change_ts) >= self._debounce_s
