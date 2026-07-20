import base64
import sys

# Cette fonction convertit une chaîne base64 en texte lisible
def base64_decoder(myString_base64):

    # Base64 en texte
    bytes_string = base64.b64decode(myString_base64)
    text = bytes_string.decode("utf-8")
    return text

if __name__ == "__main__":

    # Vérifier si un paramètre est passé
    if len(sys.argv) != 2:
        print("\nVeuillez fournir une chaîne en Base64 !!!")
        exit(1)
    else:
        # Prendre le premier argument comme chaîne Base64
        string = sys.argv[1]
        decoded_text = base64_decoder(string)
        print("\nLe texte décodé est :", decoded_text)