import os
import time
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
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


# Nettoyage et préparation du dossier partagé
os.makedirs("shared", exist_ok=True)
for f in ["public_key_S1.pem", "encrypted_aes_key.bin", "encrypted_data.bin"]:
    path = os.path.join("shared", f)
    if os.path.exists(path):
        os.remove(path)

print("=== [S1] INITIALISATION CHIFFREMENT HYBRIDE ===")

# 1. Génération des clés RSA
private_key_S1 = rsa.generate_private_key(
    public_exponent=65537, key_size=2048
)
public_key_S1 = private_key_S1.public_key()

print(f"🔑 Taille de la clé RSA S1 : {private_key_S1.key_size} bits")

# Sauvegarde clé privée localement
with open("private_key_S1.pem", "wb") as f:
    f.write(
        private_key_S1.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        )
    )
afficher_taille_fichier("private_key_S1.pem")

# Sauvegarde clé publique dans shared/
with open("shared/public_key_S1.pem", "wb") as f:
    f.write(
        public_key_S1.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
    )
afficher_taille_fichier("shared/public_key_S1.pem")

print("\n⌛ En attente des données chiffrées de S2...")

# 2. Attente de la réception des fichiers
while not (
    os.path.exists("shared/encrypted_aes_key.bin")
    and os.path.exists("shared/encrypted_data.bin")
):
    time.sleep(1)

time.sleep(0.5)

# Affichage des tailles des fichiers reçus dans shared/
afficher_taille_fichier("shared/encrypted_aes_key.bin")
afficher_taille_fichier("shared/encrypted_data.bin")

# 3. Déchiffrement de la clé AES avec RSA
with open("shared/encrypted_aes_key.bin", "rb") as f:
    encrypted_aes_key = f.read()

aes_key = private_key_S1.decrypt(
    encrypted_aes_key,
    padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None,
    ),
)
print(
    f"🔓 Clé AES déchiffrée avec succès : {len(aes_key)} octets ({len(aes_key)*8} bits)"
)

# 4. Déchiffrement du message avec AES-GCM
with open("shared/encrypted_data.bin", "rb") as f:
    encrypted_data = f.read()

nonce = encrypted_data[:12]
ciphertext = encrypted_data[12:]

aesgcm = AESGCM(aes_key)
message_clair = aesgcm.decrypt(nonce, ciphertext, None).decode("utf-8")

print("\n==============================")
print("[S1] Message reçu et déchiffré :")
print(message_clair)
afficher_infos_message("Longueur du message reçu", message_clair)
print("==============================")