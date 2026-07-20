import argparse
import os
import sys

def decrypt_caesar(cipher_text: str, shift: int) -> str:
    """
    Déchiffre un texte chiffré par le chiffrement de César avec un décalage donné.
    Conserve les majuscules, minuscules et caractères spéciaux.
    """
    decrypted_text = []
    # Normaliser le décalage entre 0 et 25
    shift = shift % 26

    for char in cipher_text:
        if char.isalpha():
            # Déterminer la base ASCII ('A' ou 'a')
            start = ord('A') if char.isupper() else ord('a')
            # Soustraction du décalage pour revenir en arrière
            new_char = chr(start + (ord(char) - start - shift) % 26)
            decrypted_text.append(new_char)
        else:
            # Conserver inchangés les espaces, chiffres et ponctuation
            decrypted_text.append(char)

    return "".join(decrypted_text)


def brute_force_caesar(cipher_text: str):
    """
    Affiche toutes les 25 combinaisons possibles de déchiffrement.
    """
    print("\n" + "=" * 60)
    print("      ATTAQUE PAR FORCE BRUTE (TOUS LES DÉCALAGES)      ")
    print("=" * 60)
    for shift in range(1, 26):
        decrypted = decrypt_caesar(cipher_text, shift)
        print(f"[Décalage {shift:2d}] : {decrypted}")
    print("=" * 60 + "\n")


def parse_arguments():
    """
    Configure et analyse les arguments en ligne de commande.
    """
    parser = argparse.ArgumentParser(
        description="Outil de déchiffrement de César (Texte ou Fichier)."
    )

    # Entrée soit par texte (-t/--text), soit par fichier (-f/--file)
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument("-t", "--text", type=str, help="Texte chiffré à déchiffrer")
    input_group.add_argument("-f", "--file", type=str, help="Fichier contenant le texte chiffré")

    # Option de décalage ou force brute
    mode_group = parser.add_mutually_exclusive_group(required=True)
    mode_group.add_argument("-s", "--shift", type=int, help="Valeur du décalage (nombre entier)")
    mode_group.add_argument("-b", "--brute-force", action="store_true", help="Tester automatiquement les 25 décalages possibles")

    return parser.parse_args()


def main():
    args = parse_arguments()
    cipher_text = ""

    # 1. Lecture de l'entrée (Texte ou Fichier)
    if args.text:
        cipher_text = args.text
    elif args.file:
        if not os.path.isfile(args.file):
            print(f"[-] Erreur : Le fichier '{args.file}' n'existe pas.", file=sys.stderr)
            sys.exit(1)
        try:
            with open(args.file, "r", encoding="utf-8") as f:
                cipher_text = f.read()
        except Exception as e:
            print(f"[-] Erreur lors de la lecture du fichier : {e}", file=sys.stderr)
            sys.exit(1)

    # 2. Déchiffrement avec décalage connu ou par Force Brute
    if args.brute_force:
        print(f"\n[+] Texte chiffré reçu : {cipher_text.strip()}")
        brute_force_caesar(cipher_text)
    else:
        decrypted_text = decrypt_caesar(cipher_text, args.shift)
        print("=" * 50)
        print("        RÉSULTAT DU DÉCHIFFREMENT DE CÉSAR       ")
        print("=" * 50)
        print(f"[+] Décalage appliqué : {args.shift}")
        print(f"[+] Texte chiffré     : {cipher_text.strip()}")
        print("-" * 50)
        print(f"[+] Texte déchiffré   : {decrypted_text.strip()}")
        print("=" * 50)


if __name__ == "__main__":
    main()