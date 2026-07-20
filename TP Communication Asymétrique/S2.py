from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding
import time
import os

# Fonction d'affichage de la taille
def afficher_taille(fichier):
    if os.path.exists(fichier):
        taille = os.path.getsize(fichier)
        print(f"{fichier} : {taille} octets")

os.makedirs("shared", exist_ok=True)

print("Recherche de la clé publique...")

while not os.path.exists("shared/public_key.pem"):
    time.sleep(2)

print("Clé publique trouvée.")

with open("shared/public_key.pem", "rb") as f:
    public_key = serialization.load_pem_public_key(f.read())

with open("message.txt", "rb") as f:
    message = f.read()

ciphertext = public_key.encrypt(
    message,
    padding.OAEP(
        mgf=padding.MGF1(hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None
    )
)

with open("shared/message_chiffre.bin", "wb") as f:
    f.write(ciphertext)

    # Afficher la taille
afficher_taille("shared/message_chiffre.bin")

print("Message chiffré envoyé.")