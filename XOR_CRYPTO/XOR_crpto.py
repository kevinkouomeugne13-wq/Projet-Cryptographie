"""
Script de Chiffrement / Déchiffrement XOR
Projet : Travail en groupe - Cryptographie
Fichier à nommer : XOR_crpto.py
"""

import argparse
import sys


def chiffrement_xor(texte: str, cle: str) -> str:
    """
    Applique le chiffrement / déchiffrement XOR entre le texte et la clé.
    
    :param texte: La chaîne de caractères à chiffrer ou déchiffrer.
    :param cle: La clé secrète.
    :return: Le texte transformé sous forme d'une chaîne hexadécimale (pour éviter les caractères non imprimables).
    """
    resultat = []
    longueur_cle = len(cle)
    
    for i, caractere in enumerate(texte):
        # Opération XOR entre le code ASCII du caractère et celui de la clé
        caractere_cle = cle[i % longueur_cle]
        code_xor = ord(caractere) ^ ord(caractere_cle)
        resultat.append(code_xor)
    
    # Conversion du résultat en format hexadécimal lisible
    return bytes(resultat).hex()


def dechiffrement_xor(texte_hex: str, cle: str) -> str:
    """
    Déchiffre un texte encodé en hexadécimal à l'aide de la clé XOR.
    
    :param texte_hex: Le texte chiffré au format hexadécimal.
    :param cle: La clé secrète.
    :return: Le texte clair d'origine.
    """
    # Conversion de l'hexadécimal vers les octets d'origine
    octets = bytes.fromhex(texte_hex)
    resultat = []
    longueur_cle = len(cle)
    
    for i, octet in enumerate(octets):
        caractere_cle = cle[i % longueur_cle]
        code_xor = octet ^ ord(caractere_cle)
        resultat.append(chr(code_xor))
    
    return "".join(resultat)


def main():
    # Configuration du gestionnaire d'arguments de la ligne de commande
    parser = argparse.ArgumentParser(
        description="Script de Chiffrement et Déchiffrement XOR"
    )
    
    # Arguments obligatoires
    parser.add_argument(
        "-t", "--texte", 
        type=str, 
        required=True, 
        help="Texte à chiffrer ou texte hexadécimal à déchiffrer"
    )
    parser.add_argument(
        "-k", "--cle", 
        type=str, 
        required=True, 
        help="Clé de chiffrement"
    )
    
    # Option pour choisir l'action (chiffrer par défaut)
    parser.add_argument(
        "-d", "--dechiffrer", 
        action="store_true", 
        help="Activer le mode déchiffrement (au lieu du chiffrement)"
    )

    # Validation et récupération des arguments
    try:
        args = parser.parse_args()
    except Exception as e:
        print(f" Erreur lors de la saisie des arguments : {e}")
        sys.exit(1)

    # Vérification que la clé n'est pas vide
    if not args.cle:
        print(" Erreur : La clé ne peut pas être vide.")
        sys.exit(1)

    print("=" * 50)
    print("        RÉSULTAT DE L'OPÉRATION (XOR)        ")
    print("=" * 50)

    if args.dechiffrer:
        try:
            texte_dechiffre = dechiffrement_xor(args.texte, args.cle)
            print(f"► Texte chiffré reçu (Hex) : {args.texte}")
            print(f"► Clé utilisée            : {args.cle}")
            print(f"► Texte déchiffré          : {texte_dechiffre}")
        except ValueError:
            print(" Erreur : Le texte fourni n'est pas un format hexadécimal valide.")
            sys.exit(1)
    else:
        texte_encode = chiffrement_xor(args.texte, args.cle)
        print(f"► Texte reçu (Clair)     : {args.texte}")
        print(f"► Clé utilisée            : {args.cle}")
        print(f"► Texte encodé (Hex)      : {texte_encode}")

    print("=" * 50)


if __name__ == "__main__":
    main()