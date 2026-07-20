import argparse
import os
import sys
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

def decrypt_file(file_path: str, mode_name: str, key: bytes) -> None:
    """Déchiffre un fichier chiffré avec AES en fonction du mode (ECB, CBC, CFB)."""
    if not os.path.isfile(file_path):
        print(f"[-] Erreur : Le fichier '{file_path}' n'existe pas.", file=sys.stderr)
        sys.exit(1)

    try:
        with open(file_path, "rb") as f:
            file_data = f.read()

        mode_name_upper = mode_name.upper()

        # Détermination du fichier de sortie
        if file_path.endswith(".enc"):
            output_file = file_path[:-4] + ".dec"
        else:
            output_file = file_path + ".dec"

        if mode_name_upper == "ECB":
            cipher = AES.new(key, AES.MODE_ECB)
            decrypted_padded = cipher.decrypt(file_data)
            decrypted_data = unpad(decrypted_padded, AES.block_size)

        elif mode_name_upper in ("CBC", "CFB"):
            # En modes CBC et CFB, les 16 premiers octets correspondent au IV
            if len(file_data) < 16:
                print("[-] Fichier corrompu ou trop court pour contenir un IV.", file=sys.stderr)
                sys.exit(1)

            iv = file_data[:16]
            ciphertext = file_data[16:]

            if mode_name_upper == "CBC":
                cipher = AES.new(key, AES.MODE_CBC, iv=iv)
                decrypted_padded = cipher.decrypt(ciphertext)
                decrypted_data = unpad(decrypted_padded, AES.block_size)
            else:  # CFB
                cipher = AES.new(key, AES.MODE_CFB, iv=iv)
                decrypted_data = cipher.decrypt(ciphertext)

        else:
            print(f"[-] Mode non supporté : {mode_name}", file=sys.stderr)
            sys.exit(1)

        with open(output_file, "wb") as f:
            f.write(decrypted_data)

        print("=" * 60)
        print("           DÉCHIFFREMENT AES RÉUSSI            ")
        print("=" * 60)
        print(f"[+] Fichier chiffré : {file_path}")
        print(f"[+] Mode utilisé    : AES-{mode_name_upper}")
        print(f"[+] Fichier restauré: {output_file}")
        print("=" * 60)

    except Exception as e:
        print(f"[-] Erreur de déchiffrement (Clé incorrecte ou fichier altéré) : {e}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Outil de déchiffrement de fichiers AES (ECB, CBC, CFB)."
    )
    parser.add_argument(
        "-f", "--file",
        required=True,
        metavar="<chemin>",
        help="Chemin du fichier .enc à déchiffrer"
    )
    parser.add_argument(
        "-m", "--mode",
        choices=["ECB", "CBC", "CFB", "ecb", "cbc", "cfb"],
        default="CBC",
        help="Mode de chiffrement AES (défaut : CBC)"
    )
    parser.add_argument(
        "-k", "--key",
        required=True,
        metavar="<hex_key>",
        help="Clé AES au format Hexadécimal"
    )

    args = parser.parse_args()

    try:
        key_bytes = bytes.fromhex(args.key)
    except ValueError:
        print("[-] Erreur : La clé hexadécimale est invalide.", file=sys.stderr)
        sys.exit(1)

    decrypt_file(args.file, args.mode, key_bytes)


if __name__ == "__main__":
    main()