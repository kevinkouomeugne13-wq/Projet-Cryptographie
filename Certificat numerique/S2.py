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

def afficher_details_certificat(cert, nom_entite):
    """Affiche de manière lisible les informations d'un certificat X.509."""
    print("=" * 65)
    print(f"       INFORMATIONS DU CERTIFICAT X.509 REÇU ({nom_entite})       ")
    print("=" * 65)
    print(f"[+] Numéro de série       : {hex(cert.serial_number)}")
    print(f"[+] Version                : X.509 v{cert.version.value + 1}")
    print(f"[+] Algorithme de signature: {cert.signature_hash_algorithm.name}")
    
    print("\n--- [Sujet / Émetteur] ---")
    for attribute in cert.subject:
        print(f"  • {attribute.oid._name:<22} : {attribute.value}")

    print("\n--- [Période de Validité] ---")
    print(f"  • Valide à partir du     : {cert.not_valid_before_utc}")
    print(f"  • Valide jusqu'au        : {cert.not_valid_after_utc}")
    print("=" * 65 + "\n")

# --- Initialisation & Nettoyage ---
os.makedirs("shared", exist_ok=True)
for f in ["public_key_S2.pem", "cert_S2.pem"]:
    path = os.path.join("shared", f)
    if os.path.exists(path):
        os.remove(path)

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

# -----------------------------------------------------------------------------
# --- CRÉATION & PUBLICATION DU CERTIFICAT X.509 POUR S2 ---
# -----------------------------------------------------------------------------
subject_S2 = issuer_S2 = x509.Name([
    x509.NameAttribute(NameOID.COUNTRY_NAME, "FR"),
    x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "Ile-de-France"),
    x509.NameAttribute(NameOID.LOCALITY_NAME, "Paris"),
    x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Serveur2_Corp"),
    x509.NameAttribute(NameOID.COMMON_NAME, "S2.local"),
])

cert_S2 = x509.CertificateBuilder()\
    .subject_name(subject_S2)\
    .issuer_name(issuer_S2)\
    .public_key(public_key_S2)\
    .serial_number(x509.random_serial_number())\
    .not_valid_before(datetime.datetime.now(datetime.timezone.utc))\
    .not_valid_after(datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=30))\
    .sign(private_key_S2, hashes.SHA256())

# Publication du certificat S2 dans shared/
cert_path_S2 = os.path.join("shared", "cert_S2.pem")
with open(cert_path_S2, "wb") as f:
    f.write(cert_S2.public_bytes(serialization.Encoding.PEM))

print("\n📜 Certificat X.509 (S2) généré et publié dans shared/cert_S2.pem")
afficher_taille_fichier(cert_path_S2)

# Sauvegarde de secours de la clé publique brute S2
with open("shared/public_key_S2.pem", "wb") as f:
    f.write(public_key_S2.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ))
afficher_taille_fichier("shared/public_key_S2.pem")

# -----------------------------------------------------------------------------
# 2. Lecture du Certificat / Clé Publique de S1 & Envoi du premier message
# -----------------------------------------------------------------------------
print("\n[S2] En attente du certificat X.509 de S1...")
while not os.path.exists("shared/cert_S1.pem") and not os.path.exists("shared/public_key_S1.pem"):
    time.sleep(1)

# Priorité : Lecture du certificat X.509 de S1
if os.path.exists("shared/cert_S1.pem"):
    with open("shared/cert_S1.pem", "rb") as f:
        cert_S1 = x509.load_pem_x509_certificate(f.read())
    
    # Affichage des informations au format X.509
    afficher_details_certificat(cert_S1, "S1")
    
    # Extraction de la clé publique depuis le certificat X.509
    public_key_S1 = cert_S1.public_key()
else:
    # Mode de secours avec la clé publique brute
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

# -----------------------------------------------------------------------------
# 3. Attente et déchiffrement de la réponse de S1
# -----------------------------------------------------------------------------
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