# Bridge OSC → MIDI — Flamboyant

Recebe os sinais OSC do sensor ESP32 (`sensor_flamboyant_esp32`), aplica uma
lógica de trigger própria e envia **Note On / Note Off** para uma porta MIDI do
macOS.

## Protocolo do ESP32

O firmware faz broadcast UDP de 3 mensagens OSC na porta **7000**, a 20 Hz:

| Endereço OSC          | Tipo  | Range    | Significado                       |
|-----------------------|-------|----------|-----------------------------------|
| `/sensor/distance`    | int   | 0–255 mm | distância bruta (**fonte usada**) |
| `/sensor/active`      | int   | 0/1      | flag com debounce (ignorado aqui) |
| `/sensor/normalized`  | float | 0.0–1.0  | invertido (alternativa)           |

## Lógica de trigger

Usa a **distância bruta** em mm, com histerese para evitar chatter:

- **Note On** quando `distance ≤ 15 mm`
- **Note Off** quando `distance ≥ 20 mm`
- Debounce temporal de 50 ms entre mudanças

Tudo ajustável em [config.py](osc_to_midi/config.py) ou por variáveis de ambiente
(`OSC_MIDI_ENTER_THRESHOLD`, `OSC_MIDI_MIDI_PORT_NAME`, etc).

## Arquitetura (Clean Architecture)

```
osc_to_midi/
├── config.py        # configuração (detalhe)
├── trigger.py       # USE CASE puro — sem OSC, sem MIDI, sem rede (testável)
├── osc_input.py     # adapter de entrada (python-osc)
├── midi_output.py   # adapter de saída (mido / python-rtmidi)
└── main.py          # composição
```

A regra de negócio (`trigger.py`) não importa rede nem MIDI — recebe valores e
devolve eventos. Por isso os testes rodam sem hardware.

## Setup

```bash
cd script_osc_to_midi
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

> **Python 3.14:** se `python-rtmidi` falhar ao compilar (sem wheel ainda),
> recrie o venv com Python 3.12: `python3.12 -m venv .venv`.

## Uso

1. Liste as portas MIDI e copie o nome da desejada:

   ```bash
   python -m osc_to_midi.main --list-ports
   ```

2. Configure a porta em [config.py](osc_to_midi/config.py) (`midi_port_name`) ou
   via env:

   ```bash
   OSC_MIDI_MIDI_PORT_NAME="IAC" python -m osc_to_midi.main
   ```

3. Rode a bridge:

   ```bash
   python -m osc_to_midi.main
   ```

## Testes

```bash
# unitários do trigger (sem rede/MIDI)
python -m unittest discover -s tests

# teste OSC local: em outro terminal, simule o sensor
python tools/send_test_osc.py
```

## Expansão futura (múltiplos sensores)

Quando o firmware passar a enviar `/sensor/1/distance`, `/sensor/2/distance`,
etc., basta instanciar uma `TriggerLogic` por sensor e mapear cada um para uma
nota diferente — sem alterar as camadas.
