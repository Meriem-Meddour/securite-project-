# server.py
import socket
import threading

HOST = '127.0.0.1'
PORT = 5000

clients = {}  # username -> socket


def handle_client(conn, addr):
    username = None
    try:
        username = conn.recv(1024).decode()
        clients[username] = conn
        print(f"[+] {username} connected")

        while True:
            data = conn.recv(2048)
            if not data:
                break

            message = data.decode()
            print(f"[Encrypted]: {message}")

            if "::" not in message:
                continue

            target, encrypted_msg = message.split("::", 1)

            if target in clients:
                try:
                    clients[target].send(encrypted_msg.encode())
                except:
                    print(f"[!] Impossible d'envoyer à {target}")
            else:
                # 🔴 IMPORTANT : ne PAS fermer la connexion
                conn.send(f"[SERVER] Utilisateur {target} introuvable".encode())

    except Exception as e:
        print("[SERVER ERROR]", e)

    finally:
        if username in clients:
            del clients[username]
        conn.close()
        print(f"[-] {addr} disconnected")



server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

print("[Socket server running]")

while True:
    conn, addr = server.accept()
    threading.Thread(target=handle_client, args=(conn, addr)).start()
