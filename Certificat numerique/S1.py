import datetime
import os
import time
from cryptography import x509
from cryptography.x509.oid import NameOID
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
for f in ["public_key_S1.pem", "cert_S1.pem", "msg_S2_to_S1.bin", "msg_S1_to_S2.bin"]:
    path = os.path.join("shared", f)
    if os.path.exists(path):
        os.remove(path)

print("=== [S1] INITIALISATION ===")

# 1. Génération des clés RSA de S1
private_key_S1 = rsa.generate_private_key(public_exponent=65537, key_size=2048)
public_key_S1 = private_key_S1.public_key()

print(f"🔑 Taille de la clé RSA S1 : {private_key_S1.key_size} bits")

# Sauvegarde de la clé privée S1 (locale)
with open("private_key_S1.pem", "wb") as f:
    f.write(private_key_S1.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    ))
afficher_taille_fichier("private_key_S1.pem")

# -----------------------------------------------------------------------------
# --- AJOUT PARTIE CERTIFICAT X.509 ---
# -----------------------------------------------------------------------------
# Définition des métadonnées du sujet / émetteur pour le certificat S1
subject = issuer = x509.Name([
    x509.NameAttribute(NameOID.COUNTRY_NAME, "FR"),
    x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "Ile-de-France"),
    x509.NameAttribute(NameOID.LOCALITY_NAME, "Paris"),
    x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Serveur1_Corp"),
    x509.NameAttribute(NameOID.COMMON_NAME, "S1.local"),
])

# Génération et signature du certificat X.509 auto-signé
cert_S1 = x509.CertificateBuilder()\
    .subject_name(subject)\
    .issuer_name(issuer)\
    .public_key(public_key_S1)\
    .serial_number(x509.random_serial_number())\
    .not_valid_before(datetime.datetime.now(datetime.timezone.utc))\
    .not_valid_after(datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=30))\
    .sign(private_key_S1, hashes.SHA256())

# Publication du certificat dans shared/
cert_path = os.path.join("shared", "cert_S1.pem")
with open(cert_path, "wb") as f:
    f.write(cert_S1.public_bytes(serialization.Encoding.PEM))

print("\n📜 Certificat X.509 (S1) généré et publié dans shared/cert_S1.pem")
afficher_taille_fichier(cert_path)

# Enregistrement optionnel de la clé publique brute si nécessaire
with open("shared/public_key_S1.pem", "wb") as f:
    f.write(public_key_S1.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ))
afficher_taille_fichier("shared/public_key_S1.pem")

print("\n[S1] Certificat & Clé publique publiés dans shared/. En attente du message de S2...")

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

# 3. Attente du certificat ou de la clé publique de S2 & Envoi de la réponse
while not os.path.exists("shared/cert_S2.pem") and not os.path.exists("shared/public_key_S2.pem"):
    time.sleep(1)

# Si S2 envoie un certificat X.509, extraire la clé publique depuis le certificat
if os.path.exists("shared/cert_S2.pem"):
    with open("shared/cert_S2.pem", "rb") as f:
        cert_S2 = x509.load_pem_x509_certificate(f.read())
        public_key_S2 = cert_S2.public_key()
    print("[S1] Clé publique de S2 récupérée depuis son certificat X.509 (cert_S2.pem).")
else:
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