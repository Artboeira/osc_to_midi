"""Configuração da bridge OSC -> MIDI.

Camada mais externa (detalhe). Centraliza todos os parâmetros ajustáveis em
campo. Nenhuma regra de negócio mora aqui — apenas valores.
"""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass
class Config:
    # --- Entrada OSC ---------------------------------------------------------
    # Fluxo do sinal:
    #   ESP32 --broadcast UDP--> TouchDesigner (porta 7000)
    #   TouchDesigner --OSC Out--> esta bridge (127.0.0.1:10000)
    # O TouchDesigner é quem escuta a 7000 e reenvia para cá; por isso a bridge
    # escuta a 10000 (assim os dois recebem o sinal sem brigar pela mesma porta).
    # "0.0.0.0" escuta em todas as interfaces (inclui o localhost do TD).
    osc_host: str = "0.0.0.0"
    osc_port: int = 10000

    # --- Saída MIDI ----------------------------------------------------------
    # Substring do nome da porta MIDI de hardware alvo. Ex.: "IAC", "USB MIDI".
    # Vazio = o script lista as portas disponíveis e encerra com instrução.
    # Rode `python -m osc_to_midi.main --list-ports` para ver os nomes.
    midi_port_name: str = ""

    midi_channel: int = 0   # 0 = canal MIDI 1 (mido usa canal 0-indexado)
    midi_note: int = 60     # 60 = C3 (nota disparada no Note On)
    velocity: int = 127     # velocity fixa do Note On (0-127)

    # --- Lógica de trigger ---------------------------------------------------
    # Fonte do valor usado no threshold:
    #   "distance"   -> /sensor/distance bruto em mm (DEFAULT). Lógica invertida:
    #                   perto = valor menor.
    #   "normalized" -> /sensor/normalized 0.0-1.0. Lógica direta: perto = maior.
    trigger_source: str = "distance"

    # Histerese (anti-chatter). Para "distance" os valores são em mm.
    #   Note On  quando valor cruza enter_threshold em direção ao "perto".
    #   Note Off quando valor cruza exit_threshold em direção ao "longe".
    # distance (invertido): ON quando dist <= 15, OFF quando dist >= 20.
    # normalized (direto) : ON quando norm >= enter, OFF quando norm <= exit.
    enter_threshold: float = 15.0
    exit_threshold: float = 20.0

    # Tempo mínimo (ms) entre mudanças de estado, além da histerese.
    debounce_ms: int = 50

    # --- Diagnóstico ---------------------------------------------------------
    # True imprime cada mensagem OSC recebida (endereço + valor). Útil para
    # conferir o que o TouchDesigner está reenviando. Ative com OSC_MIDI_DEBUG=1.
    debug: bool = False

    @classmethod
    def from_env(cls) -> "Config":
        """Permite sobrescrever qualquer campo via variável de ambiente.

        Ex.: OSC_MIDI_PORT_NAME="IAC" OSC_MIDI_ENTER_THRESHOLD=10 python -m ...
        Prefixo: OSC_MIDI_<CAMPO_EM_MAIUSCULO>.
        """
        cfg = cls()
        for field_name in cfg.__dataclass_fields__:
            env_key = "OSC_MIDI_" + field_name.upper()
            raw = os.environ.get(env_key)
            if raw is None:
                continue
            current = getattr(cfg, field_name)
            # Converte para o mesmo tipo do default.
            if isinstance(current, bool):
                value: object = raw.strip().lower() in ("1", "true", "yes", "on")
            elif isinstance(current, int) and not isinstance(current, bool):
                value = int(raw)
            elif isinstance(current, float):
                value = float(raw)
            else:
                value = raw
            setattr(cfg, field_name, value)
        return cfg
