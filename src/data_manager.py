import pandas as pd
import os
from datetime import datetime
import bcrypt

class DataManager:
    def __init__(self, csv_file):
        self.csv_file = csv_file
        self._charger_donnees()

    def _charger_donnees(self):
        """Charge les données du fichier CSV ou initialise un DataFrame vide si le fichier n'existe pas."""
        if os.path.exists(self.csv_file):
            self.df = pd.read_csv(self.csv_file)
        else:
            self.df = pd.DataFrame(columns=['ID', 'Nom', 'Prénom', 'Email', 'Matière', 'Note'])

    def sauvegarder(self):
        """Sauvegarde les données dans le fichier CSV."""
        self.df.to_csv(self.csv_file, index=False)
    def recharger_donnees(self):
        """Recharge les données depuis le fichier CSV."""
        self._charger_donnees()
    def ajouter_etudiant(self, nom, prenom, email, matiere, note):
        """Ajoute un nouvel étudiant avec un ID unique après validation des données."""
        # Validation des données
        if not nom or not prenom or not email or not matiere:
            raise ValueError("Tous les champs sont obligatoires.")
        if "@" not in email:
            raise ValueError("L'email doit contenir un @.")
        if not (0 <= note <= 20):
            raise ValueError("La note doit être comprise entre 0 et 20.")

        # Ajout de l'étudiant
        nouvel_id = self.df['ID'].max() + 1 if not self.df.empty else 1
        nouvel_etudiant = pd.DataFrame([{
            'ID': nouvel_id,
            'Nom': nom,
            'Prénom': prenom,
            'Email': email,
            'Matière': matiere,
            'Note': note
        }])
        self.df = pd.concat([self.df, nouvel_etudiant], ignore_index=True)
        self.sauvegarder()

    def supprimer_etudiant(self, id):
        """Supprime un étudiant en vérifiant que l'ID existe."""
        if id in self.df['ID'].values:
            self.df = self.df[self.df['ID'] != id]
            self.sauvegarder()
        else:
            print(f"Aucun étudiant avec l'ID {id} trouvé.")

    def modifier_etudiant(self, id, nom, prenom, email, matiere, note):
        """Modifie les informations d'un étudiant si l'ID existe."""
        if id in self.df['ID'].values:
            self.df.loc[self.df['ID'] == id, ['Nom', 'Prénom', 'Email', 'Matière', 'Note']] = [nom, prenom, email, matiere, note]
            self.sauvegarder()
        else:
            print(f"Aucun étudiant avec l'ID {id} trouvé.")

    def rechercher_etudiant(self, nom):
        """Recherche un étudiant par nom (insensible à la casse)."""
        return self.df[self.df['Nom'].str.contains(nom, case=False, na=False)]

    def calculer_moyenne(self, matiere):
        """Calcule la moyenne des notes pour une matière donnée."""
        notes = self.df[self.df['Matière'] == matiere]['Note']
        if notes.empty:
            print(f"Aucune note disponible pour la matière {matiere}.")
            return None
        return notes.mean()
    def calculer_moyenne_generale(self):
        """Calcule la moyenne générale de tous les étudiants."""
        if self.df.empty:
            return None
        return self.df['Note'].mean()

class UserManager:
    def __init__(self, csv_file):
        self.csv_file = csv_file
        self._charger_donnees()
    @staticmethod
    def _hasher_mot_de_passe(mot_de_passe: str) -> str:
        """Crypte un mot de passe en utilisant bcrypt."""
        # Génère un sel et hash le mot de passe
        sel = bcrypt.gensalt()
        mot_de_passe_hash = bcrypt.hashpw(mot_de_passe.encode('utf-8'), sel)
        return mot_de_passe_hash.decode('utf-8')  # Convertit en chaîne de caractères

    @staticmethod
    def _verifier_mot_de_passe(mot_de_passe: str, mot_de_passe_hash: str) -> bool:
        """Vérifie si un mot de passe correspond à son hash."""
        return bcrypt.checkpw(mot_de_passe.encode('utf-8'), mot_de_passe_hash.encode('utf-8'))

    def _charger_donnees(self):
        """Charge les utilisateurs depuis le fichier CSV ou initialise un DataFrame vide."""
        if os.path.exists(self.csv_file):
            self.df = pd.read_csv(self.csv_file)
        else:
            self.df = pd.DataFrame(columns=['ID', 'Username', 'Email', 'CNE', 'Password', 'Role'])

    def sauvegarder(self):
        """Sauvegarde les utilisateurs dans le fichier CSV."""
        self.df.to_csv(self.csv_file, index=False)

    def verifier_utilisateur(self, username, password):
        """Vérifie si l'utilisateur existe et si le mot de passe est correct."""
        user_data = self.df[self.df['Username'] == username]
        if not user_data.empty:
            user = user_data.iloc[0]
            if self._verifier_mot_de_passe(password, user['Password']):
                return user
        return None

    def ajouter_utilisateur(self, username, email, cne, password, role):
        """Ajoute un nouvel utilisateur avec un mot de passe crypté."""
        # Crypte le mot de passe
        password_hash = self._hasher_mot_de_passe(password)

        # Ajoute l'utilisateur
        nouvel_id = self.df['ID'].max() + 1 if not self.df.empty else 1
        nouvel_utilisateur = pd.DataFrame([{
            'ID': nouvel_id,
            'Username': username,
            'Email': email,
            'CNE': cne,
            'Password': password_hash,  # Utilise le mot de passe crypté
            'Role': role
        }])
        self.df = pd.concat([self.df, nouvel_utilisateur], ignore_index=True)
        self.sauvegarder()

class HistoriqueManager:
    def __init__(self, csv_file):
        self.csv_file = csv_file
        self._charger_donnees()

    def _charger_donnees(self):
        """Charge l'historique depuis le fichier CSV ou initialise un DataFrame vide."""
        if os.path.exists(self.csv_file):
            self.df = pd.read_csv(self.csv_file)
        else:
            self.df = pd.DataFrame(columns=['ID', 'Action', 'Utilisateur', 'Date', 'Details'])

    def sauvegarder(self):
        """Sauvegarde l'historique dans le fichier CSV."""
        self.df.to_csv(self.csv_file, index=False)

    def ajouter_action(self, action, utilisateur, details):
        """Ajoute une nouvelle action à l'historique."""
        nouvel_id = self.df['ID'].max() + 1 if not self.df.empty else 1
        nouvelle_action = pd.DataFrame([{
            'ID': nouvel_id,
            'Action': action,
            'Utilisateur': utilisateur,
            'Date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'Details': details
        }])
        self.df = pd.concat([self.df, nouvelle_action], ignore_index=True)
        self.sauvegarder()
class MatiereManager:
    def __init__(self, csv_file):
        self.csv_file = csv_file
        self._charger_donnees()

    def _charger_donnees(self):
        """Charge les matières depuis le fichier CSV ou initialise un DataFrame vide."""
        if os.path.exists(self.csv_file):
            self.df = pd.read_csv(self.csv_file)
        else:
            self.df = pd.DataFrame(columns=['ID', 'Nom'])

    def sauvegarder(self):
        """Sauvegarde les matières dans le fichier CSV."""
        self.df.to_csv(self.csv_file, index=False)

    def ajouter_matiere(self, nom):
        """Ajoute une nouvelle matière."""
        nouvel_id = self.df['ID'].max() + 1 if not self.df.empty else 1
        nouvelle_matiere = pd.DataFrame([{
            'ID': nouvel_id,
            'Nom': nom
        }])
        self.df = pd.concat([self.df, nouvelle_matiere], ignore_index=True)
        self.sauvegarder()

    def supprimer_matiere(self, id):
        """Supprime une matière."""
        self.df = self.df[self.df['ID'] != id]
        self.sauvegarder()