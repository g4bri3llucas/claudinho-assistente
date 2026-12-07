import difflib
import os
import subprocess
import webbrowser
from datetime import datetime


COMANDO_DESLIGAR = "modo desligar"


# ---------- Ações básicas ----------

def abrir_vscode():
    """Abre o VS Code pelo comando "code", que o instalador coloca no PATH."""
    subprocess.Popen("code", shell=True, creationflags=subprocess.CREATE_NO_WINDOW)


def abrir_spotify():
    """Abre o Spotify pelo link especial "spotify:"."""
    os.startfile("spotify:")


def abrir_steam():
    """Abre a Steam pelo link especial "steam://"."""
    os.startfile("steam://open/main")


# ---------- Comandos (cada um devolve o que o Claudinho vai falar) ----------

def modo_estudo():
    abrir_vscode()
    webbrowser.open("https://tryhackme.com")
    return "Modo estudo ativado. Abrindo o VS Code e o TryHackMe. Bons estudos!"


def modo_jogo():
    abrir_steam()
    return "Modo jogo ativado. Abrindo a Steam. Bom jogo!"


def modo_foco():
    abrir_vscode()
    abrir_spotify()
    return "Modo foco ativado. Abrindo o VS Code e o Spotify."


def abrir_navegador():
    webbrowser.open("https://www.google.com")
    return "Abrindo o navegador."


def dizer_horas():
    agora = datetime.now()
    horas = agora.hour
    minutos = agora.minute
    palavra_hora = "hora" if horas == 1 else "horas"
    palavra_minuto = "minuto" if minutos == 1 else "minutos"
    return f"Agora são {horas} {palavra_hora} e {minutos} {palavra_minuto}."


def desligar():
    """Só devolve a despedida. Quem desliga de verdade é o claudinho.py."""
    return "Desligando. Até mais!"


# ---------- Tabela de comandos ----------

COMANDOS = {
    "modo estudo": modo_estudo,
    "modo jogo": modo_jogo,
    "modo foco": modo_foco,
    "abre o navegador": abrir_navegador,
    "que horas são": dizer_horas,
    COMANDO_DESLIGAR: desligar,
}


# ---------- Lógica para encontrar e executar ----------

def encontrar_comando(texto):
    """Procura o comando mais parecido com o texto ouvido. Devolve a frase do comando, ou None."""
    parecidos = difflib.get_close_matches(texto, COMANDOS.keys(), n=1, cutoff=0.6)
    if parecidos:
        return parecidos[0]
    return None


def executar_comando(texto):
    """Encontra e executa o comando. Devolve o texto que o Claudinho vai falar."""
    frase = encontrar_comando(texto)
    if frase is None:
        return "Desculpe, não entendi esse comando."

    print(f"Comando encontrado: {frase}", flush=True)
    funcao = COMANDOS[frase]
    try:
        return funcao()
    except Exception as erro:
        print(f"ERRO ao executar '{frase}': {erro}", flush=True)
        return "Tive um problema para executar esse comando."


# ---------- Teste digitando (só roda se executar este arquivo direto) ----------

if __name__ == "__main__":
    print("Teste dos comandos. Digite um comando, ou 'sair' para encerrar.")
    while True:
        texto = input("> ").strip().lower()
        if texto == "sair":
            break
        print(executar_comando(texto))