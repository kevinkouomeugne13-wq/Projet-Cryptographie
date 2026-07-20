import os
import time
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


# --- Fonctions utilitaires d'affichage ---
def afficher_taille_fichier(chemin):
    if os.path.exists(chemin):
        taille = os.path.getsize(chemin)
        print(f"📁 Fichier '{chemin}' : {taille} octets")


def afficher_infos_message(nom, message_str):
    caracteres = len(message_str)
    octets = len(message_str.encode("utf-8"))
    print(f"📝 {nom} : {caracteres} caractères ({octets} octets en UTF-8)")


print("=== [S2] INITIALISATION CHIFFREMENT HYBRIDE ===")

# 1. Attente de la clé publique RSA de S1
print("⌛ Attente de la clé publique de S1...")
while not os.path.exists("shared/public_key_S1.pem"):
    time.sleep(1)

afficher_taille_fichier("shared/public_key_S1.pem")

with open("shared/public_key_S1.pem", "rb") as f:
    public_key_S1 = serialization.load_pem_public_key(f.read())

# 2. Génération de la clé AES-256
aes_key = AESGCM.generate_key(bit_length=256)
print(
    f"🔑 Clé symétrique AES-256 générée : {len(aes_key)} octets ({len(aes_key)*8} bits)"
)

# 3. Chiffrement du message avec AES
message = "Bonjour S1 ! Ceci est un message transmis en chiffrement hybride (RSA + AES-256)."
afficher_infos_message("Message original S2", message)

nonce = os.urandom(12)  # Nonce de 12 octets
aesgcm = AESGCM(aes_key)
ciphertext = aesgcm.encrypt(nonce, message.encode("utf-8"), None)

# 4. Chiffrement de la clé AES avec la clé publique RSA de S1
encrypted_aes_key = public_key_S1.encrypt(
    aes_key,
    padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None,
    ),
)

# 5. Écriture des fichiers dans shared/
with open("shared/encrypted_aes_key.bin", "wb") as f:
    f.write(encrypted_aes_key)

with open("shared/encrypted_data.bin", "wb") as f:
    f.write(nonce + ciphertext)

print(
    f"🔒 Clé AES chiffrée (en mémoire) : {len(encrypted_aes_key)} octets ({len(encrypted_aes_key)*8} bits)"
)
afficher_taille_fichier("shared/encrypted_aes_key.bin")

print(f"🔒 Données chiffrées (nonce + ciphertext) : {len(nonce + ciphertext)} octets")
afficher_taille_fichier("shared/encrypted_data.bin")

print("\n🚀 Transmission hybride effectuée avec succès !")