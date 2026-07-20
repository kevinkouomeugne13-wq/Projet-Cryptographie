import argparse
import os
import sys

def caesar_cipher(text: str, shift: int) -> str:
    """
    Chiffre une chaîne de caractères selon le chiffrement de César.
    Conserve les majuscules, minuscules, espaces et caractères spéciaux.
    """
    encrypted_text = []
    # Normaliser le décalage entre 0 et 25
    shift = shift % 26

    for char in text:
        if char.isalpha():
            # Déterminer la base ASCII ('A' ou 'a')
            start = ord('A') if char.isupper() else ord('a')
            # Calcul de la nouvelle position avec décalage circulaire
            new_char = chr(start + (ord(char) - start + shift) % 26)
            encrypted_text.append(new_char)
        else:
            # Conserver inchangés les chiffres, espaces et ponctuation
            encrypted_text.append(char)

    return "".join(encrypted_text)


def parse_arguments():
    """
    Configure et analyse les arguments passés en ligne de commande.
    """
    parser = argparse.ArgumentParser(
        description="Outil de chiffrement de César (Texte ou Fichier)."
    )

    # Le décalage est obligatoire
    parser.add_argument(
        "-s", "--shift",
        type=int,
        required=True,
        help="Valeur du décalage (nombre entier)"
    )

    # Entrée soit par texte (-t/--text), soit par fichier (-f/--file)
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        "-t", "--text",
        type=str,
        help="Texte brut à chiffrer"
    )
    input_group.add_argument(
        "-f", "--file",
        type=str,
        help="Chemin du fichier texte à chiffrer"
    )

    return parser.parse_args()


def main():
    args = parse_arguments()

    original_text = ""

    # 1. Traitement selon la source de données (texte direct ou fichier)
    if args.text:
        original_text = args.text
    elif args.file:
        file_path = args.file
        if not os.path.isfile(file_path):
            print(f"[-] Erreur : Le fichier '{file_path}' n'existe pas.", file=sys.stderr)
            sys.exit(1)
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                original_text = f.read()
        except Exception as e:
            print(f"[-] Erreur lors de la lecture du fichier : {e}", file=sys.stderr)
            sys.exit(1)

    # 2. Chiffrement
    encrypted_text = caesar_cipher(original_text, args.shift)

    # 3. Affichage clair et lisible du résultat
    print("=" * 50)
    print("         RÉSULTAT DU CHIFFREMENT DE CÉSAR        ")
    print("=" * 50)
    print(f"[+] Décalage appliqué : {args.shift}")
    print(f"[+] Texte reçu        : {original_text.strip()}")
    print("-" * 50)
    print(f"[+] Texte chiffré     : {encrypted_text.strip()}")
    print("=" * 50)


if __name__ == "__main__":
    main()