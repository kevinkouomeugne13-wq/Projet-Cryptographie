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

print("=== [S2] INITIALISATION ===")

# 1. Génération des clés S2
private_key_S2 = rsa.generate_private_key(public_exponent=65537, key_size=2048)
public_key_S2 = private_key_S2.public_key()

print(f"🔑 Taille de la clé RSA S2 : {private_key_S2.key_size} bits")

# Sauvegarde clé privée S2
with open("private_key_S2.pem", "wb") as f:
    f.write(private_key_S2.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    ))
afficher_taille_fichier("private_key_S2.pem")

# Sauvegarde clé publique S2
with open("shared/public_key_S2.pem", "wb") as f:
    f.write(public_key_S2.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ))
afficher_taille_fichier("shared/public_key_S2.pem")

# 2. Attente de la clé publique de S1 & envoi du premier message
print("\n[S2] Attente de la clé publique de S1...")
while not os.path.exists("shared/public_key_S1.pem"):
    time.sleep(1)

with open("shared/public_key_S1.pem", "rb") as f:
    public_key_S1 = serialization.load_pem_public_key(f.read())

message_init = "Salut S1 ! Ceci est le premier message de la conversation bidirectionnelle."
afficher_infos_message("Message initial S2", message_init)

ciphertext_sent = public_key_S1.encrypt(
    message_init.encode('utf-8'),
    padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None
    )
)

with open("shared/msg_S2_to_S1.bin", "wb") as f:
    f.write(ciphertext_sent)

print(f"🔒 Taille du chiffré généré : {len(ciphertext_sent)} octets ({len(ciphertext_sent)*8} bits)")
afficher_taille_fichier("shared/msg_S2_to_S1.bin")
print("[S2] Message initial chiffré envoyé à S1 !")

# 3. Attente et déchiffrement de la réponse de S1
print("\n[S2] En attente de la réponse de S1...")
while not os.path.exists("shared/msg_S1_to_S2.bin"):
    time.sleep(1)

time.sleep(0.5)
afficher_taille_fichier("shared/msg_S1_to_S2.bin")

with open("shared/msg_S1_to_S2.bin", "rb") as f:
    ciphertext_reply = f.read()

reply_from_S1 = private_key_S2.decrypt(
    ciphertext_reply,
    padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None
    )
).decode('utf-8')

print("\n==============================")
print("[S2] Réponse reçue de S1 :")
print(reply_from_S1)
afficher_infos_message("Longueur de la réponse reçue", reply_from_S1)
print("==============================")