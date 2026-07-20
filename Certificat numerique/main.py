import subprocess
import time
import os

def lire_et_afficher_certificat(nom_fichier):
    chemin = os.path.join("shared", nom_fichier)
    if os.path.exists(chemin):
        print(f"\n==================== [ CONTENU DE {nom_fichier} ] ====================")
        with open(chemin, "r", encoding="utf-8") as f:
            print(f.read().strip())
        print("=" * 65)
    else:
        print(f"❌ Erreur : Le fichier {chemin} n'a pas été trouvé.")

print("🚀 Lancement simulé de l'échange entre S1 et S2...\n")

# 1. Lancement de S1.py en arrière-plan
process_S1 = subprocess.Popen(["python", "S1.py"])
time.sleep(1) # Petite pause pour laisser S1 s'initialiser et créer cert_S1.pem

# 2. Lancement de S2.py
process_S2 = subprocess.Popen(["python", "S2.py"])

# 3. Attente de la fin de l'exécution des deux processus
process_S1.wait()
process_S2.wait()

print("\n✅ Échange terminé avec succès !")

# 4. Affichage du contenu brut des certificats X.509
lire_et_afficher_certificat("cert_S1.pem")
lire_et_afficher_certificat("cert_S2.pem")