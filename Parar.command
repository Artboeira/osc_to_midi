#!/usr/bin/env bash
#
# Parar.command — duplo-clique no Finder para ENCERRAR a bridge OSC -> MIDI.
#
# Use quando aparecer o erro "A porta OSC 7000 já está em uso" — normalmente
# significa que ficou uma cópia da bridge aberta. Este script encerra todas.

cd "$(dirname "$0")" || exit 1

echo "======================================================"
echo "  Flamboyant — parar a bridge OSC -> MIDI"
echo "======================================================"
echo

if pgrep -f "osc_to_midi.main" >/dev/null 2>&1; then
  echo "Encontrei cópia(s) da bridge rodando. Encerrando..."
  pkill -f "osc_to_midi.main"
  sleep 1
  if pgrep -f "osc_to_midi.main" >/dev/null 2>&1; then
    echo "Insistindo (forçando o encerramento)..."
    pkill -9 -f "osc_to_midi.main"
    sleep 1
  fi
  echo "Pronto. Agora você pode abrir o 'Iniciar.command' novamente."
else
  echo "Nenhuma cópia da bridge estava rodando."
  echo
  echo "Se mesmo assim o erro 'porta em uso' aparecer, outro programa"
  echo "(ex.: TouchDesigner) pode estar usando a porta 7000. Para ver quem é:"
  echo "    lsof -nP -iUDP:7000"
fi

echo
read -r -p "Pressione ENTER para sair..."
