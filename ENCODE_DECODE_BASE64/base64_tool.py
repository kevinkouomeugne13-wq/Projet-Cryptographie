import argparse
import base64
import sys

def encode_base64(data: str) -> str:
    """Encode une chaîne de texte en Base64."""
    text_bytes = data.encode("utf-8")
    base64_bytes = base64.b64encode(text_bytes)
    return base64_bytes.decode("utf-8")

def decode_base64(base64_data: str) -> str:
    """Décode une chaîne Base64 en texte lisible."""
    try:
        bytes_string = base64.b64decode(base64_data)
        return bytes_string.decode("utf-8")
    except Exception as e:
        print(f"[-] Erreur lors du décodage Base64 : {e}", file=sys.stderr)
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(
        description="Outil CLI pour encoder ou décoder des données en Base64."
    )

    # Groupe d'arguments mutuellement exclusifs : soit -encode, soit -decode
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-encode", metavar="<data>", help="Texte clair à encoder en Base64")
    group.add_argument("-decode", metavar="<base64Data>", help="Chaîne Base64 à décoder")

    args = parser.parse_args()

    if args.encode:
        result = encode_base64(args.encode)
        print(f"\n[+] Texte encodé en Base64 :\n{result}")
    elif args.decode:
        result = decode_base64(args.decode)
        print(f"\n[+] Texte décodé :\n{result}")

if __name__ == "__main__":
    main()