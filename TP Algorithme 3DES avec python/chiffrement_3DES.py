from Crypto.Cipher import DES3
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad
import argparse
import os

def afficher_taille(fichier):
    """Affiche la taille d'un fichier en octets."""
    if os.path.exists(fichier):
        taille = os.path.getsize(fichier)
        print(f"[TAILLE] {fichier} : {taille} octets")
    else:
        print(f"Le fichier {fichier} n'existe pas.")
# -----------------------------
# Génération de la clé 3DES
# -----------------------------
def generate_key():
    while True:
        key = DES3.adjust_key_parity(get_random_bytes(24))
        try:
            DES3.new(key, DES3.MODE_ECB)
            return key
        except ValueError:
            pass

# -----------------------------
# Sauvegarder la clé
# -----------------------------
def save_key(key):
    with open("key.txt", "wb") as f:
        f.write(key)

# -----------------------------
# Charger la clé
# -----------------------------
def load_key():
    with open("key.txt", "rb") as f:
        return f.read()

# -----------------------------
# Chiffrement
# -----------------------------
def encrypt_file(filename, key, mode_name):

    with open(filename, "rb") as f:
        data = f.read()

    iv = None

    if mode_name == "ECB":
        cipher = DES3.new(key, DES3.MODE_ECB)

    elif mode_name == "CBC":
        iv = get_random_bytes(8)
        cipher = DES3.new(key, DES3.MODE_CBC, iv)

    elif mode_name == "CFB":
        iv = get_random_bytes(8)
        cipher = DES3.new(key, DES3.MODE_CFB, iv)

    elif mode_name == "OFB":
        iv = get_random_bytes(8)
        cipher = DES3.new(key, DES3.MODE_OFB, iv)

    if mode_name in ["ECB", "CBC"]:
        ciphertext = cipher.encrypt(pad(data, DES3.block_size))
    else:
        ciphertext = cipher.encrypt(data)

    outfile = f"{mode_name}_{os.path.basename(filename)}_chiffre.dat"

    with open(outfile, "wb") as f:
        if iv:
            f.write(iv)
        f.write(ciphertext)

 #   print(f"[+] {outfile} créé.")

    print(f"[+] {outfile} créé.")
    afficher_taille(outfile)

# -----------------------------
# Déchiffrement
# -----------------------------
def decrypt_file(filename, key, mode_name):

    with open(filename, "rb") as f:

        if mode_name == "ECB":
            ciphertext = f.read()
            cipher = DES3.new(key, DES3.MODE_ECB)

        else:
            iv = f.read(8)
            ciphertext = f.read()

            if mode_name == "CBC":
                cipher = DES3.new(key, DES3.MODE_CBC, iv)

            elif mode_name == "CFB":
                cipher = DES3.new(key, DES3.MODE_CFB, iv)

            elif mode_name == "OFB":
                cipher = DES3.new(key, DES3.MODE_OFB, iv)

    plaintext = cipher.decrypt(ciphertext)

    if mode_name in ["ECB", "CBC"]:
        plaintext = unpad(plaintext, DES3.block_size)

    outfile = filename.replace("chiffre.dat", "dechiffre.txt")

    with open(outfile, "wb") as f:
        f.write(plaintext)

 #   print(f"[+] {outfile} créé.")

    print(f"[+] {outfile} créé.")
    afficher_taille(outfile)

# -----------------------------
# Programme principal
# -----------------------------
def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("-file", required=True,
                        help="Fichier texte à chiffrer")

    args = parser.parse_args()

    if not os.path.exists(args.file):
        print("Le fichier n'existe pas.")
        return

    key = generate_key()

    save_key(key)

    print("[+] Clé générée dans key.txt")

    # Taille de la clé et du fichier

    afficher_taille("key.txt")
    afficher_taille(args.file)

    modes = ["ECB", "CBC", "CFB", "OFB"]

    for mode in modes:
        encrypt_file(args.file, key, mode)

    for mode in modes:
        decrypt_file(
            f"{mode}_{os.path.basename(args.file)}_chiffre.dat",
            key,
            mode
        )

    print("\nFin du traitement.")

if __name__ == "__main__":
    main()