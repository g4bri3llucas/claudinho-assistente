# Claudinho Assistente

Assistente de voz para Windows, ativado pela frase **"oi claudinho"**, que executa tarefas no PC por comandos de voz chamados de **protocolos**.

O reconhecimento de voz roda **100% offline** com o [Vosk](https://alphacephei.com/vosk/): nenhum áudio sai do seu computador.

> 🚧 Projeto em desenvolvimento, construído em etapas.

## Funcionalidades

- [x] Reconhecimento de voz em português pelo microfone
- [x] Palavra de ativação "oi claudinho"
- [x] Respostas em voz alta
- [x] Protocolos (ex.: "protocolo estudo" abre as ferramentas de estudo)
- [ ] Integração com o Claude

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

## Tecnologias

- [Python 3.10+](https://www.python.org/)
- [Vosk](https://alphacephei.com/vosk/): reconhecimento de voz offline
- [sounddevice](https://python-sounddevice.readthedocs.io/): captura de áudio do microfone
- [Piper](https://github.com/OHF-Voice/piper1-gpl): síntese de voz neural offline (voz `pt_BR-faber-medium`)

## Como rodar

### Pré-requisitos

- Windows 10 ou 11
- Python 3.12
- Um microfone

### Instalação

1. Clone o repositório:
   ```powershell
   git clone https://github.com/g4bri3llucas/claudinho-assistente.git
   cd claudinho-assistente
   ```
2. Crie e ative o ambiente virtual:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
3. Instale as dependências:
   ```powershell
   pip install -r requirements.txt
   ```
4. Baixe o modelo de voz em português:
   ```powershell
   mkdir modelos
   Invoke-WebRequest https://alphacephei.com/vosk/models/vosk-model-small-pt-0.3.zip -OutFile modelos\modelo.zip
   Expand-Archive modelos\modelo.zip -DestinationPath modelos
   Remove-Item modelos\modelo.zip
   ```

### Uso

Inicie o assistente:

```powershell
python claudinho.py
```

O Claudinho fica "dormindo" até ouvir **"oi claudinho"**. Você pode:

- Dizer **"oi claudinho"**, esperar o `Sim? Estou ouvindo...` e falar o comando
- Ou falar tudo de uma vez: **"oi claudinho abre o navegador"**

Se nenhum comando for dito em 8 segundos, ele volta a dormir. Para sair, aperte `Ctrl + C`.

- `python teste_microfone.py`: só o reconhecimento de voz
- `python teste_voz.py`: só a voz do Claudinho

## Estrutura do projeto

```
claudinho-assistente/
├── modelos/              # Modelo de reconhecimento de voz (fora do Git)
├── vozes/                # Voz do Piper (fora do Git)
├── claudinho.py          # Assistente principal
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