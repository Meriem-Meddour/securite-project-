import json
import os
import hashlib

# =====================================
# FICHIER DE STOCKAGE DES UTILISATEURS
# =====================================
# Contient les utilisateurs sous la forme :
# {
#   "username1": "hash_password",
#   "username2": "hash_password"
# }
DB_FILE = "users.json"


# =====================================
# CHARGEMENT DES UTILISATEURS
# =====================================
def load_users():
    """
    Charge les utilisateurs depuis le fichier JSON.
    - Si le fichier n'existe pas → retourne {}
    - Si le fichier est vide → retourne {}
    """
    if not os.path.exists(DB_FILE) or os.path.getsize(DB_FILE) == 0:
        return {}

    with open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


# =====================================
# SAUVEGARDE DES UTILISATEURS
# =====================================
def save_users(users):
    """
    Sauvegarde le dictionnaire users dans users.json
    """
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=4)


# =====================================
# HASH DU MOT DE PASSE
# =====================================
def hash_password(password):
    """
    Hash du mot de passe avec SHA-256
    (les mots de passe ne sont JAMAIS stockés en clair)
    """
    return hashlib.sha256(password.encode()).hexdigest()


# =====================================
# CRÉATION DE COMPTE
# =====================================
def create_account(username, password):
    """
    Crée un nouveau compte utilisateur
    - Vérifie si le username existe déjà
    - Stocke uniquement le hash du mot de passe
    """
    users = load_users()

    if username in users:
        return False, "Nom d'utilisateur déjà utilisé"

    users[username] = hash_password(password)
    save_users(users)

    return True, "Compte créé avec succès"


# =====================================
# AUTHENTIFICATION
# =====================================
def authenticate(username, password):
    """
    Vérifie les identifiants utilisateur
    """
    users = load_users()

    if username not in users:
        return False, "Utilisateur non trouvé"

    if users[username] != hash_password(password):
        return False, "Mot de passe incorrect"

    return True, "Connexion réussie"
