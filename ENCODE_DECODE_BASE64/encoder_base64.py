import base64
import sys

# Cette fonction convertit un texte lisible en chaîne Base64
def base64_encoder(my_text):

    # Conversion du texte (str) en octets (bytes)
    text_bytes = my_text.encode("utf-8")
    
    # Encodage des octets en Base64
    base64_bytes = base64.b64encode(text_bytes)
    
    # Conversion des octets Base64 en chaîne de caractères (str)
    base64_string = base64_bytes.decode("utf-8")
    
    return base64_string

if __name__ == "__main__":

    # Vérifier si un paramètre est passé
    if len(sys.argv) != 2:
        print("\nVeuillez fournir un texte à encoder en Base64 !!!")
        print("Usage: python3 base64_encoder.py \"Votre texte ici\"")
        exit(1)
    else:
        # Prendre le premier argument comme chaîne de texte
        text_input = sys.argv[1]
        encoded_text = base64_encoder(text_input)
        print("\nLe texte encodé en Base64 est :", encoded_text)