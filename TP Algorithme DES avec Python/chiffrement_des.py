#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
TP : Chiffrement et Déchiffrement DES en Python (Multi-modes)
- Génération aléatoire de la clé (8 octets)
- Chiffrement & Déchiffrement : ECB, CBC, CFB, OFB
- Gestion du Padding et des IVs
- Vérification des fichiers et des erreurs d'E/S
"""

import argparse
import os
import sys
from Crypto.Cipher import DES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad

# Constantes DES
TAILLE_CLE = 8  # 8 octets = 64 bits
NOM_FICHIER_CLE = "fichier_cle.txt"

MODES = {
    "ECB": DES.MODE_ECB,
    "CBC": DES.MODE_CBC,
    "CFB": DES.MODE_CFB,
    "OFB": DES.MODE_OFB
}


def generer_et_sauvegarder_cle(nom_fichier_cle: str) -> bytes:
    """Génère une clé aléatoire de 8 octets et la sauvegarde."""
    cle = get_random_bytes(TAILLE_CLE)
    
    # Vérification de la taille de la clé
    if len(cle) != TAILLE_CLE:
        raise ValueError(f"La clé doit faire exactement {TAILLE_CLE} octets.")

    # Gestion des erreurs d'écriture
    try:
        with open(nom_fichier_cle, "wb") as f:
            f.write(cle)
        print(f"[+] Clé de {TAILLE_CLE} octets enregistrée dans '{nom_fichier_cle}'.")
    except IOError as e:
        print(f"[!] Erreur d'écriture dans '{nom_fichier_cle}' : {e}")
        sys.exit(1)

    return cle


def chiffrer_fichier(cle: bytes, chemin_fichier_entree: str, mode_nom: str, mode_valeur: int):
    """Chiffre un fichier texte et génère le fichier .dat correspondant."""
    if len(cle) != TAILLE_CLE:
        raise ValueError(f"Taille de clé invalide ({len(cle)} octets).")

    nom_base = os.path.basename(chemin_fichier_entree).rsplit('.', 1)[0]
    fichier_chiffre = f"{mode_nom}_{nom_base}_chiffre.dat"

    # Lecture du fichier d'entrée
    try:
        with open(chemin_fichier_entree, "rb") as f:
            donnees_claires = f.read()
    except IOError as e:
        print(f"[!] Erreur de lecture de '{chemin_fichier_entree}' : {e}")
        return None

    # Application du padding (multiple de 8 octets)
    donnees_padded = pad(donnees_claires, DES.block_size)

    # Initialisation du chiffreur et gestion de l'IV
    if mode_nom == "ECB":
        cipher = DES.new(cle, mode_valeur)
        contenu_a_ecrire = cipher.encrypt(donnees_padded)
    else:
        # CBC, CFB, OFB nécessitent un IV
        iv = get_random_bytes(DES.block_size)
        cipher = DES.new(cle, mode_valeur, iv=iv)
        donnees_chiffrees = cipher.encrypt(donnees_padded)
        contenu_a_ecrire = iv + donnees_chiffrees  # IV préfixé au début du fichier

    # Écriture du fichier chiffré
    try:
        with open(fichier_chiffre, "wb") as f:
            f.write(contenu_a_ecrire)
        print(f"[+] Chiffrement {mode_nom} réussi -> '{fichier_chiffre}'")
    except IOError as e:
        print(f"[!] Erreur d'écriture de '{fichier_chiffre}' : {e}")
        return None

    return fichier_chiffre


def dechiffrer_fichier(cle: bytes, fichier_chiffre: str, mode_nom: str, mode_valeur: int, nom_fichier_orig: str):
    """Déchiffre le fichier .dat et réécrit le texte original dans un fichier .txt."""
    # Vérification que le fichier existe avant ouverture
    if not os.path.exists(fichier_chiffre):
        print(f"[!] Erreur : Le fichier '{fichier_chiffre}' n'existe pas.")
        return

    nom_base = os.path.basename(nom_fichier_orig).rsplit('.', 1)[0]
    fichier_dechiffre = f"{mode_nom}_{nom_base}_dechiffre.txt"

    # Lecture du fichier chiffré
    try:
        with open(fichier_chiffre, "rb") as f:
            contenu = f.read()
    except IOError as e:
        print(f"[!] Erreur de lecture de '{fichier_chiffre}' : {e}")
        return

    # Extraction IV & Déchiffrement
    try:
        if mode_nom == "ECB":
            cipher = DES.new(cle, mode_valeur)
            donnees_chiffrees = contenu
        else:
            if len(contenu) < DES.block_size:
                raise ValueError("Fichier trop court pour extraire l'IV.")
            iv = contenu[:DES.block_size]
            donnees_chiffrees = contenu[DES.block_size:]
            cipher = DES.new(cle, mode_valeur, iv=iv)

        donnees_padded = cipher.decrypt(donnees_chiffrees)
        donnees_claires = unpad(donnees_padded, DES.block_size)

    except Exception as e:
        print(f"[!] Erreur lors du déchiffrement {mode_nom} : {e}")
        return

    # Écriture du texte déchiffré
    try:
        with open(fichier_dechiffre, "wb") as f:
            f.write(donnees_claires)
        print(f"[+] Déchiffrement {mode_nom} réussi -> '{fichier_dechiffre}'")
    except IOError as e:
        print(f"[!] Erreur d'écriture de '{fichier_dechiffre}' : {e}")


def main():
    parser = argparse.ArgumentParser(description="Chiffrement/Déchiffrement DES multi-modes.")
    parser.add_argument("-file", required=True, help="Fichier texte à chiffrer")

    args = parser.parse_args()
    fichier_entree = args.file

    # Vérification de l'existence du fichier d'entrée
    if not os.path.exists(fichier_entree):
        print(f"[!] Erreur : Le fichier '{fichier_entree}' n'existe pas.")
        sys.exit(1)

    print("=" * 60)
    print("      DÉBUT DU PROCESSUS TP DES (ECB, CBC, CFB, OFB)      ")
    print("=" * 60)

    try:
        # 1. Génération de la clé
        cle = generer_et_sauvegarder_cle("fichier_cle.txt")

        # 2. Exécution pour les 4 modes
        for mode_nom, mode_valeur in MODES.items():
            print(f"\n--- Mode {mode_nom} ---")
            
            # Chiffrement
            fichier_chiffre = chiffrer_fichier(cle, fichier_entree, mode_nom, mode_valeur)
            
            # Déchiffrement
            if fichier_chiffre:
                dechiffrer_fichier(cle, fichier_chiffre, mode_nom, mode_valeur, fichier_entree)

        print("\n" + "=" * 60)
        print("[✔] TP Exécuté avec succès ! Tous les fichiers ont été générés.")
        print("=" * 60)

    except Exception as e:
        print(f"[!] Erreur générale : {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()