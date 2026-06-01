# Bridge OSC → MIDI — Flamboyant

Recebe os sinais do sensor de distância (ESP32) pela rede e os transforma em
notas MIDI, para tocar/disparar sons em um instrumento ou software quando alguém
chega perto do sensor.

> **Para quem vai instalar:** siga a seção **"Instalação em 2 cliques"** abaixo.
> Não é preciso saber programar nem usar o terminal.

---

## 1. O que você precisa antes de começar

Confira estes 3 itens **antes** de instalar:

1. **Um Mac com Python 3 instalado.**
   Para conferir: abra o app **Terminal** (Spotlight → digite "Terminal" → Enter),
   cole o comando abaixo e aperte Enter:
   ```bash
   python3 --version
   ```
   - Se aparecer algo como `Python 3.12.4` (ou maior), está ok.
   - Se aparecer "command not found", instale o Python em
     [python.org/downloads](https://www.python.org/downloads/) e refaça o teste.

2. **A interface MIDI conectada.**
   - **Interface USB:** conecte o cabo USB no Mac antes de rodar.
   - **Para testar sem a interface USB** você pode usar o **IAC Driver** (MIDI virtual
     do macOS). Para habilitá-lo:
     1. Abra o app **"Configuração de Áudio e MIDI"** (Audio MIDI Setup).
     2. Menu **Janela → Mostrar Estúdio MIDI** (Show MIDI Studio).
     3. Duplo-clique no ícone **IAC Driver**.
     4. Marque a caixa **"O dispositivo está online"** (Device is online) e feche.

3. **O ESP32 ligado na mesma rede Wi-Fi do Mac.**
   O sensor envia os dados pela rede; se estiverem em redes diferentes, nada chega.

4. **O TouchDesigner aberto e reenviando o OSC para esta bridge.**
   Neste setup, quem recebe o sinal do ESP32 é o TouchDesigner (porta **7000**);
   ele reenvia para esta bridge em `127.0.0.1`, porta **10000** (via *OSC Out CHOP*).
   Ou seja: **a bridge só recebe enquanto o TouchDesigner estiver aberto.**
   Veja o fluxo completo na seção "Como funciona".

---

## 2. Instalação em 2 cliques (recomendado)

Dentro da pasta do projeto há dois ícones. Use-os nesta ordem.

> ⚠️ **AVISO IMPORTANTE — primeira vez que abrir cada ícone:**
> O macOS bloqueia arquivos baixados com a mensagem *"não pode ser aberto porque
> é de um desenvolvedor não identificado"*. Isso é normal. Para liberar:
> **clique com o botão direito no ícone → Abrir → no aviso, clique em Abrir de novo.**
> Você só precisa fazer isso **uma vez por arquivo**. Depois o duplo-clique normal
> funciona.

### Passo 1 — Instalar (só uma vez)

Duplo-clique em **`Instalar.command`**.

- Uma janela de Terminal abre sozinha e instala tudo que o programa precisa.
- Espere até aparecer **"Instalacao finalizada com sucesso."**
- Ao final ele mostra as **portas MIDI encontradas** — anote o nome da sua
  interface USB (vai precisar dele se quiser fixá-la no Passo 2).
- Aperte **ENTER** para fechar.

Isso só precisa ser feito **uma vez** (ou de novo se trocar de computador).

### Passo 2 — Rodar (toda vez que for usar)

Duplo-clique em **`Iniciar.command`**.

- Ele escolhe a porta MIDI **automaticamente**: dá prioridade à interface **USB**;
  se não encontrar, usa o **IAC** (teste).
- A janela mostra qual porta foi escolhida e a mensagem de que está rodando.
- A partir daí, **aproximar a mão do sensor dispara as notas MIDI.**

**Para parar:** feche a janela do Terminal ou aperte **Ctrl + C**.

### Como fixar a interface USB (opcional, mas recomendado)

Para garantir que ele **sempre** use a interface USB e nunca o IAC por engano:

1. Clique com o botão direito em **`Iniciar.command`** → **Abrir com → TextEdit**.
2. Logo no começo do arquivo, encontre a linha:
   ```
   PORTA_PREFERIDA=""
   ```
3. Escreva, entre as aspas, um pedaço do nome da sua interface USB (veja no Passo 3
   como descobrir o nome). Basta uma parte. Exemplo:
   ```
   PORTA_PREFERIDA="USB"
   ```
4. Salve (Cmd + S) e feche.

---

## 3. Como descobrir o nome da interface USB

O nome exato aparece de duas formas:

- Ao final do **`Instalar.command`**, na lista "Portas MIDI de saída detectadas"; ou
- Toda vez que você abre o **`Iniciar.command`**, na linha "Porta MIDI escolhida: ...".

Anote esse nome (ou um pedaço dele) para usar no campo `PORTA_PREFERIDA` acima.

---

## 4. Solução de problemas

| Problema | O que fazer |
|---|---|
| **macOS bloqueia o `.command`** ("desenvolvedor não identificado") | Clique com o **botão direito → Abrir → Abrir**. Só na primeira vez de cada arquivo. |
| **A interface USB não aparece na lista** | Reconecte o cabo USB, troque de porta USB, e abra o `Iniciar.command` de novo. Confira se a interface acende/é reconhecida no app "Configuração de Áudio e MIDI". |
| **Aparece só "Driver IAC Barramento 1"** | A interface USB não está conectada/reconhecida. Conecte-a e tente de novo (ou use o IAC mesmo, para teste). |
| **Está rodando, mas nenhuma nota dispara** | Verifique: (1) ESP32 ligado e na **mesma rede Wi-Fi**; (2) o **TouchDesigner aberto** e reenviando OSC para `127.0.0.1:10000`; (3) você está chegando perto o suficiente — dispara **abaixo de 15 mm**; (4) o instrumento/software está ouvindo a **mesma porta MIDI** mostrada na janela. Para ver o que está chegando, ative o **modo debug** (linha abaixo da tabela). |
| **Quero ver se o OSC está chegando do TouchDesigner** | Rode no terminal, dentro da pasta: `OSC_MIDI_DEBUG=1 .venv/bin/python -m osc_to_midi.main`. Cada mensagem recebida aparece como `[osc] /endereço [valor]`. Se o endereço **não** for `/sensor/distance`, ajuste o nome do canal no *OSC Out CHOP* do TouchDesigner para `sensor/distance`. |
| **Erro "A porta OSC 7000 já está em uso"** | Sobrou uma cópia da bridge aberta. Duplo-clique em **`Parar.command`** para encerrá-las e abra o `Iniciar.command` de novo. Se persistir, outro programa (ex.: TouchDesigner) está usando a porta 7000 — feche-o. |
| **Erro na instalação mencionando `python-rtmidi`** | Sua versão de Python é muito nova. Veja "Instalação manual" abaixo e recrie usando o Python 3.12. |

---

## 5. Como funciona (referência técnica)

**Caminho do sinal nesta instalação:**

```
ESP32  --broadcast UDP (porta 7000)-->  TouchDesigner
TouchDesigner  --OSC Out (127.0.0.1:10000)-->  esta bridge  -->  MIDI
```

O TouchDesigner é quem escuta a porta 7000 e reenvia para a bridge na porta
**10000** (assim os dois recebem o sinal sem disputar a mesma porta UDP).

O sensor (ESP32) envia 3 mensagens OSC, 20 vezes por segundo. Esta bridge usa a
**distância bruta** (em milímetros):

| Endereço OSC          | Tipo  | Range    | Uso                               |
|-----------------------|-------|----------|-----------------------------------|
| `/sensor/distance`    | int   | 0–255 mm | distância bruta (**fonte usada**) |
| `/sensor/active`      | int   | 0/1      | flag (ignorado aqui)              |
| `/sensor/normalized`  | float | 0.0–1.0  | alternativa                       |

**Lógica de disparo** (com histerese para não "tremer"):

- **Note On** quando a distância fica **≤ 15 mm**
- **Note Off** quando volta a **≥ 20 mm**
- Intervalo mínimo de 50 ms entre mudanças

Esses valores, a nota e o canal MIDI ficam em [config.py](osc_to_midi/config.py),
fáceis de ajustar em campo.

---

## 6. Instalação manual pelo terminal (alternativa avançada)

Para quem prefere o terminal em vez dos ícones:

```bash
cd script_osc_to_midi
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

> **Se o `python-rtmidi` falhar ao instalar** (Python muito novo, sem versão pronta),
> recrie o ambiente com o Python 3.12:
> ```bash
> rm -rf .venv && python3.12 -m venv .venv && source .venv/bin/activate
> pip install -r requirements.txt
> ```

Listar as portas MIDI e rodar:

```bash
# ver os nomes das portas
python -m osc_to_midi.main --list-ports

# rodar escolhendo a porta pelo nome (basta parte do nome)
OSC_MIDI_MIDI_PORT_NAME="USB" python -m osc_to_midi.main
```

Outras configurações podem ser passadas por variáveis de ambiente, ex.:
`OSC_MIDI_ENTER_THRESHOLD`, `OSC_MIDI_MIDI_NOTE`, `OSC_MIDI_MIDI_CHANNEL`.

---

## 7. Arquitetura (Clean Architecture)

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

## 8. Testes

```bash
# unitários do trigger (sem rede/MIDI)
python -m unittest discover -s tests

# teste OSC local: em outro terminal, simule o sensor
python tools/send_test_osc.py
```

## 9. Expansão futura (múltiplos sensores)

Quando o firmware passar a enviar `/sensor/1/distance`, `/sensor/2/distance`,
etc., basta instanciar uma `TriggerLogic` por sensor e mapear cada um para uma
nota diferente — sem alterar as camadas.
