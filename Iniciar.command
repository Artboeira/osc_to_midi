#!/usr/bin/env bash
#
# Iniciar.command — duplo-clique no Finder para RODAR a bridge OSC -> MIDI.
#
# Escolhe a porta MIDI automaticamente: prefere a interface USB; se nao achar,
# usa o IAC Driver (teste). Para forcar uma porta especifica, preencha a linha
# PORTA_PREFERIDA abaixo (basta parte do nome).

# ----------------------------------------------------------------------------
# EDITE AQUI se quiser forcar uma porta (ex.: "USB MIDI"). Vazio = automatico.
PORTA_PREFERIDA=""
# ----------------------------------------------------------------------------

# Vai para a pasta deste arquivo (funciona mesmo aberto pelo Finder).
cd "$(dirname "$0")" || exit 1

echo "======================================================"
echo "  Flamboyant — bridge OSC -> MIDI"
echo "======================================================"
echo

VENV_PY=".venv/bin/python"

# Verifica se a instalacao ja foi feita.
if [ ! -x "$VENV_PY" ]; then
  echo "Ambiente nao encontrado (.venv)."
  echo "Rode primeiro o 'Instalar.command' (duplo-clique) e tente de novo."
  echo
  read -r -p "Pressione ENTER para sair..."
  exit 1
fi

# Descobre qual porta MIDI usar (preferencia: PORTA_PREFERIDA -> USB -> IAC).
PORTA="$("$VENV_PY" - "$PORTA_PREFERIDA" <<'PY'
import sys
import mido

forced = sys.argv[1].strip()
ports = mido.get_output_names()

def find(substr):
    for name in ports:
        if substr.lower() in name.lower():
            return name
    return ""

chosen = ""
if forced:
    chosen = find(forced)
if not chosen:
    chosen = find("USB")        # interface USB tem prioridade
if not chosen:
    chosen = find("IAC")        # fallback de teste
if not chosen and ports:
    chosen = ports[0]           # ultimo recurso: primeira porta disponivel

print(chosen)
PY
)"

if [ -z "$PORTA" ]; then
  echo "Nenhuma porta MIDI de saida encontrada."
  echo "Conecte a interface USB (ou habilite o IAC Driver em 'Audio MIDI Setup')."
  echo
  read -r -p "Pressione ENTER para sair..."
  exit 1
fi

echo "Porta MIDI escolhida: $PORTA"
echo "(Para forcar outra, edite a linha PORTA_PREFERIDA neste arquivo.)"
echo
echo "Iniciando... aproxime a mao do sensor. Feche esta janela ou Ctrl+C para parar."
echo

# Roda a bridge. Mantem rodando ate o usuario fechar / Ctrl+C.
OSC_MIDI_MIDI_PORT_NAME="$PORTA" "$VENV_PY" -m osc_to_midi.main

echo
echo "Bridge encerrada."
read -r -p "Pressione ENTER para sair..."
