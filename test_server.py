import socket
import threading
import json

clients = {}  # {username: socket}
lock = threading.Lock()

connected_users = {}  # dictionnaire global des utilisateurs

async def notify_users():
    """Envoie la liste des utilisateurs connectés à tous les clients."""
    if connected_users:
        user_list = list(connected_users.keys())
        message = {"type": "users", "users": user_list}
        for ws in connected_users.values():
            await ws.send(json.dumps(message))


def send_json(sock, obj):
    try:
        sock.sendall((json.dumps(obj) + "\n").encode('utf-8'))
    except:
        pass


def send_to_user(target, msg_obj):
    with lock:
        if target in clients:
            send_json(clients[target], msg_obj)
        else:
            print(f"[!] Utilisateur {target} introuvable.")


# 🔹 Diffuser un message à tous sauf celui qui l’a envoyé
def broadcast_except(sender, msg_obj):
    with lock:
        for user, sock in clients.items():
            if user != sender:
                send_json(sock, msg_obj)


def handle_client(sock, addr):
    username = None
    buffer = b""
    try:
        while True:
            data = sock.recv(4096)
            if not data:
                break
            buffer += data
            while b"\n" in buffer:
                line, buffer = buffer.split(b"\n", 1)
                msg = json.loads(line.decode('utf-8'))

                # 1️⃣ Enregistrement du client
                if msg.get("type") == "register":
                    username = msg.get("username")
                    with lock:
                        clients[username] = sock
                    print(f"[+] {username} connecté depuis {addr}")

                    # 🔔 Notifier tous les clients qu'un nouvel utilisateur a rejoint
                    for u, s in clients.items():
                        if u != username:
                            send_json(s, {"type": "user_joined", "user": username})
                        # 🔄 Envoyer la liste mise à jour à chacun
                        send_json(s, {"type": "list_resp", "users": list(clients.keys())})

                # 2️⃣ Envoi de message
                elif msg.get("type") == "msg":
                    sender = msg.get("from")
                    to = msg.get("to")
                    payload = msg.get("payload")
                    cipher = msg.get("cipher")

                    print(f"{sender} → {to} : {payload}")

                    msg_obj = {
                        "type": "msg",
                        "from": sender,
                        "to": to,
                        "payload": payload,
                        "cipher": cipher
                    }

                    # Envoyer au destinataire
                    send_to_user(to, msg_obj)

                # 3️⃣ Demande de liste des utilisateurs
                elif msg.get("type") == "list":
                    with lock:
                        users = list(clients.keys())
                    send_json(sock, {"type": "list_resp", "users": users})

    except Exception as e:
        print(f"[!] Erreur avec {username}: {e}")
    finally:
        # Déconnexion propre
        if username:
            with lock:
                if username in clients:
                    del clients[username]
            print(f"[-] {username} déconnecté")

            # 🔔 Notifier les autres clients de la déconnexion
            with lock:
                for u, s in clients.items():
                    send_json(s, {"type": "user_left", "user": username})
                    send_json(s, {"type": "list_resp", "users": list(clients.keys())})

        sock.close()



def main():
    host = "127.0.0.1"
    port = 9000
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((host, port))
    server.listen(5)
    print(f"[SERVER] En écoute sur {host}:{port}")

    while True:
        sock, addr = server.accept()
        threading.Thread(target=handle_client, args=(sock, addr), daemon=True).start()


if __name__ == "__main__":
    main()
