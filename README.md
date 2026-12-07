# 🎙️ Claudinho Assistente

Assistente de voz para Windows, ativado pela frase **"oi claudinho"**, que executa tarefas no PC por comandos de voz chamados de **modos** e responde perguntas usando o **Claude**.

O reconhecimento e a síntese de voz rodam **100% offline**: nenhum áudio sai do seu computador. Só o **texto** das perguntas que não são comandos é enviado ao Claude.

## ✨ Funcionalidades

- [x] Reconhecimento de voz em português pelo microfone
- [x] Palavra de ativação "oi claudinho"
- [x] Respostas em voz alta com voz neural masculina
- [x] Modos e comandos por voz, com tolerância a erros de reconhecimento
- [x] Perguntas livres respondidas pelo Claude
- [x] Interface visual com um orbe pulsante que mostra o que ele está fazendo
- [x] Iniciar junto com o Windows, rodando em segundo plano
- [x] Desligar por comando de voz

## 🔵 Interface

Quando o Claudinho acorda, um orbe aparece no canto inferior direito da tela, sempre por cima das outras janelas, e some quando ele volta a dormir. A cor e o ritmo do pulso mostram o estado:

| Cor | Estado |
|---|---|
| 🟢 Verde, pulso lento | Ouvindo o seu comando |
| 🟡 Amarelo, pulso rápido | Pensando (esperando a resposta do Claude) |
| 🔵 Azul, pulso médio | Falando, com a legenda da resposta |

Quando ele liga, o orbe aparece por 2 segundos com a mensagem **"Claudinho pronto!"**.

## 🗣️ Comandos disponíveis

| Comando | O que faz |
|---|---|
| **modo estudo** | Abre o VS Code e o TryHackMe |
| **modo jogo** | Abre a Steam |
| **modo foco** | Abre o VS Code e o Spotify |
| **abre o navegador** | Abre o navegador no Google |
| **que horas são** | Fala a hora atual |
| **modo desligar** | Encerra o Claudinho |

O Claudinho entende frases parecidas: se o reconhecimento de voz ouvir "abril navegador", ele entende "abre o navegador".

Qualquer frase que não for um comando vira uma **pergunta para o Claude**, como "qual é a capital da Noruega?".

Para criar um comando novo, escreva uma função no `comandos.py` que devolve o texto da resposta e adicione uma linha no dicionário `COMANDOS`.

## 🔐 Segurança

- **Allowlist de comandos:** o texto ouvido só escolhe uma função de uma lista fixa e nunca é executado direto no sistema.
- **Claude em modo restrito:** o Claude Code é chamado com `--disallowedTools "*"`, sem nenhuma ferramenta, então ele só consegue responder em texto, sem ler arquivos, editar nada ou rodar comandos.
- **Sem shell:** a pergunta é passada ao Claude Code como argumento de uma lista no `subprocess`, sem passar pelo terminal, o que evita injeção de comandos.
- **Logs fora do Git:** o `claudinho.log` registra o que foi falado, por isso fica no `.gitignore` e nunca vai para o repositório.

## 🛠️ Tecnologias

- [Python 3.12](https://www.python.org/)
- [Vosk](https://alphacephei.com/vosk/): reconhecimento de voz offline
- [Piper](https://github.com/OHF-Voice/piper1-gpl): síntese de voz neural offline (voz `pt_BR-faber-medium`)
- [sounddevice](https://python-sounddevice.readthedocs.io/): captura do microfone e reprodução de áudio
- [Claude Code](https://code.claude.com/): respostas às perguntas, usando o modelo Haiku
- [tkinter](https://docs.python.org/3/library/tkinter.html): interface do orbe, com threads separando a janela do microfone

## 🚀 Como rodar

### Pré-requisitos

- Windows 10 ou 11
- Python 3.12
- Microfone e alto-falante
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

Se nenhum comando for dito em 8 segundos, ele volta a dormir. Para sair, diga **"oi claudinho, modo desligar"** ou aperte `Ctrl + C` no terminal.

Para testar as partes separadamente:
- `python teste_microfone.py`: só o reconhecimento de voz
- `python teste_voz.py`: só a voz do Claudinho
- `python comandos.py`: os comandos, digitando em vez de falar
- `python cerebro.py`: as perguntas ao Claude, digitando em vez de falar
- `python interface.py`: uma demonstração do orbe passando por todos os estados

### Rodar em segundo plano

Para rodar sem a janela do terminal, use o `pythonw.exe` do ambiente virtual:

```powershell
.venv\Scripts\pythonw.exe claudinho.py
```

Sem terminal, tudo que o Claudinho escreveria na tela vai para o arquivo `claudinho.log`. Para ler:

```powershell
Get-Content claudinho.log -Encoding utf8 -Tail 30
```

### Iniciar junto com o Windows

Crie um atalho na pasta Inicializar do Windows, trocando o caminho pelo da sua pasta do projeto:

```powershell
$pastaInicializar = [Environment]::GetFolderPath("Startup")
$shell = New-Object -ComObject WScript.Shell
$atalho = $shell.CreateShortcut("$pastaInicializar\Claudinho.lnk")
$atalho.TargetPath = "C:\Dev\claudinho-assistente\.venv\Scripts\pythonw.exe"
$atalho.Arguments = '"C:\Dev\claudinho-assistente\claudinho.py"'
$atalho.WorkingDirectory = "C:\Dev\claudinho-assistente"
$atalho.Description = "Claudinho, assistente de voz"
$atalho.Save()
```

Para parar de iniciar com o Windows, apague o atalho da pasta Inicializar (`explorer shell:startup`) ou desative o Claudinho em **Gerenciador de Tarefas → Aplicativos de inicialização**.

## 📁 Estrutura do projeto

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

## 📄 Licença

Distribuído sob a licença MIT. Veja o arquivo [LICENSE](LICENSE).

O projeto usa o [Piper](https://github.com/OHF-Voice/piper1-gpl), distribuído sob a licença GPLv3.

## 👤 Autor

Feito por **Gabriel**: [GitHub](https://github.com/g4bri3llucas) · [LinkedIn](https://www.linkedin.com/in/gabriel-lucas-893a342bb)