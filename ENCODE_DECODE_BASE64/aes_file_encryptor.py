import argparse
import os
import sys
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad


def encrypt_file(file_path: str, mode_name: str, key: bytes = None) -> None:
    """Chiffre un fichier avec AES selon le mode spécifié (ECB, CBC ou CFB)."""
    if not os.path.isfile(file_path):
        print(f"[-] Erreur : Le fichier '{file_path}' n'existe pas.", file=sys.stderr)
        sys.exit(1)

    # Si aucune clé n'est fournie, en générer une de 128 bits (16 octets)
    if not key:
        key = get_random_bytes(16)

    try:
        with open(file_path, "rb") as f:
            file_data = f.read()

        mode_name_upper = mode_name.upper()
        iv = None

        # 1. Configuration du Cipher selon le mode choisi
        if mode_name_upper == "ECB":
            # Le mode ECB nécessite un rembourrage (padding)
            padded_data = pad(file_data, AES.block_size)
            cipher = AES.new(key, AES.MODE_ECB)
            ciphertext = cipher.encrypt(padded_data)

        elif mode_name_upper == "CBC":
            # Le mode CBC nécessite un padding et un IV
            padded_data = pad(file_data, AES.block_size)
            cipher = AES.new(key, AES.MODE_CBC)
            iv = cipher.iv  # IV généré automatiquement
            ciphertext = cipher.encrypt(padded_data)

        elif mode_name_upper == "CFB":
            # Le mode CFB fonctionne comme un chiffrement par flux (pas de padding requis)
            cipher = AES.new(key, AES.MODE_CFB)
            iv = cipher.iv  # IV généré automatiquement
            ciphertext = cipher.encrypt(file_data)

        else:
            print(f"[-] Mode non supporté : {mode_name}", file=sys.stderr)
            sys.exit(1)

        # 2. Écriture du fichier chiffré (.enc)
        output_file = f"{file_path}.enc"
        with open(output_file, "wb") as f:
            # En modes CBC/CFB, on stocke l'IV au tout début du fichier chiffré (16 octets)
            if iv:
                f.write(iv)
            f.write(ciphertext)

        # 3. Résumé de l'opération
        print("=" * 60)
        print("            CHIFFREMENT AES RÉUSSI             ")
        print("=" * 60)
        print(f"[+] Fichier source : {file_path}")
        print(f"[+] Mode utilisé   : AES-{mode_name_upper}")
        print(f"[+] Fichier chiffré: {output_file}")
        print(f"[+] Clé (Hex)      : {key.hex()}")
        if iv:
            print(f"[+] IV (Hex)       : {iv.hex()}")
        print("=" * 60)
        print("-> Conservez précieusement la clé pour le déchiffrement !")

    except Exception as e:
        print(f"[-] Erreur lors du chiffrement : {e}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Outil de chiffrement de fichiers avec AES (ECB, CBC, CFB)."
    )
    parser.add_argument(
        "-f", "--file",
        required=True,
        metavar="<chemin>",
        help="Chemin du fichier à chiffrer"
    )
    parser.add_argument(
        "-m", "--mode",
        choices=["ECB", "CBC", "CFB", "ecb", "cbc", "cfb"],
        default="CBC",
        help="Mode de chiffrement AES (défaut : CBC)"
    )
    parser.add_argument(
        "-k", "--key",
        metavar="<hex_key>",
        help="Clé AES en hexadécimal (16, 24 ou 32 octets). Si non fournie, elle sera générée."
    )

    args = parser.parse_args()

    key_bytes = None
    if args.key:
        try:
            key_bytes = bytes.fromhex(args.key)
            if len(key_bytes) not in (16, 24, 32):
                raise ValueError("La clé doit faire 16, 24 ou 32 octets (32, 48 ou 64 caractères hex).")
        except ValueError as e:
            print(f"[-] Erreur sur la clé : {e}", file=sys.stderr)
            sys.exit(1)

    encrypt_file(args.file, args.mode, key_bytes)


if __name__ == "__main__":
    main()