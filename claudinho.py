import json
import os
import queue
import signal
import sys
import threading
import time

import numpy as np
import sounddevice as sd
from piper import PiperVoice
from vosk import Model, KaldiRecognizer

from cerebro import perguntar_ao_claude
from comandos import COMANDO_DESLIGAR, encontrar_comando, executar_comando
from interface import Orbe

PASTA_PROJETO = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_LOG = "claudinho.log"
CAMINHO_MODELO = "modelos/vosk-model-small-pt-0.3"
CAMINHO_VOZ = "vozes/pt_BR-faber-medium.onnx"
TAXA_AMOSTRAGEM = 16000


PALAVRA_ATIVACAO = "oi claudinho"
TEMPO_ESPERA_COMANDO = 8


fila_audio = queue.Queue()


def preparar_ambiente():
    """Ajusta a pasta de trabalho e, sem terminal (pythonw), manda os prints para um arquivo de log."""
    os.chdir(PASTA_PROJETO)

    if sys.stdout is None:
        arquivo_log = open(ARQUIVO_LOG, "a", encoding="utf-8", buffering=1)
        sys.stdout = arquivo_log
        sys.stderr = arquivo_log

    print(f"\n===== Claudinho iniciado em {time.strftime('%d/%m/%Y %H:%M:%S')} =====", flush=True)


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


def carregar_voz():
    """Carrega a voz do Piper. Devolve a voz pronta, ou None se der erro."""
    if not os.path.isfile(CAMINHO_VOZ):
        print(f"ERRO: arquivo de voz não encontrado em {os.path.abspath(CAMINHO_VOZ)}", flush=True)
        return None

    print("Carregando a voz...", flush=True)
    try:
        voz = PiperVoice.load(CAMINHO_VOZ)
    except Exception as erro:
        print(f"ERRO ao carregar a voz: {erro}", flush=True)
        return None
    print("Voz carregada!", flush=True)

    return voz


def falar(voz, texto):
    """Transforma o texto em áudio com o Piper e toca no alto-falante."""
    pedacos = [pedaco.audio_int16_bytes for pedaco in voz.synthesize(texto)]
    audio = np.frombuffer(b"".join(pedacos), dtype=np.int16)

    sd.play(audio, voz.config.sample_rate)
    sd.wait()


def descartar_audio_acumulado(reconhecedor):
    """Joga fora o áudio captado enquanto o Claudinho falava, para ele não ouvir a própria voz."""
    while not fila_audio.empty():
        fila_audio.get_nowait()
    reconhecedor.Reset()


def responder(voz, reconhecedor, orbe, texto):
    """Mostra a resposta no terminal e no orbe, fala em voz alta e limpa o áudio acumulado."""
    print(f"Claudinho: {texto}", flush=True)
    orbe.mostrar("falando", texto)
    falar(voz, texto)
    descartar_audio_acumulado(reconhecedor)


def atender(voz, reconhecedor, orbe, texto):
    """Responde a um comando ou pergunta. Devolve True se o pedido foi para desligar."""
    print(f"Você disse: {texto}", flush=True)

    frase = encontrar_comando(texto)
    if frase is not None:
        resposta = executar_comando(texto)
    else:
        responder(voz, reconhecedor, orbe, "Deixa eu pensar...")
        orbe.mostrar("pensando", "Pensando...")
        resposta = perguntar_ao_claude(texto)

    responder(voz, reconhecedor, orbe, resposta)
    return frase == COMANDO_DESLIGAR


def ouvir(voz, reconhecedor, orbe):
    """Loop do microfone. Roda numa thread separada da janela do orbe."""
    acordado = False
    hora_que_acordou = 0

    with sd.RawInputStream(
        samplerate=TAXA_AMOSTRAGEM,
        blocksize=8000,
        dtype="int16",
        channels=1,
        callback=receber_audio,
    ):
        print(f'Dormindo... diga "{PALAVRA_ATIVACAO}" para me acordar. ("modo desligar" ou Ctrl+C para sair.)', flush=True)
        orbe.mostrar("ouvindo", "Claudinho pronto!")
        time.sleep(2)
        orbe.esconder()

        while True:
            dados = fila_audio.get()

            if acordado and time.time() - hora_que_acordou > TEMPO_ESPERA_COMANDO:
                acordado = False
                print("Ninguém falou nada... voltando a dormir.", flush=True)
                orbe.esconder()

            if not reconhecedor.AcceptWaveform(dados):
                continue

            texto = json.loads(reconhecedor.Result()).get("text", "")
            if not texto:
                continue

            if acordado:
                pedido = texto
            elif PALAVRA_ATIVACAO in texto:
                pedido = texto.split(PALAVRA_ATIVACAO, 1)[1].strip()
                if not pedido:
                    responder(voz, reconhecedor, orbe, "Sim?")
                    orbe.mostrar("ouvindo", "Estou ouvindo...")
                    acordado = True
                    hora_que_acordou = time.time()
                    continue
            else:
                continue

            if atender(voz, reconhecedor, orbe, pedido):
                orbe.fechar()
                return

            acordado = False
            print("Voltando a dormir...", flush=True)
            orbe.esconder()


def rodar_assistente(voz, reconhecedor, orbe):
    """Roda o ouvir() e fecha a janela se der erro, para o programa não ficar aberto sem funcionar."""
    try:
        ouvir(voz, reconhecedor, orbe)
    except Exception as erro:
        print(f"ERRO no assistente: {erro}", flush=True)
        orbe.fechar()


def main():
    preparar_ambiente()

    reconhecedor = carregar_reconhecedor()
    if reconhecedor is None:
        return

    voz = carregar_voz()
    if voz is None:
        return

    orbe = Orbe()

    def ao_apertar_ctrl_c(sinal, quadro):
        print("\nEncerrado.", flush=True)
        orbe.fechar()

    signal.signal(signal.SIGINT, ao_apertar_ctrl_c)

    threading.Thread(target=rodar_assistente, args=(voz, reconhecedor, orbe), daemon=True).start()
    orbe.iniciar()


if __name__ == "__main__":
    main()