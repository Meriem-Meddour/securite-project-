# web_client.py
from flask import Flask, render_template, request, redirect
import socket
import threading
from cipher import (
    caesar_encrypt, vigenere_encrypt,
    substitution_encrypt, transposition_encrypt
)

app = Flask(__name__)

HOST = '127.0.0.1'
PORT = 5000

sock = None
messages = []


def receive_messages():
    global sock
    while True:
        try:
            data = sock.recv(2048).decode()
            messages.append(data)
        except:
            break


@app.route("/", methods=["GET", "POST"])
def index():
    global sock

    if request.method == "POST":
        username = request.form["username"]
        target = request.form["target"]
        cipher = request.form["cipher"]
        key = request.form["key"]
        message = request.form["message"]

        if sock is None:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((HOST, PORT))
            sock.send(username.encode())
            threading.Thread(target=receive_messages, daemon=True).start()

        if cipher == "caesar":
            encrypted = caesar_encrypt(message, int(key))
        elif cipher == "vigenere":
            encrypted = vigenere_encrypt(message, key)
        elif cipher == "substitution":
            encrypted = substitution_encrypt(message, key)
        elif cipher == "transposition":
            encrypted = transposition_encrypt(message, key)
            
        sock.send(f"{target}::{encrypted}".encode())

        return redirect("/")

    return render_template("index.html", messages=messages)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=True)

