"""Adapter de saída MIDI.

Detalhe de infraestrutura: traduz eventos de trigger em mensagens MIDI reais
através do `mido` (backend python-rtmidi). A regra de negócio não conhece este
módulo — ele apenas implementa o "lado de fora".
"""

from __future__ import annotations

import mido


class MidiPortNotFound(Exception):
    """A porta MIDI pedida não existe / nenhuma foi configurada."""


def list_output_ports() -> list[str]:
    """Nomes de todas as portas MIDI de saída disponíveis no sistema."""
    return list(mido.get_output_names())


def _resolve_port_name(wanted: str) -> str:
    """Resolve uma substring para o nome completo de uma porta de saída."""
    ports = list_output_ports()
    if not wanted:
        raise MidiPortNotFound(
            "Nenhuma porta MIDI configurada (config.midi_port_name vazio).\n"
            + _ports_help(ports)
        )
    matches = [p for p in ports if wanted.lower() in p.lower()]
    if not matches:
        raise MidiPortNotFound(
            f"Nenhuma porta MIDI corresponde a {wanted!r}.\n" + _ports_help(ports)
        )
    return matches[0]


def _ports_help(ports: list[str]) -> str:
    if not ports:
        return (
            "Nenhuma porta MIDI de saída encontrada. No macOS, habilite o IAC "
            "Driver em 'Audio MIDI Setup' ou conecte uma interface MIDI."
        )
    listed = "\n".join(f"  - {p}" for p in ports)
    return (
        "Portas MIDI de saída disponíveis:\n"
        f"{listed}\n"
        "Defina config.midi_port_name (ou OSC_MIDI_MIDI_PORT_NAME) com parte do nome."
    )


class MidiOutput:
    """Abre uma porta MIDI e envia Note On/Off."""

    def __init__(self, port_name: str, channel: int, note: int, velocity: int) -> None:
        self._channel = channel
        self._note = note
        self._velocity = velocity
        resolved = _resolve_port_name(port_name)
        self._port = mido.open_output(resolved)
        self.resolved_name = resolved

    def note_on(self, velocity: int | None = None) -> None:
        self._port.send(
            mido.Message(
                "note_on",
                note=self._note,
                velocity=self._velocity if velocity is None else velocity,
                channel=self._channel,
            )
        )

    def note_off(self) -> None:
        self._port.send(
            mido.Message(
                "note_off",
                note=self._note,
                velocity=0,
                channel=self._channel,
            )
        )

    def close(self) -> None:
        """Envia Note Off de segurança e fecha a porta (evita nota presa)."""
        if self._port is None:
            return
        try:
            self.note_off()
        except Exception:
            pass
        self._port.close()
        self._port = None  # type: ignore[assignment]
