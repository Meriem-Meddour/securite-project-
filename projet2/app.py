from flask import Flask, render_template, request

app = Flask(__name__)
messages = []

# ===============================
# CAESAR
# ===============================
ALPHABETS = {
    "en": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "fr": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "ar": "ابتثجحخدذرزسشصضطظعغفقكلمنهوي"
}

def caesar_encrypt(text, key, lang="en"):
    res = ""
    key = int(key)
    alphabet = ALPHABETS.get(lang, ALPHABETS["en"])
    n = len(alphabet)
    
    # Mettre tout le texte en majuscule pour FR/EN
    if lang in ["en", "fr"]:
        text = text.upper()

    for c in text:
        if c in alphabet:
            idx = alphabet.index(c)
            res += alphabet[(idx + key) % n]
        else:
            res += c
    return res

def caesar_decrypt(text, key, lang="en"):
    return caesar_encrypt(text, -int(key), lang)


# Cassage automatique de Caesar

LANG_FREQ = {
    "fr": "EAISNRTOLU",
    "en": "ETAOINSHRD",
    "ar": "اويلنمرتب"
}

def language_score(text, lang):
    freq = LANG_FREQ.get(lang, "")
    score = 0
    for c in text:
        if c.upper() in freq or c in freq:
            score += 1
    return score


def caesar_break(cipher, lang):
    best_text = ""
    best_key = 0
    best_score = -1

    for k in range(26):
        text = caesar_decrypt(cipher, k)
        score = language_score(text, lang)

        if score > best_score:
            best_score = score
            best_text = text
            best_key = k

    confidence = round((best_score / max(len(cipher),1)) * 100, 2)

    return best_text, best_key, confidence


# ===============================
# VIGENERE
# ===============================
def vigenere_encrypt(text, key):
    res = ""
    key = key.upper()
    j = 0
    for c in text.upper():
        if c.isalpha():
            res += chr((ord(c)-65 + ord(key[j % len(key)])-65) % 26 + 65)
            j += 1
    return res

def vigenere_decrypt(text, key):
    res = ""
    key = key.upper()
    j = 0
    for c in text:
        res += chr((ord(c)-65 - (ord(key[j % len(key)])-65)) % 26 + 65)
        j += 1
    return res

# ===============================
# SUBSTITUTION
# ===============================
def substitution_encrypt(text, key):
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    key = key.upper()
    table = dict(zip(alphabet, key))
    return "".join(table.get(c, c) for c in text.upper())

def substitution_decrypt(text, key):
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    key = key.upper()
    table = dict(zip(key, alphabet))
    return "".join(table.get(c, c) for c in text.upper())

# ===============================
# TRANSPOSITION (COURS)
# ===============================
def transposition_encrypt(text, key):
    key = int(key)
    text = text.replace(" ", "").upper()

    while len(text) % key != 0:
        text += "X"

    rows = len(text) // key
    table = [text[i*key:(i+1)*key] for i in range(rows)]

    return "".join(table[r][c] for c in range(key) for r in range(rows))

def transposition_decrypt(text, key):
    key = int(key)
    rows = len(text) // key
    table = [[""]*key for _ in range(rows)]

    idx = 0
    for c in range(key):
        for r in range(rows):
            table[r][c] = text[idx]
            idx += 1

    return "".join("".join(row) for row in table).rstrip("X")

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


# ===============================
# FLASK
# ===============================
@app.route("/", methods=["GET","POST"])
def index():
    if request.method == "POST":
        user = request.form["username"]
        cipher = request.form["cipher"]
        msg = request.form["message"]
        key = request.form.get("key","")

        if cipher == "caesar":
            enc = caesar_encrypt(msg, key)
        elif cipher == "vigenere":
            enc = vigenere_encrypt(msg, key)
        elif cipher == "substitution":
            enc = substitution_encrypt(msg, key)
        elif cipher == "transposition":
            enc = transposition_encrypt(msg, key)
        elif cipher == "rsa":
            enc = rsa_encrypt(msg)
        elif cipher == "break_caesar":
            enc, k = caesar_break(msg)
            messages.append(f"[Decoded Caesar | key={k}] {enc}")
            return render_template("index.html", messages=messages)

        messages.append(f"[Encrypted] {user} :: {enc}")

    return render_template("index.html", messages=messages)

if __name__ == "__main__":
    app.run(port=8000, debug=True)
