#!/usr/bin/env bash
#
# Instalar.command — duplo-clique no Finder para instalar a bridge OSC -> MIDI.
#
# Arquivos .command abrem no Terminal do macOS ao dar duplo-clique.
# Apenas chama o setup.sh a partir da pasta correta e mantém a janela aberta.

# Vai para a pasta deste arquivo (funciona mesmo aberto pelo Finder).
cd "$(dirname "$0")" || exit 1

echo "======================================================"
echo "  Flamboyant — Instalacao da bridge OSC -> MIDI"
echo "======================================================"
echo

# Executa o setup principal.
bash ./setup.sh
STATUS=$?

echo
if [ $STATUS -eq 0 ]; then
  echo "Instalacao finalizada com sucesso."
else
  echo "A instalacao terminou com erro (codigo $STATUS). Veja as mensagens acima."
fi

echo
echo "Pode fechar esta janela."
# Mantem a janela aberta para voce ler o resultado.
read -r -p "Pressione ENTER para sair..."
