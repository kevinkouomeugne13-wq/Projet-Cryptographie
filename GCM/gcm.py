from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
import argparse
import os


def generate_key():
    return get_random_bytes(32)


def save_key(key):
    with open("key.txt", "wb") as f:
        f.write(key)


def afficher_taille(fichier):
    print(f"{fichier} : {os.path.getsize(fichier)} octets")


def encrypt_file(filename, key):

    with open(filename, "rb") as f:
        data = f.read()

    cipher = AES.new(key, AES.MODE_GCM)

    ciphertext, tag = cipher.encrypt_and_digest(data)

    outfile = "GCM_" + os.path.basename(filename) + "_chiffre.dat"

    with open(outfile, "wb") as f:
        f.write(cipher.nonce)
        f.write(tag)
        f.write(ciphertext)

    print("[+] Chiffrement terminé")
    afficher_taille(outfile)


def decrypt_file(filename, key):

    with open(filename, "rb") as f:

        nonce = f.read(16)
        tag = f.read(16)
        ciphertext = f.read()

    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)

    plaintext = cipher.decrypt_and_verify(ciphertext, tag)

    outfile = filename.replace("chiffre.dat", "dechiffre.txt")

    with open(outfile, "wb") as f:
        f.write(plaintext)

    print("[+] Déchiffrement terminé")
    afficher_taille(outfile)


parser = argparse.ArgumentParser()

parser.add_argument("-file", required=True)

args = parser.parse_args()

key = generate_key()

save_key(key)

encrypt_file(args.file, key)

decrypt_file(
    "GCM_" + os.path.basename(args.file) + "_chiffre.dat",
    key
)