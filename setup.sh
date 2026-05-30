#!/usr/bin/env bash
#
# setup.sh — prepara a bridge OSC -> MIDI (Flamboyant) no macOS.
#
# O que faz:
#   1. Cria o ambiente virtual (.venv)
#   2. Instala as dependências (python-osc, mido, python-rtmidi)
#   3. Lista as portas MIDI de saída para você escolher (USB ou IAC)
#
# Uso:
#   ./setup.sh            # usa python3 do sistema
#   PY=python3.12 ./setup.sh   # força uma versão (se rtmidi não compilar no 3.14)

set -euo pipefail

# Caminho do diretório deste script (funciona mesmo rodando de fora).
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

PY="${PY:-python3}"
VENV_DIR=".venv"

echo "==> Usando interpretador: $($PY --version 2>&1)  ($(command -v "$PY"))"

# 1. Ambiente virtual ---------------------------------------------------------
if [ -d "$VENV_DIR" ]; then
  echo "==> Ambiente virtual já existe em $VENV_DIR (reutilizando)."
else
  echo "==> Criando ambiente virtual em $VENV_DIR ..."
  "$PY" -m venv "$VENV_DIR"
fi

VENV_PY="$VENV_DIR/bin/python"

# 2. Dependências -------------------------------------------------------------
echo "==> Atualizando pip ..."
"$VENV_PY" -m pip install --quiet --upgrade pip

echo "==> Instalando dependências (requirements.txt) ..."
if ! "$VENV_PY" -m pip install -r requirements.txt; then
  echo
  echo "!! Falha ao instalar — provavelmente o python-rtmidi não compilou nesta"
  echo "   versão de Python. Tente recriar o venv com Python 3.12:"
  echo "       rm -rf $VENV_DIR && PY=python3.12 ./setup.sh"
  exit 1
fi

# 3. Portas MIDI --------------------------------------------------------------
echo
echo "==> Portas MIDI de saída detectadas:"
"$VENV_PY" -m osc_to_midi.main --list-ports

cat <<'EOF'

==> Setup concluído.

Próximos passos:
  1. Conecte a interface MIDI USB (e/ou habilite o IAC Driver em
     'Audio MIDI Setup' para testes).
  2. Rode a bridge escolhendo a porta pelo nome (substring basta):

       source .venv/bin/activate

       # interface USB (troque pelo nome que apareceu acima):
       OSC_MIDI_MIDI_PORT_NAME="USB" python -m osc_to_midi.main

       # ou IAC para teste:
       OSC_MIDI_MIDI_PORT_NAME="IAC" python -m osc_to_midi.main

  Dica: rode 'python -m osc_to_midi.main --list-ports' a qualquer momento
  para reconferir os nomes (ex.: depois de plugar a interface USB).
EOF
