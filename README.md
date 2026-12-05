# Claudinho Assistente

Assistente de voz para Windows, ativado pela frase **"oi claudinho"**, que executa tarefas no PC por comandos de voz chamados de **protocolos**.

O reconhecimento de voz roda **100% offline** com o [Vosk](https://alphacephei.com/vosk/): nenhum áudio sai do seu computador.

> 🚧 Projeto em desenvolvimento, construído em etapas.

## Funcionalidades

- [x] Reconhecimento de voz em português pelo microfone
- [x] Palavra de ativação "oi claudinho"
- [x] Respostas em voz alta com voz neural masculina
- [x] Modos e comandos por voz, com tolerância a erros de reconhecimento
- [x] Perguntas livres respondidas pelo Claude
- [x] Interface visual com um orbe pulsante que mostra o que ele está fazendo
- [ ] Iniciar junto com o Windows

## 🔵 Interface

Quando o Claudinho acorda, um orbe aparece no canto inferior direito da tela, sempre por cima das outras janelas, e some quando ele volta a dormir. A cor e o ritmo do pulso mostram o estado:

| Cor | Estado |
|---|---|
| 🟢 Verde, pulso lento | Ouvindo o seu comando |
| 🟡 Amarelo, pulso rápido | Pensando (esperando a resposta do Claude) |
| 🔵 Azul, pulso médio | Falando, com a legenda da resposta |

## 🗣️ Comandos disponíveis

| Comando | O que faz |
|---|---|
| **modo estudo** | Abre o VS Code e o TryHackMe |
| **modo jogo** | Abre a Steam |
| **modo foco** | Abre o VS Code e o Spotify |
| **abre o navegador** | Abre o navegador no Google |
| **que horas são** | Fala a hora atual |

O Claudinho entende frases parecidas: se o reconhecimento de voz ouvir "abril navegador", ele entende "abre o navegador".

Para criar um comando novo, escreva uma função no `comandos.py` que devolve o texto da resposta e adicione uma linha no dicionário `COMANDOS`.

## 🔐 Segurança

- **Allowlist de comandos:** o texto ouvido só escolhe uma função de uma lista fixa e nunca é executado direto no sistema.
- **Claude em modo restrito:** o Claude Code é chamado com `--disallowedTools "*"`, sem nenhuma ferramenta, então ele só consegue responder em texto, sem ler arquivos, editar nada ou rodar comandos.
- **Sem shell:** a pergunta é passada ao Claude Code como argumento de uma lista no `subprocess`, sem passar pelo terminal, o que evita injeção de comandos.


## Tecnologias

- [Python 3.10+](https://www.python.org/)
- [Vosk](https://alphacephei.com/vosk/): reconhecimento de voz offline
- [sounddevice](https://python-sounddevice.readthedocs.io/): captura de áudio do microfone
- [Piper](https://github.com/OHF-Voice/piper1-gpl): síntese de voz neural offline (voz `pt_BR-faber-medium`)
- [Claude Code](https://code.claude.com/): respostas às perguntas, usando o modelo Haiku


## Como rodar

### Pré-requisitos

- Windows 10 ou 11
- Python 3.12
- Um microfone e alto-falante
- [Claude Code](https://code.claude.com/) instalado e logado com uma assinatura do Claude (opcional: sem ele, os modos funcionam, mas as perguntas livres não)


### Instalação

1. Clone o repositório:
   ```powershell
   git clone https://github.com/g4bri3llucas/claudinho-assistente.git
   cd claudinho-assistente
   ```
2. Crie e ative o ambiente virtual:
   ```powershell
   py -3.12 -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
3. Instale as dependências:
   ```powershell
   pip install -r requirements.txt
   ```
4. Baixe o modelo de reconhecimento de voz:
   ```powershell
   mkdir modelos
   Invoke-WebRequest https://alphacephei.com/vosk/models/vosk-model-small-pt-0.3.zip -OutFile modelos\modelo.zip
   Expand-Archive modelos\modelo.zip -DestinationPath modelos
   Remove-Item modelos\modelo.zip
   ```
5. Baixe a voz do Claudinho:
   ```powershell
   mkdir vozes
   Invoke-WebRequest https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx -OutFile vozes\pt_BR-faber-medium.onnx
   Invoke-WebRequest https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx.json -OutFile vozes\pt_BR-faber-medium.onnx.json
   ```

### Uso

Inicie o assistente:

```powershell
python claudinho.py
```

O Claudinho fica "dormindo" até ouvir **"oi claudinho"**. Você pode:

- Dizer **"oi claudinho"**, esperar ele responder **"Sim?"** e falar o comando ou a pergunta
- Ou falar tudo de uma vez: **"oi claudinho, modo estudo"** ou **"oi claudinho, qual é a capital da Noruega"**

Se nenhum comando for dito em 8 segundos, ele volta a dormir. Para sair, aperte `Ctrl + C` no terminal.

Para testar as partes separadamente:
- `python teste_microfone.py`: só o reconhecimento de voz
- `python teste_voz.py`: só a voz do Claudinho
- `python comandos.py`: os comandos, digitando em vez de falar
- `python cerebro.py`: as perguntas ao Claude, digitando em vez de falar
- `python interface.py`: uma demonstração do orbe passando por todos os estados-->

## Estrutura do projeto

```
claudinho-assistente/
├── modelos/              # Modelo de reconhecimento de voz (fora do Git)
├── vozes/                # Voz do Piper (fora do Git)
├── claudinho.py          # Assistente principal
├── cerebro.py            # Perguntas ao Claude via Claude Code
├── comandos.py           # Modos e comandos de voz
├── interface.py          # Orbe pulsante (tkinter)
├── teste_microfone.py    # Teste do reconhecimento de voz
├── teste_voz.py          # Teste da síntese de voz
├── requirements.txt      # Dependências do projeto
├── .gitignore
├── LICENSE
└── README.md
```

## Licença

Distribuído sob a licença MIT. Veja o arquivo [LICENSE](LICENSE).

## Autor

Feito por **Gabriel**: [GitHub](https://github.com/g4bri3llucasO) · [LinkedIn](www.linkedin.com/in/gabriel-lucas-893a342bb)