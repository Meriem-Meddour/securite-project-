from flask import Flask, render_template, request, redirect, session, url_for
import socket
import threading
from flask_socketio import SocketIO, emit, join_room



from auth import (
    load_users,
    save_users,
    hash_password,
    create_account,
    authenticate
)
from app import caesar_encrypt, caesar_decrypt, vigenere_encrypt, substitution_encrypt, transposition_encrypt

from face_auth import register_face, verify_face


app = Flask(__name__)
app.secret_key = "secret_key_for_session"
app.secret_key = "une_clef_secrete"  # Obligatoire pour utiliser session
socketio = SocketIO(app)

connected_users = {}  # username -> session id

socketio = SocketIO(app)

# Quand l'utilisateur se connecte
@socketio.on("connect_user")
def handle_connect(data):
    username = data["username"]
    print(f"{username} connected")

# Quand un message est envoyé
@socketio.on("send_message")
def handle_message(data):
    sender = data["from"]
    target = data["to"]
    message = data["message"]

    # Envoie seulement au destinataire
    emit("receive_message", {"from": sender, "message": message}, room=target)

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
            data = sock.recv(2048)
            if not data:
                raise ConnectionResetError
            messages.append(data.decode())
        except:
            print("[!] Connexion perdue avec le serveur")
            sock = None
            break

# ===============================
# RSA (ALGORITHME GENERAL DU COURS)
# ===============================
import random

# 1. PGCD
def gcd(a, b):
    while b:
        a, b = b, a % b
    return a

# 2. Test de primalité (simple, académique)
def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True

# 3. Génération d’un nombre premier
def generate_prime(start=50, end=200):
    while True:
        p = random.randint(start, end)
        if is_prime(p):
            return p

# 4. Inverse modulaire (calcul de d)
def mod_inverse(e, phi):
    for d in range(3, phi):
        if (e * d) % phi == 1:
            return d
    raise Exception("Inverse modulaire introuvable")

# 5. Génération des clés RSA
def generate_rsa_keys():
    # Génération de p et q
    p = generate_prime()
    q = generate_prime()
    while p == q:
        q = generate_prime()

    # Calcul de n et φ(n)
    p = 31 #pour tester cours
    q = 53 #pour tester cours
    n = p * q
    phi = (p - 1) * (q - 1)

    # Choix de e
    e = random.randrange(3, phi)
    
    while gcd(e, phi) != 1:
        e = random.randrange(3, phi)
    e = 11 #pour tester cours
    
    # Calcul de d
    d = mod_inverse(e, phi)
    d = 851 #pour tester cours

    # Clés
    public_key = (e, n)
    private_key = (d, n)

    # p et q supprimés (secret)
    del p
    del q

    return public_key, private_key


# Génération des clés UNE SEULE FOIS au démarrage
RSA_PUBLIC_KEY, RSA_PRIVATE_KEY = generate_rsa_keys()


# 6. Chiffrement RSA : C = M^e mod n

#fct de position de alphabet 
def alphabet_position(char):
    return ord(char.upper()) - ord('A') + 1

def letter_to_2digits(c):
    return f"{alphabet_position(c):02d}"

def positions_two_digits(message):
    # Renvoie "01 14 05 ..." pour "ANEMONE"
    return " ".join(letter_to_2digits(c) for c in message if c.isalpha())

def groups_three_digits(message):
    # Concatène les paires, pad à gauche et retourne liste de groupes "001","140",...
    digits = ''.join(letter_to_2digits(c) for c in message if c.isalpha())
    pad = (-len(digits)) % 3
    if pad:
        digits = '0' * pad + digits
    return [digits[i:i+3] for i in range(0, len(digits), 3)]

def rsa_encrypt(message):
    e, n = RSA_PUBLIC_KEY
    groups = groups_three_digits(message)
    print(groups)
    encrypted = [pow(int(g), e, n) for g in groups]
    return encrypted  # liste d'entiers chiffrés

# 7. Déchiffrement RSA : M = C^d mod n
def rsa_decrypt(cipher):
    d, n = RSA_PRIVATE_KEY
    # Déchiffre chaque entier pour retrouver les groupes de 3 chiffres (ex: '001','140',...)
    decrypted_groups = [str(pow(c, d, n)).zfill(3) for c in cipher]
    digits = "".join(decrypted_groups)

    # Les zéros de padding ont été ajoutés à gauche lors du chiffrement.
    # Pour retrouver les paires de 2 chiffres originales, on découpe depuis la droite
    pairs = []
    i = len(digits)
    while i > 1:
        pairs.insert(0, digits[i-2:i])
        i -= 2
    # Si reste un chiffre à gauche, c'est du padding (zéro) ; on l'ignore si c'est '0'
    if i == 1 and digits[0] != '0':
        pairs.insert(0, '0' + digits[0])

    # Convertir chaque paire en lettre (01 -> A, ..., 26 -> Z)
    chars = []
    for p in pairs:
        try:
            val = int(p)
        except ValueError:
            chars.append('?')
            continue
        if 1 <= val <= 26:
            chars.append(chr(ord('A') + val - 1))
        else:
            # Valeur inattendue (peut venir du padding), insérer un point d'interrogation
            chars.append('?')

    return "".join(chars)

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
# LOGIN PAGE
# ==========================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        action = request.form.get("action")

        if action == "create":
            success, msg = create_account(username, password)
            if success:
                session["username"] = username      # <- Ajout à la session
                return redirect("/face_register")   # redirige pour enregistrement du visage
            return render_template("login.html", msg=msg)

        elif action == "login":
            success, msg = authenticate(username, password)
            if success:
                session["username"] = username
                return redirect(url_for("chat"))
            return render_template("login.html", msg=msg)

    return render_template("login.html")


# ==========================
# CHAT PAGE
# ==========================
@app.route("/", methods=["GET", "POST"])
def chat():
    global sock
    if "username" not in session:
        return redirect(url_for("login"))

    username = session["username"]

    if request.method == "POST":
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
        
        # ENVOI NORMAL
        if cipher == "caesar":
            encrypted = caesar_encrypt(message, int(key))
        elif cipher == "vigenere":
            encrypted = vigenere_encrypt(message, key)
        elif cipher == "substitution":
            encrypted = substitution_encrypt(message, key)
        elif cipher == "transposition":
            encrypted = transposition_encrypt(message, key)
        elif cipher == "rsa":
            encrypted = rsa_encrypt(message)
        else:
            encrypted = message

        try:
            sock.send(f"{target}::{encrypted}".encode())
        except:
            messages.append("[ERREUR] Connexion perdue avec le serveur")
            sock = None

        return redirect("/")


    return render_template("index.html", messages=messages, username=username)

# ==========================
# logout
# ==========================
@app.route("/logout")
def logout():
    global sock
    session.clear()   # supprime l'utilisateur
    try:
        if sock:
            sock.close()
    except:
        pass
    sock = None
    return redirect(url_for("login"))

# ==========================
# Oubli mot de passe
# ==========================
@app.route("/forgot_password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        username = request.form["username"]

        if verify_face(username):
            session["reset_user"] = username
            return redirect("/reset_password")
        else:
            return "Visage non reconnu"

    return render_template("face_verify.html")

# ====================================
# Réinitialisation du mot de passe
# ====================================
@app.route("/reset_password", methods=["GET","POST"])
def reset_password():
    if "reset_user" not in session:
        return redirect("/login")

    if request.method == "POST":
        password = request.form["password"]
        users = load_users()
        users[session["reset_user"]] = hash_password(password)
        save_users(users)
        session.pop("reset_user")
        return redirect("/login")

    return render_template("reset_password.html")


# ==========================
# face register
# ==========================
@app.route("/face_register", methods=["GET", "POST"])
def face_register():
    username = session.get("username")  # Utiliser get pour éviter KeyError
    if not username:
        return redirect("/login")

    if request.method == "POST":
        if "consent" not in request.form:
            return "Consent required"
        register_face(username)
        return redirect("/")

    return render_template("face_register.html")

#@app.route("/")
#def index():
#    return render_template("index.html")


@socketio.on("connect_user")
def handle_connect(data):
    username = data["username"]
    connected_users[username] = request.sid
    join_room(username)


@socketio.on("send_message")
def handle_message(data):
    sender = data["from"]
    target = data["to"]
    message = data["message"]
    # Envoyer seulement au destinataire
    emit("receive_message", {"from": sender, "message": message}, room=target)

#import jsonify

#@app.route("/get_messages")
#def get_messages():
 #   username = session["username"]
  #  user_msgs = [m for m in messages if m["from"] == username or m["to"] == username]
   # return jsonify(user_msgs)
   
# ==========================
# LANCEMENT
# ==========================
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=True, use_reloader=False)
