import streamlit as st
import socket
import threading
import json
import time

# ------------------------
# Simple Caesar cipher
# ------------------------
def caesar_encrypt(text, shift):
    res = []
    for ch in text:
        if 'a' <= ch <= 'z':
           res.append(chr((ord(ch) - ord('a') + shift) % 26 + ord('a')))
        elif 'A' <= ch <= 'Z':
            res.append(chr((ord(ch) - ord('A') + shift) % 26 + ord('A')))
        else:
            res.append(ch)
    return "".join(res)

def caesar_decrypt(text, shift):
    return caesar_encrypt(text, (-shift) % 26)

# ------------------------
# Network helpers
# ------------------------
def send_json(sock, obj):
    sock.sendall((json.dumps(obj) + "\n").encode('utf-8'))

def recv_loop(sock):
    buffer = b""
    while True:
        try:
            data = sock.recv(4096)
            if not data:
                break
            buffer += data
            while b"\n" in buffer:
                line, buffer = buffer.split(b"\n", 1)
                msg = json.loads(line.decode('utf-8'))

                # Message reçu d'un autre utilisateur
                if msg.get("type") == "msg":
                    sender = msg.get("from")
                    payload = msg.get("payload")
                    cipher = msg.get("cipher")
                    if cipher.lower() == "caesar":
                        plain = caesar_decrypt(payload, st.session_state.key)
                    else:
                        plain = payload
                    st.session_state.messages.append((f"{sender} → you", plain))
                    st.rerun()  # <-- force la mise à jour Streamlit

                # Réponse à la demande de liste
                elif msg.get("type") == "list_resp":
                    st.session_state.users = msg.get("users", [])
                    st.rerun()
                # 🟢 Notification quand un utilisateur se connecte
                elif msg.get("type") == "user_joined":
                    user = msg.get("user")
                    st.session_state.messages.append((f"👋 {user}", "vient de se connecter."))
                    st.rerun()

                # 🔴 Notification quand un utilisateur se déconnecte
                elif msg.get("type") == "user_left":
                    user = msg.get("user")
                    st.session_state.messages.append((f"🚪 {user}", "s'est déconnecté."))
                    st.rerun()

        except:
            break

# ------------------------
# Streamlit UI
# ------------------------
st.title("🔐 Secure Messaging Client (Caesar Cipher)")

server_host = st.text_input("Server IP", "127.0.0.1")
server_port = st.number_input("Port", 9000)
username = st.text_input("Your username")

# Session states
if "connected" not in st.session_state:
    st.session_state.connected = False
if "sock" not in st.session_state:
    st.session_state.sock = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "users" not in st.session_state:
    st.session_state.users = []
if "key" not in st.session_state:
    st.session_state.key = 3

# Choose cipher + key
cipher = st.selectbox("Cipher method", ["Caesar"])
st.session_state.key = st.number_input("Encryption key (integer)", 3, step=1)

# Connect
if not st.session_state.connected and st.button("Connect to Server"):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.connect((server_host, int(server_port)))
        send_json(sock, {"type": "register", "username": username})
        st.session_state.sock = sock
        st.session_state.connected = True
        threading.Thread(target=recv_loop, args=(sock,), daemon=True).start()
        st.success("✅ Connected successfully!")
    except Exception as e:
        st.error(f"❌ Connection failed: {e}")

if st.session_state.connected:
    st.subheader("📜 Connected Users")

    if st.button("🔄 Refresh user list"):
        send_json(st.session_state.sock, {"type": "list"})

    if st.session_state.users:
        st.write(", ".join(st.session_state.users))
    else:
        st.info("No other users connected yet.")

    # Send message
    st.subheader("💬 Send a message")
    if st.session_state.users:
        to = st.selectbox("Recipient username", st.session_state.users)
    else:
        to = None
    
    st.info("No users available yet.")

    text = st.text_area("Message to send")

    if st.button("Send message"):
        payload = caesar_encrypt(text, st.session_state.key)
        msg = {
            "type": "msg",
            "from": username,
            "to": to,
            "cipher": cipher.lower(),
            "payload": payload
        }
        send_json(st.session_state.sock, msg)
        st.session_state.messages.append((f"you → {to}", text))
        st.success("📨 Message sent!")
        st.rerun()


    