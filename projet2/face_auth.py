import cv2
import os
import numpy as np

# ==========================
# DOSSIER DE STOCKAGE
# ==========================
FACE_DIR = "faces"
os.makedirs(FACE_DIR, exist_ok=True)

# ==========================
# CLASSIFIEUR VISAGE
# ==========================
FACE_CASCADE = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

# ==========================
# ENREGISTREMENT DU VISAGE
# ==========================
def register_face(username):
    """
    Capture et enregistre le visage de l'utilisateur lors de la création du compte.
    Un seul visage est autorisé.
    """
    cam = cv2.VideoCapture(0)
    print("📸 Appuyez sur ESPACE pour capturer votre visage")

    face_img = None

    while True:
        ret, frame = cam.read()
        if not ret:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = FACE_CASCADE.detectMultiScale(gray, 1.3, 5)

        # Dessiner rectangle autour du visage
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

        cv2.imshow("Enregistrement du visage", frame)

        key = cv2.waitKey(1) & 0xFF

        # ESPACE + exactement 1 visage
        if key == 32 and len(faces) == 1:
            (x, y, w, h) = faces[0]
            face_img = gray[y:y + h, x:x + w]
            break

    cam.release()
    cv2.destroyAllWindows()

    if face_img is None:
        return False, "Visage non valide"

    # Normalisation du template biométrique
    face_img = cv2.resize(face_img, (100, 100))
    face_img = cv2.equalizeHist(face_img)

    # Sauvegarde du template
    cv2.imwrite(f"{FACE_DIR}/{username}.jpg", face_img)

    return True, "Visage enregistré avec succès"


# ==========================
# VÉRIFICATION FACIALE
# ==========================
def verify_face(username):
    """
    Vérifie l'identité de l'utilisateur par reconnaissance faciale
    avant la réinitialisation du mot de passe.
    """
    stored_path = f"{FACE_DIR}/{username}.jpg"

    if not os.path.exists(stored_path):
        return False

    stored_face = cv2.imread(stored_path, cv2.IMREAD_GRAYSCALE)

    cam = cv2.VideoCapture(0)
    print("🔍 Regardez la caméra pour vérification")

    while True:
        ret, frame = cam.read()
        if not ret:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = FACE_CASCADE.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            live_face = gray[y:y + h, x:x + w]
            live_face = cv2.resize(live_face, (100, 100))
            live_face = cv2.equalizeHist(live_face)

            # Comparaison simple (distance moyenne)
            diff = cv2.absdiff(stored_face, live_face)
            score = np.mean(diff)

            if score < 60:
                cam.release()
                cv2.destroyAllWindows()
                return True

        cv2.imshow("Vérification faciale", frame)

        # ESPACE pour arrêter
        if cv2.waitKey(1) & 0xFF == 32:
            break

    cam.release()
    cv2.destroyAllWindows()
    return False
