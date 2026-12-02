import json
import os
import queue
import sys
import time
import sounddevice as sd
from vosk import Model, KaldiRecognizer

CAMINHO_MODELO = "modelos/vosk-model-small-pt-0.3"
TAXA_AMOSTRAGEM = 16000


PALAVRA_ATIVACAO = "oi claudinho"
TEMPO_ESPERA_COMANDO = 8


fila_audio = queue.Queue()


def verificar_modelo():
    """Confere se a pasta do modelo existe e tem os arquivos esperados."""
    caminho_absoluto = os.path.abspath(CAMINHO_MODELO)
    print(f"Procurando o modelo em: {caminho_absoluto}", flush=True)

    if not os.path.isdir(CAMINHO_MODELO):
        print("ERRO: essa pasta não existe.", flush=True)
        return False

    conteudo = os.listdir(CAMINHO_MODELO)
    print(f"Conteúdo da pasta: {conteudo}", flush=True)

    tem_formato_novo = "am" in conteudo and "conf" in conteudo
    tem_formato_antigo = "final.mdl" in conteudo and "mfcc.conf" in conteudo

    if not tem_formato_novo and not tem_formato_antigo:
        print("ERRO: a pasta existe, mas não parece ter um modelo Vosk dentro.", flush=True)
        return False

    return True


def receber_audio(dados, frames, tempo, status):
    """Chamada automaticamente pelo sounddevice a cada pedaço de áudio captado."""
    if status:
        print(status, file=sys.stderr)
    fila_audio.put(bytes(dados))


def carregar_reconhecedor():
    """Verifica e carrega o modelo. Devolve o reconhecedor pronto, ou None se der erro."""
    if not verificar_modelo():
        return None

    print("Carregando o modelo de voz...", flush=True)
    try:
        modelo = Model(CAMINHO_MODELO)
    except Exception as erro:
        print(f"ERRO ao carregar o modelo: {erro}", flush=True)
        return None
    print("Modelo carregado!", flush=True)

    return KaldiRecognizer(modelo, TAXA_AMOSTRAGEM)

def executar_comando(comando):
    """Por enquanto só mostra o comando. Na etapa 4, os protocolos entram aqui."""
    print(f"Comando reconhecido: {comando}", flush=True)


def main():
    reconhecedor = carregar_reconhecedor()
    if reconhecedor is None:
        return

    acordado = False
    hora_que_acordou = 0

    with sd.RawInputStream(
        samplerate=TAXA_AMOSTRAGEM,
        blocksize=8000,
        dtype="int16",
        channels=1,
        callback=receber_audio,
    ):
        print(f'Dormindo... diga "{PALAVRA_ATIVACAO}" para me acordar. (Ctrl+C para sair.)', flush=True)

        while True:
            dados = fila_audio.get()

            if acordado and time.time() - hora_que_acordou > TEMPO_ESPERA_COMANDO:
                acordado = False
                print("Ninguém falou nada... voltando a dormir.", flush=True)

            if not reconhecedor.AcceptWaveform(dados):
                continue

            texto = json.loads(reconhecedor.Result()).get("text", "")
            if not texto:
                continue

            if not acordado:
                executar_comando(texto)
                acordado = False
                print("Voltando a dormir...", flush=True)
            elif PALAVRA_ATIVACAO in texto:
                resto = texto.split(PALAVRA_ATIVACAO, 1)[1].strip()
                if resto:
                    executar_comando(resto)
                    print("Voltando a dormir...", flush=True)
                else:
                    acordado = True
                    hora_que_acordou = time.time()
                    print("Sim? Estou ouvindo...", flush=True)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nEncerrado.")
