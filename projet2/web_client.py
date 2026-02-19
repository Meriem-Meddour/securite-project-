# web_client.py
from flask import Flask, render_template, request, redirect
import socket
import threading

from app import (
    caesar_encrypt, caesar_decrypt,
    vigenere_encrypt,
    substitution_encrypt,
    transposition_encrypt
)

app = Flask(__name__)

HOST = '127.0.0.1'
PORT = 5000

sock = None
messages = []
break_results = []

# ==========================
# RECEPTION DES MESSAGES
# ==========================
def receive_messages():
    global sock
    while True:
        try:
            data = sock.recv(2048).decode()
            messages.append(data)
        except:
            break

# ==========================
# CASSAGE AUTOMATIQUE CAESAR
# ==========================
LANG_FREQ = {
    "en": "ETAOINSHRDLCUMWFGYPBVKJXQZ",
    "fr": "EAISNRTOLUDCMPVQFBGHJXZKYW",
    "ar": "اويلنتمبكقحجشسفردص"
}

COMMON_NGRAMS = {
    "en": ["TH", "HE", "IN", "ER", "AN"],
    "fr": ["ES", "DE", "LE", "EN", "ON"],
    "ar": ["ال", "لل", "من"]
}

COMMON_WORDS = {
    "fr": ["LE", "LA", "DE", "ET", "EST", "BONJOUR", "HELLO"],
    "en": ["THE", "AND", "IS", "HELLO", "YOU"],
    "ar": ["السلام", "مرحبا", "كيف"]
}



def language_score(text, lang):
    score = 0
    text_u = text.upper()

    # 1️⃣ Fréquences lettres
    for c in text_u:
        if c in LANG_FREQ.get(lang, ""):
            score += 1

    # 2️⃣ N-grams (très fort)
    for ng in COMMON_NGRAMS.get(lang, []):
        if ng in text_u:
            score += 5

    # 3️⃣ Bonus dictionnaire (optionnel)
    for w in COMMON_WORDS.get(lang, []):
        if w in text_u:
            score += 20

    # 4️⃣ Voyelles
    score += sum(1 for c in text_u if c in "AEIOUY")

    # 5️⃣ Pénalité caractères étranges
    score -= sum(1 for c in text_u if not c.isalpha())

    return score

ALPHABETS = {
    "en": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "fr": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "ar": "ابتثجحخدذرزسشصضطظعغفقكلمنهوي"
}


def caesar_break_lang(cipher, lang="en"):
    alphabet = ALPHABETS.get(lang, ALPHABETS["en"])
    n = len(alphabet)
    best_text = ""
    best_key = 0
    best_score = -1
    
    # Mettre le texte en majuscule pour standardiser
    cipher_upper = cipher.upper() if lang in ["en", "fr"] else cipher
    
    for k in range(n):
        text = caesar_decrypt(cipher_upper, k, lang)
        score = language_score(text, lang)
        if score > best_score:
            best_score = score
            best_text = text
            best_key = k

    sorted_scores = sorted([language_score(caesar_decrypt(cipher_upper, k, lang), lang) for k in range(n)], reverse=True)
    if len(sorted_scores) > 1 and sorted_scores[0] != 0:
        confidence = round((sorted_scores[0] - sorted_scores[1]) / abs(sorted_scores[0]) * 100, 2)
    else:
        confidence = 100.0
    confidence = max(0, min(100, confidence))

    return best_text, best_key, confidence






# ==========================
# ROUTE PRINCIPALE
# ==========================
@app.route("/", methods=["GET", "POST"])
def index():
    global sock

    if request.method == "POST":
        username = request.form["username"]
        target = request.form["target"]
        cipher = request.form["cipher"]
        key = request.form["key"]
        message = request.form["message"]
        action = request.form.get("action", "send")
        language = request.form.get("language", "fr")

        # Connexion au serveur UNE seule fois
        if sock is None:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((HOST, PORT))
            sock.send(username.encode())
            threading.Thread(target=receive_messages, daemon=True).start()

        # 🔓 CASSAGE AUTOMATIQUE CAESAR
        #if action == "break_caesar":
         #   clear, found_key, conf = caesar_break(message, language)            
         #   messages.append(
         #       f"[Caesar Break | {language.upper()}] clé={found_key} | confiance={conf}% → {clear}"            
         #   )                
         #   return redirect("/")
        if action == "break_caesar":
            language = request.form.get("language", "en")
            clear, found_key, conf = caesar_break_lang(message, language)

            messages.append(
                f"🔓 Caesar cassé [{language.upper()}] → clé={found_key} | confiance={conf}%"
            )
            messages.append(
                f"📩 Message clair : {clear}"
            )
            return redirect("/")



        # 🔐 ENVOI NORMAL
        if cipher == "caesar":
            encrypted = caesar_encrypt(message, key, language)
        elif cipher == "vigenere":
            encrypted = vigenere_encrypt(message, key)
        elif cipher == "substitution":
            encrypted = substitution_encrypt(message, key)
        elif cipher == "transposition":
            encrypted = transposition_encrypt(message, key)
        else:
            encrypted = message

        sock.send(f"{target}::{encrypted}".encode())
        return redirect("/")

    return render_template("index.html", messages=messages)

# ==========================
# LANCEMENT
# ==========================
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=True, use_reloader=False)
