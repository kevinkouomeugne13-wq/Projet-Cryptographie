#!/usr/bin/env python3
"""
Script de calcul de hachage (MD5, SHA-1, SHA-256, SHA-3-256)

Usage:
    python3 hachage.py "une phrase à hacher"
    python3 hachage.py --file chemin/vers/fichier

Le script affiche pour chaque fonction de hachage :
    - la valeur du hachage en hexadécimal
    - la longueur du digest en caractères hexadécimaux
    - la longueur du digest en bits
"""

import sys
import hashlib
import argparse


def calculer_hachages(donnees: bytes) -> dict:
    """Calcule les hachages MD5, SHA-1, SHA-256 et SHA-3-256 pour les données fournies."""
    algorithmes = {
        "MD5": hashlib.md5,
        "SHA-1": hashlib.sha1,
        "SHA-256": hashlib.sha256,
        "SHA-3-256": hashlib.sha3_256,
    }

    resultats = {}
    for nom, fonction in algorithmes.items():
        empreinte = fonction(donnees)
        hex_digest = empreinte.hexdigest()
        resultats[nom] = {
            "hex": hex_digest,
            "longueur_hex": len(hex_digest),
            "longueur_bits": len(hex_digest) * 4,  # 1 caractère hex = 4 bits
        }
    return resultats


def afficher_resultats(resultats: dict) -> None:
    """Affiche les résultats de hachage de façon lisible."""
    for nom, info in resultats.items():
        print(
            f"Hachage {nom} (hex): {info['hex']} "
            f"(Longueur hex: {info['longueur_hex']} caractères, "
            f"Longueur binaire: {info['longueur_bits']} bits)"
        )


def lire_fichier(chemin: str) -> bytes:
    """Lit un fichier en mode binaire et retourne son contenu."""
    try:
        with open(chemin, "rb") as f:
            return f.read()
    except FileNotFoundError:
        print(f"Erreur : le fichier '{chemin}' est introuvable.")
        sys.exit(1)
    except OSError as erreur:
        print(f"Erreur lors de la lecture du fichier '{chemin}' : {erreur}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Calcule les hachages MD5, SHA-1, SHA-256 et SHA-3-256 "
        "d'une phrase ou d'un fichier."
    )
    groupe = parser.add_mutually_exclusive_group(required=True)
    groupe.add_argument("phrase", nargs="?", help="Phrase à hacher")
    groupe.add_argument(
        "-f", "--file", dest="fichier", help="Chemin du fichier à hacher"
    )

    args = parser.parse_args()

    if args.fichier:
        donnees = lire_fichier(args.fichier)
        print(f"Fichier : {args.fichier}\n")
    else:
        donnees = args.phrase.encode("utf-8")
        print(f"Phrase : {args.phrase}\n")

    resultats = calculer_hachages(donnees)
    afficher_resultats(resultats)


if __name__ == "__main__":
    main()