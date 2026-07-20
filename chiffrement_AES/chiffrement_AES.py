from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad
import argparse
import os

# =====================================
# Génération de la clé AES-256
# =====================================

def generate_key():
    return get_random_bytes(32)   # 32 octets = AES-256


# =====================================
# Sauvegarder la clé
# =====================================

def save_key(key):
    with open("key.txt", "wb") as f:
        f.write(key)


# =====================================
# Charger la clé
# =====================================

def load_key():
    with open("key.txt", "rb") as f:
        return f.read()


# =====================================
# Afficher la taille d'un fichier
# =====================================

def afficher_taille(fichier):

    if os.path.exists(fichier):

        taille = os.path.getsize(fichier)

        print(f"[TAILLE] {fichier} : {taille} octets")


# =====================================
# Chiffrement
# =====================================

def encrypt_file(filename, key, mode_name):

    with open(filename, "rb") as f:
        data = f.read()

    iv = None

    if mode_name == "ECB":
        cipher = AES.new(key, AES.MODE_ECB)

    elif mode_name == "CBC":
        iv = get_random_bytes(16)
        cipher = AES.new(key, AES.MODE_CBC, iv)

    elif mode_name == "CFB":
        iv = get_random_bytes(16)
        cipher = AES.new(key, AES.MODE_CFB, iv)

    elif mode_name == "OFB":
        iv = get_random_bytes(16)
        cipher = AES.new(key, AES.MODE_OFB, iv)

    if mode_name in ["ECB", "CBC"]:
        ciphertext = cipher.encrypt(pad(data, AES.block_size))
    else:
        ciphertext = cipher.encrypt(data)

    outfile = f"{mode_name}_{os.path.basename(filename)}_chiffre.dat"

    with open(outfile, "wb") as f:

        if iv:
            f.write(iv)

        f.write(ciphertext)

    print(f"[+] {outfile} créé.")

    afficher_taille(outfile)


# =====================================
# Déchiffrement
# =====================================

def decrypt_file(filename, key, mode_name):

    with open(filename, "rb") as f:

        if mode_name == "ECB":

            ciphertext = f.read()

            cipher = AES.new(key, AES.MODE_ECB)

        else:

            iv = f.read(16)

            ciphertext = f.read()

            if mode_name == "CBC":
                cipher = AES.new(key, AES.MODE_CBC, iv)

            elif mode_name == "CFB":
                cipher = AES.new(key, AES.MODE_CFB, iv)

            elif mode_name == "OFB":
                cipher = AES.new(key, AES.MODE_OFB, iv)

    plaintext = cipher.decrypt(ciphertext)

    if mode_name in ["ECB", "CBC"]:
        plaintext = unpad(plaintext, AES.block_size)

    outfile = filename.replace("chiffre.dat", "dechiffre.txt")

    with open(outfile, "wb") as f:
        f.write(plaintext)

    print(f"[+] {outfile} créé.")

    afficher_taille(outfile)


# =====================================
# Programme principal
# =====================================

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "-file",
        required=True,
        help="Fichier texte à chiffrer"
    )

    args = parser.parse_args()

    if not os.path.exists(args.file):

        print("Le fichier n'existe pas.")

        return

    key = generate_key()

    save_key(key)

    print("[+] Clé AES générée.")

    afficher_taille("key.txt")

    afficher_taille(args.file)

    modes = ["ECB", "CBC", "CFB", "OFB"]

    print("\n===== CHIFFREMENT =====\n")

    for mode in modes:

        encrypt_file(args.file, key, mode)

    print("\n===== DECHIFFREMENT =====\n")

    for mode in modes:

        decrypt_file(
            f"{mode}_{os.path.basename(args.file)}_chiffre.dat",
            key,
            mode
        )

    print("\nTraitement terminé.")


if __name__ == "__main__":

    main()