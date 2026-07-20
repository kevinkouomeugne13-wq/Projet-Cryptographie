import argparse
import base64
import sys
import urllib.parse

def process_base64(data: str, decode: bool = False) -> str:
    """Gère l'encodage et le décodage Base64."""
    if decode:
        bytes_string = base64.b64decode(data)
        return bytes_string.decode("utf-8")
    else:
        text_bytes = data.encode("utf-8")
        return base64.b64encode(text_bytes).decode("utf-8")

def process_url(data: str, decode: bool = False) -> str:
    """Gère l'encodage et le décodage URL (Percent-Encoding)."""
    if decode:
        return urllib.parse.unquote(data)
    else:
        # safe="" garantit que même les caractères '/', ':', '?' etc. sont encodés
        return urllib.parse.quote(data, safe="")

def main():
    parser = argparse.ArgumentParser(
        description="Outil CLI pour l'encodage / décodage (Base64 & URL)."
    )

    # Choix du type d'encodage
    parser.add_argument(
        "-t", "--type",
        choices=["base64", "url"],
        default="base64",
        help="Type d'encodage à utiliser (défaut: base64)"
    )

    # Groupe mutuellement exclusif pour l'action (-encode ou -decode)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-encode", metavar="<data>", help="Texte clair à encoder")
    group.add_argument("-decode", metavar="<data>", help="Chaîne encodée à décoder")

    args = parser.parse_args()

    try:
        if args.type == "base64":
            if args.encode:
                res = process_base64(args.encode, decode=False)
            else:
                res = process_base64(args.decode, decode=True)
        elif args.type == "url":
            if args.encode:
                res = process_url(args.encode, decode=False)
            else:
                res = process_url(args.decode, decode=True)

        print(f"\n[+] Résultat ({args.type}) :\n{res}")

    except Exception as e:
        print(f"[-] Erreur lors du traitement : {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()