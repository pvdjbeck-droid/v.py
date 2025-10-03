import sqlite3
import pyttsx3
import speech_recognition as sr
import webbrowser
from textblob import TextBlob
import os

# Caminho para os arquivos de banco de dados
DB_PATH = r"C:\Users\Freitas\Documents\V\BD\metadados.db"

# Conectar (ou criar) banco de dados local
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Criar tabela para conhecimento (se ainda não existir)
cursor.execute('''
CREATE TABLE IF NOT EXISTS conhecimento (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo TEXT,
    entrada TEXT,
    resposta TEXT
)
''')
conn.commit()

# Função para Veronica falar
def falar(texto):
    engine = pyttsx3.init()
    engine.setProperty('rate', 150)  # Velocidade da fala
    engine.say(texto)
    engine.runAndWait()

# Função para Veronica ouvir
def ouvir_comando():
    reconhecedor = sr.Recognizer()
    with sr.Microphone() as fonte:
        print("Estou ouvindo...")
        reconhecedor.adjust_for_ambient_noise(fonte)
        audio = reconhecedor.listen(fonte)
    try:
        comando = reconhecedor.recognize_google(audio, language='pt-BR')
        print("Você disse: " + comando)
        return comando.lower()
    except sr.UnknownValueError:
        print("Desculpe, não consegui entender.")
        return ""
    except sr.RequestError:
        print("Erro de conexão com o serviço de reconhecimento.")
        return ""

# Função para buscar resposta no banco de dados
def buscar_resposta(entrada):
    cursor.execute("SELECT resposta FROM conhecimento WHERE entrada = ?", (entrada,))
    resultado = cursor.fetchone()
    if resultado:
        return resultado[0]  # Retorna a resposta encontrada
    else:
        return None

# Função para salvar novo conhecimento no banco de dados
def salvar_conhecimento(entrada, resposta, tipo="conversa"):
    cursor.execute("INSERT INTO conhecimento (tipo, entrada, resposta) VALUES (?, ?, ?)", (tipo, entrada, resposta))
    conn.commit()

# Função para abrir o navegador
def abrir_navegador():
    webbrowser.open('https://www.google.com')

# Função para fazer uma pesquisa no Google
def fazer_pesquisa(query):
    url = f"https://www.google.com/search?q={query}"
    webbrowser.open(url)

# Função para analisar o sentimento da frase
def analisar_sentimento(texto):
    blob = TextBlob(texto)
    sentimento = blob.sentiment.polarity  # Mede a polaridade (-1 a 1)
    
    if sentimento > 0.1:
        return "positiva"
    elif sentimento < -0.1:
        return "negativa"
    else:
        return "neutra"

# Função principal que executa os comandos da Veronica
def executar_comando():
    while True:
        comando = ouvir_comando()  # Espera e ouve o comando
        
        # Se o comando for para abrir o navegador
        if "abrir navegador" in comando:
            falar("Abrindo o navegador... O que você quer procurar?")
            abrir_navegador()
        
        # Se o comando for para pesquisar no Google
        elif "pesquisar" in comando:
            pesquisa = comando.replace("pesquisar", "").strip()
            if pesquisa:
                falar(f"Pesquisando por {pesquisa}")
                fazer_pesquisa(pesquisa)
            else:
                falar("Você não me disse o que pesquisar. Tente de novo.")
        
        # Se o comando for para saber como a Veronica está
        elif "como você está" in comando:
            falar("Eu estou sempre ótima... Como você está? Não me venha com dramas.")
        
        # Se o comando for para encerrar o programa
        elif "sair" in comando:
            falar("Saindo... Não me faça voltar!")
            break
        
        # Respostas baseadas no banco de dados
        resposta = buscar_resposta(comando)
        if resposta:  # Se encontrou resposta no banco
            falar(resposta)
        else:
            # Caso não tenha uma resposta, Veronica pergunta e aprende
            falar("Não sei ainda como responder isso. Me ensina?")
            nova_resposta = ouvir_comando()
            salvar_conhecimento(comando, nova_resposta)
            falar(f"Beleza, vou lembrar disso para a próxima vez.")
        
        # Analisando o sentimento do comando
        sentimento = analisar_sentimento(comando)
        if sentimento == "negativa":
            falar("Parece que você está um pouco irritado. Vou tentar melhorar sua vibe.")
        
        # Outras interações podem ser adicionadas conforme necessário...

# Iniciar Veronica
falar("Olá, eu sou a Veronica. Como posso te ajudar hoje?")
executar_comando()  # Inicia a Veronica e começa a ouvir comandos
