import bcrypt

# Nouveau mot de passe
nouveau_mot_de_passe = "admin123"

# Générer un nouveau hachage
sel = bcrypt.gensalt()
nouveau_hachage = bcrypt.hashpw(nouveau_mot_de_passe.encode('utf-8'), sel)

print(nouveau_hachage.decode('utf-8'))