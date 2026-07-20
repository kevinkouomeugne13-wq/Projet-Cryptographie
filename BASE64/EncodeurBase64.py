import base64
import sys

# Cette fonction convertit un texte lisible en chaîne base64
def base64_encoder(myString_text):

    # Texte en Base64
    bytes_string = myString_text.encode("utf-8")
    base64_bytes = base64.b64encode(bytes_string)
    base64_text = base64_bytes.decode("utf-8")
    return base64_text

if __name__ == "__main__":

    # Vérifier si un paramètre est passé
    if len(sys.argv) != 2:
        print("\nVeuillez fournir un texte à encoder !!!")
        exit(1)
    else:
        # Prendre le premier argument comme texte à encoder
        string = sys.argv[1]
        encoded_text = base64_encoder(string)
        print("\nLe texte encodé est :", encoded_text)