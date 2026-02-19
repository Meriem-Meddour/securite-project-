from auth import create_account, authenticate

def main():
    while True:
        print("\n1. Créer un compte")
        print("2. Se connecter")
        print("3. Quitter")
        choice = input("Choix: ")

        if choice == "1":
            username = input("Nom d'utilisateur: ")
            password = input("Mot de passe: ")
            success, msg = create_account(username, password)
            print(msg)

        elif choice == "2":
            username = input("Nom d'utilisateur: ")
            password = input("Mot de passe: ")
            success, msg = authenticate(username, password)
            print(msg)
            if success:
                print(f"Bienvenue {username} !")
                # Ici, tu peux lancer la partie chat ou autre
                break

        elif choice == "3":
            break
        else:
            print("Choix invalide")

if __name__ == "__main__":
    main()
