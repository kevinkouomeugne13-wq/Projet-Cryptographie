from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
import os
import time

# --- 1. Nettoyage initial des anciens messages chiffrés ---
MESSAGE_CHIFFRE_PATH = "shared/message_chiffre.bin"
if os.path.exists(MESSAGE_CHIFFRE_PATH):
    os.remove(MESSAGE_CHIFFRE_PATH)

# Fonction d'affichage de la taille d'un fichier
def afficher_taille(fichier):
    if os.path.exists(fichier):
        taille = os.path.getsize(fichier)
        print(f"{fichier} : {taille} octets")

os.makedirs("shared", exist_ok=True)

# --- 2. Génération des clés RSA ---
private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048
)

public_key = private_key.public_key()

# Sauvegarde de la clé privée (locale)
with open("private_key.pem", "wb") as f:
    f.write(
        private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
    )

# Afficher la taille
afficher_taille("private_key.pem")

# Sauvegarde de la clé publique (dans le dossier partagé)
with open("shared/public_key.pem", "wb") as f:
    f.write(
        public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
    )

# Afficher la taille
afficher_taille("shared/public_key.pem")

print("Clés RSA générées.")
print("Clé publique déposée dans le dossier shared.")

print("\nEn attente du message chiffré...")

# --- 3. Attente active de l'arrivée du message de S2 ---
while not os.path.exists(MESSAGE_CHIFFRE_PATH):
    time.sleep(1)

# Petite pause de sécurité pour la fin d'écriture de S2
time.sleep(0.5)

print("Message reçu.")

# --- 4. Lecture et déchiffrement ---
with open(MESSAGE_CHIFFRE_PATH, "rb") as f:
    ciphertext = f.read()

# Afficher la taille du message reçu
afficher_taille(MESSAGE_CHIFFRE_PATH)

plaintext = private_key.decrypt(
    ciphertext,
    padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None
    )
)

print("\n==============================")
print("Message déchiffré :")
print(plaintext.decode())
print("==============================")