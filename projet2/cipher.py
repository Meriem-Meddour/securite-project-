# cipher.py
import math

# ---------- Caesar ----------
def caesar_encrypt(text, key):
    result = ""
    for c in text:
        if c.isalpha():
            base = ord('A') if c.isupper() else ord('a')
            result += chr((ord(c) - base + key) % 26 + base)
        else:
            result += c
    return result

def caesar_decrypt(text, key):
    return caesar_encrypt(text, -key)


# ---------- Vigenère ----------
def vigenere_encrypt(text, key):
    result = ""
    key = key.lower()
    k = 0
    for c in text:
        if c.isalpha():
            base = ord('A') if c.isupper() else ord('a')
            shift = ord(key[k % len(key)]) - ord('a')
            result += chr((ord(c) - base + shift) % 26 + base)
            k += 1
        else:
            result += c
    return result

def vigenere_decrypt(text, key):
    result = ""
    key = key.lower()
    k = 0
    for c in text:
        if c.isalpha():
            base = ord('A') if c.isupper() else ord('a')
            shift = ord(key[k % len(key)]) - ord('a')
            result += chr((ord(c) - base - shift) % 26 + base)
            k += 1
        else:
            result += c
    return result


# ---------- Substitution ----------
def substitution_encrypt(text, key):
    alphabet = "abcdefghijklmnopqrstuvwxyz"
    key = key.lower()
    mapping = dict(zip(alphabet, key))
    result = ""

    for c in text:
        if c.isalpha():
            enc = mapping[c.lower()]
            result += enc.upper() if c.isupper() else enc
        else:
            result += c
    return result

def substitution_decrypt(text, key):
    alphabet = "abcdefghijklmnopqrstuvwxyz"
    key = key.lower()
    reverse = dict(zip(key, alphabet))
    result = ""

    for c in text:
        if c.isalpha():
            dec = reverse[c.lower()]
            result += dec.upper() if c.isupper() else dec
        else:
            result += c
    return result


# ---------- Transposition ----------
def transposition_encrypt(message, key):
    key = int(key)
    message = message.replace(" ", "").upper()

    # Padding avec X
    while len(message) % key != 0:
        message += "X"

    rows = len(message) // key
    table = []

    # Remplissage ligne par ligne
    index = 0
    for r in range(rows):
        row = []
        for c in range(key):
            row.append(message[index])
            index += 1
        table.append(row)

    # Lecture colonne par colonne
    encrypted = ""
    for c in range(key):
        for r in range(rows):
            encrypted += table[r][c]

    return encrypted


def transposition_decrypt(cipher, key):
    key = int(key)
    cipher = cipher.upper()

    rows = len(cipher) // key
    table = [[""] * key for _ in range(rows)]

    index = 0
    # Remplissage colonne par colonne
    for c in range(key):
        for r in range(rows):
            table[r][c] = cipher[index]
            index += 1

    # Lecture ligne par ligne
    decrypted = ""
    for r in range(rows):
        for c in range(key):
            decrypted += table[r][c]

    return decrypted.rstrip("X")
