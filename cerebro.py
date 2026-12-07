import subprocess
from datetime import datetime


MODELO = "haiku"
TEMPO_LIMITE = 60

INSTRUCOES = (
    "Você é o Claudinho, um assistente de voz em português do Brasil. "
    "Responda em no máximo duas frases curtas, sem markdown, sem emojis e sem listas, "
    "porque a resposta será lida em voz alta."
)


def montar_instrucoes():
    """Junta as instruções fixas com a data e a hora atuais."""
    agora = datetime.now().strftime("%d/%m/%Y %H:%M")
    return f"{INSTRUCOES} Agora são {agora}."


def perguntar_ao_claude(pergunta):
    """Manda a pergunta para o Claude Code e devolve a resposta em texto."""
    comando = [
        "claude",
        "-p",
        "--model", MODELO,
        "--disallowedTools", "*",
        "--no-session-persistence",
        "--system-prompt", montar_instrucoes(),
        pergunta,
    ]

    try:
        resultado = subprocess.run(
            comando,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=TEMPO_LIMITE,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
    except FileNotFoundError:
        print("ERRO: o comando 'claude' não foi encontrado. Ele está no PATH?", flush=True)
        return "Não consegui falar com o Claude. Verifique a instalação do Claude Code."
    except subprocess.TimeoutExpired:
        print(f"ERRO: o Claude demorou mais de {TEMPO_LIMITE} segundos.", flush=True)
        return "O Claude demorou demais para responder. Tente de novo."

    if resultado.returncode != 0:
        print(f"ERRO do Claude Code: {resultado.stderr.strip()}", flush=True)
        return "Tive um problema para falar com o Claude."

    resposta = resultado.stdout.strip()
    return resposta or "O Claude não respondeu nada."


if __name__ == "__main__":
    print("Teste do Claude. Digite uma pergunta, ou 'sair' para encerrar.")
    while True:
        pergunta = input("> ").strip()
        if pergunta.lower() == "sair":
            break
        print(perguntar_ao_claude(pergunta))