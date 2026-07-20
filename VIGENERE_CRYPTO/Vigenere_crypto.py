"""
Script de Chiffrement / Déchiffrement de Vigenère
Projet : Travail en groupe - Cryptographie
Fichier à nommer : Vigenere_crypto.py
"""

import argparse
import sys


def chiffrement_vigenere(texte: str, cle: str) -> str:
    """
    Applique le chiffrement de Vigenère sur le texte donné.
    Gère la conservation de la casse (majuscules/minuscules) et conserve 
    les caractères non alphabétiques (espaces, chiffres, ponctuation).
    """
    resultat = []
    cle = cle.upper()
    idx_cle = 0
    
    for caractere in texte:
        if caractere.isalpha():
            # Détermination de la base ASCII selon la casse
            base = ord('A') if caractere.isupper() else ord('a')
            
            # Calcul du décalage induit par la lettre de la clé (A=0, B=1, ..., Z=25)
            decalage = ord(cle[idx_cle % len(cle)]) - ord('A')
            
            # Application de la formule : C = (P + K) mod 26
            nouveau_code = (ord(caractere) - base + decalage) % 26 + base
            resultat.append(chr(nouveau_code))
            
            idx_cle += 1
        else:
            # Conserve les espaces, chiffres et symboles sans avancer la clé
            resultat.append(caractere)
            
    return "".join(resultat)


def dechiffrement_vigenere(texte: str, cle: str) -> str:
    """
    Applique le déchiffrement de Vigenère sur le texte chiffré.
    """
    resultat = []
    cle = cle.upper()
    idx_cle = 0
    
    for caractere in texte:
        if caractere.isalpha():
            base = ord('A') if caractere.isupper() else ord('a')
            decalage = ord(cle[idx_cle % len(cle)]) - ord('A')
            
            # Application de la formule : P = (C - K) mod 26
            nouveau_code = (ord(caractere) - base - decalage) % 26 + base
            resultat.append(chr(nouveau_code))
            
            idx_cle += 1
        else:
            resultat.append(caractere)
            
    return "".join(resultat)


def main():
    # Configuration du gestionnaire d'arguments de la ligne de commande
    parser = argparse.ArgumentParser(
        description="Script de Chiffrement et Déchiffrement de Vigenère"
    )
    
    # Arguments obligatoires
    parser.add_argument(
        "-t", "--texte", 
        type=str, 
        required=True, 
        help="Texte à chiffrer ou à déchiffrer"
    )
    parser.add_argument(
        "-k", "--cle", 
        type=str, 
        required=True, 
        help="Clé de chiffrement (alphabétique)"
    )
    
    # Option pour activer le déchiffrement
    parser.add_argument(
        "-d", "--dechiffrer", 
        action="store_true", 
        help="Activer le mode déchiffrement (au lieu du chiffrement)"
    )

    # Récupération des arguments
    try:
        args = parser.parse_args()
    except Exception as e:
        print(f" Erreur lors de la saisie des arguments : {e}")
        sys.exit(1)

    # Vérifications des paramètres reçus
    if not args.cle.isalpha():
        print(" Erreur : La clé doit contenir uniquement des lettres de l'alphabet.")
        sys.exit(1)

    print("=" * 50)
    print("      RÉSULTAT DE L'OPÉRATION (VIGENÈRE)     ")
    print("=" * 50)

    if args.dechiffrer:
        texte_dechiffre = dechiffrement_vigenere(args.texte, args.cle)
        print(f"► Texte reçu (Chiffré)   : {args.texte}")
        print(f"► Clé utilisée            : {args.cle}")
        print(f"► Texte encodé (Déchiffré): {texte_dechiffre}")
    else:
        texte_chiffre = chiffrement_vigenere(args.texte, args.cle)
        print(f"► Texte reçu (Clair)     : {args.texte}")
        print(f"► Clé utilisée            : {args.cle}")
        print(f"► Texte encodé (Chiffré)  : {texte_chiffre}")

    print("=" * 50)


if __name__ == "__main__":
    main()