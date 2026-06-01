"""Composição da bridge OSC -> MIDI (Flamboyant).

Monta config + adapters + use case e roda. É a única camada que conhece todas
as outras; as demais permanecem desacopladas.

Uso:
    python -m osc_to_midi.main                # roda a bridge
    python -m osc_to_midi.main --list-ports   # lista portas MIDI e sai
"""

from __future__ import annotations

import argparse
import sys

from .config import Config
from .midi_output import (
    MidiOutput,
    MidiPortNotFound,
    list_output_ports,
)
from .osc_input import OscInput, OscPortInUse
from .trigger import TriggerEvent, TriggerKind, TriggerLogic


def _print_ports() -> None:
    ports = list_output_ports()
    if not ports:
        print("Nenhuma porta MIDI de saída encontrada.")
        print(
            "No macOS, habilite o IAC Driver em 'Audio MIDI Setup' "
            "ou conecte uma interface MIDI."
        )
        return
    print("Portas MIDI de saída disponíveis:")
    for p in ports:
        print(f"  - {p}")


def run(config: Config) -> int:
    try:
        midi = MidiOutput(
            port_name=config.midi_port_name,
            channel=config.midi_channel,
            note=config.midi_note,
            velocity=config.velocity,
        )
    except MidiPortNotFound as exc:
        print(f"[erro] {exc}", file=sys.stderr)
        return 2

    trigger = TriggerLogic(
        source=config.trigger_source,
        enter_threshold=config.enter_threshold,
        exit_threshold=config.exit_threshold,
        debounce_ms=config.debounce_ms,
    )

    def on_event(event: TriggerEvent) -> None:
        if event.kind is TriggerKind.NOTE_ON:
            midi.note_on()
            print(f"[ON ] nota {config.midi_note}  (valor={event.value:g})")
        else:
            midi.note_off()
            print(f"[OFF] nota {config.midi_note}  (valor={event.value:g})")

    try:
        osc = OscInput(
            host=config.osc_host,
            port=config.osc_port,
            source=config.trigger_source,
            trigger=trigger,
            on_event=on_event,
            debug=config.debug,
        )
    except OscPortInUse as exc:
        midi.close()
        print(
            f"[erro] A porta OSC {exc.port} já está em uso.\n"
            "Causas comuns:\n"
            "  1. Já existe outra cópia desta bridge aberta — feche as outras\n"
            "     janelas do Terminal (ou rode 'Parar.command') e tente de novo.\n"
            f"  2. Outro programa (ex.: TouchDesigner) está escutando OSC na porta {exc.port}.\n"
            "     Feche-o, ou use outra porta definindo OSC_MIDI_OSC_PORT.\n"
            f"\nPara ver quem está usando a porta, rode no Terminal:\n"
            f"     lsof -nP -iUDP:{exc.port}",
            file=sys.stderr,
        )
        return 3

    host, port = osc.server_address
    print(f"OSC escutando em {host}:{port}  (fonte: {config.trigger_source})")
    print(f"MIDI conectado em '{midi.resolved_name}'  (canal {config.midi_channel + 1})")
    if config.trigger_source == "distance":
        print(
            f"Trigger: ON quando dist <= {config.enter_threshold:g} mm, "
            f"OFF quando dist >= {config.exit_threshold:g} mm"
        )
    else:
        print(
            f"Trigger: ON quando norm >= {config.enter_threshold:g}, "
            f"OFF quando norm <= {config.exit_threshold:g}"
        )
    print("Ctrl+C para sair.")

    try:
        osc.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrando...")
    finally:
        osc.shutdown()
        midi.close()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Bridge OSC -> MIDI (Flamboyant)")
    parser.add_argument(
        "--list-ports",
        action="store_true",
        help="Lista as portas MIDI de saída e sai.",
    )
    args = parser.parse_args(argv)

    if args.list_ports:
        _print_ports()
        return 0

    config = Config.from_env()
    return run(config)


if __name__ == "__main__":
    raise SystemExit(main())
