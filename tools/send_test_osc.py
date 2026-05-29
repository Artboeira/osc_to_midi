"""Emissor de OSC de teste — simula o ESP32 sem hardware.

Envia /sensor/distance para 127.0.0.1:7000 alternando entre "perto" (10 mm,
deve disparar Note On) e "longe" (30 mm, deve disparar Note Off), num ciclo.

Uso:
    python tools/send_test_osc.py
    python tools/send_test_osc.py --host 127.0.0.1 --port 7000 --period 1.0
"""

from __future__ import annotations

import argparse
import time

from pythonosc.udp_client import SimpleUDPClient


def main() -> None:
    parser = argparse.ArgumentParser(description="Simula o sensor OSC do ESP32")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=7000)
    parser.add_argument(
        "--period", type=float, default=1.0, help="segundos em cada estado"
    )
    args = parser.parse_args()

    client = SimpleUDPClient(args.host, args.port)
    print(f"Enviando /sensor/distance para {args.host}:{args.port} (Ctrl+C para sair)")

    perto, longe = 10, 30
    try:
        while True:
            client.send_message("/sensor/distance", perto)
            print(f"  enviado distance={perto} (perto -> espera Note On)")
            time.sleep(args.period)
            client.send_message("/sensor/distance", longe)
            print(f"  enviado distance={longe} (longe -> espera Note Off)")
            time.sleep(args.period)
    except KeyboardInterrupt:
        print("\nfim.")


if __name__ == "__main__":
    main()
