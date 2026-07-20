import os
import time
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

# --- Fonctions d'affichage des métriques ---
def afficher_taille_fichier(chemin):
    if os.path.exists(chemin):
        taille = os.path.getsize(chemin)
        print(f"📁 Fichier '{chemin}' : {taille} octets")

def afficher_infos_message(nom, message_str):
    caracteres = len(message_str)
    octets = len(message_str.encode('utf-8'))
    print(f"📝 {nom} : {caracteres} caractères ({octets} octets en UTF-8)")

# --- Initialisation & Nettoyage ---
os.makedirs("shared", exist_ok=True)
for f in ["public_key_S1.pem", "msg_S2_to_S1.bin", "msg_S1_to_S2.bin"]:
    path = os.path.join("shared", f)
    if os.path.exists(path):
        os.remove(path)

print("=== [S1] INITIALISATION ===")

# 1. Génération des clés S1
private_key_S1 = rsa.generate_private_key(public_exponent=65537, key_size=2048)
public_key_S1 = private_key_S1.public_key()

print(f"🔑 Taille de la clé RSA S1 : {private_key_S1.key_size} bits")

# Sauvegarde clé privée S1
with open("private_key_S1.pem", "wb") as f:
    f.write(private_key_S1.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    ))
afficher_taille_fichier("private_key_S1.pem")

# Sauvegarde clé publique S1
with open("shared/public_key_S1.pem", "wb") as f:
    f.write(public_key_S1.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ))
afficher_taille_fichier("shared/public_key_S1.pem")

print("\n[S1] Clé publique publiée dans shared/. En attente du message de S2...")

# 2. Attente et déchiffrement du message de S2
while not os.path.exists("shared/msg_S2_to_S1.bin"):
    time.sleep(1)

time.sleep(0.5)
afficher_taille_fichier("shared/msg_S2_to_S1.bin")

with open("shared/msg_S2_to_S1.bin", "rb") as f:
    ciphertext_received = f.read()

message_from_S2 = private_key_S1.decrypt(
    ciphertext_received,
    padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None
    )
).decode('utf-8')

print("\n==============================")
print("[S1] Message reçu de S2 :")
print(message_from_S2)
afficher_infos_message("Longueur du message reçu", message_from_S2)
print("==============================")

# 3. Attente clé publique de S2 & Envoi de la réponse
while not os.path.exists("shared/public_key_S2.pem"):
    time.sleep(1)

with open("shared/public_key_S2.pem", "rb") as f:
    public_key_S2 = serialization.load_pem_public_key(f.read())

reponse_text = "Bonjour S2 ! J'ai bien reçu ton message. Voici ma réponse chiffrée !"
afficher_infos_message("Réponse en clair de S1", reponse_text)

ciphertext_reply = public_key_S2.encrypt(
    reponse_text.encode('utf-8'),
    padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None
    )
)

with open("shared/msg_S1_to_S2.bin", "wb") as f:
    f.write(ciphertext_reply)

print(f"🔒 Taille du chiffré généré : {len(ciphertext_reply)} octets ({len(ciphertext_reply)*8} bits)")
afficher_taille_fichier("shared/msg_S1_to_S2.bin")
print("[S1] Réponse chiffrée envoyée à S2 !")