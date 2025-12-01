from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from data_manager import DataManager, UserManager, HistoriqueManager, MatiereManager
import pandas as pd
import os
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from io import BytesIO
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Image
from reportlab.lib.styles import getSampleStyleSheet
app = Flask(__name__)
app.secret_key = "supersecretkey"

# Configuration de Flask-Login
login_manager = LoginManager(app)
login_manager.login_view = "login" 

# Initialisation des gestionnaires de données
etudiants_manager = DataManager("data/etudiants.csv")
users_manager = UserManager("data/users.csv")
historique_manager = HistoriqueManager("data/historique.csv")

# Classe utilisateur pour Flask-Login
class User(UserMixin):
    def __init__(self, id, username, email,password, role):
        self.id = id
        self.username = username
        self.email = email
        self.password = password
        self.role = role

@login_manager.user_loader
def load_user(user_id):
    user_data = users_manager.df[users_manager.df['ID'] == int(user_id)].iloc[0]
    return User(
        user_data['ID'],
        user_data['Username'],
        user_data['Email'],
        user_data['Password'],
        user_data['Role']
    )

# Routes d'authentification
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:  # Si l'utilisateur est déjà connecté
        return redirect(url_for('index'))
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user_data = users_manager.verifier_utilisateur(username, password)
        if user_data is not None:
            user = User(
                user_data['ID'],
                user_data['Username'],
                user_data['Email'],  # Ajoutez l'email ici
                user_data['Password'],
                user_data['Role']    # Ajoutez le rôle ici
            )
            login_user(user)
            flash("Connexion réussie !", "success")
            return redirect(url_for('index'))
        else:
            flash("Nom d'utilisateur ou mot de passe incorrect.", "error")
    return render_template('login.html')
# Routes protégées
@app.route('/')
@login_required
def index():
    if current_user.role == "etudiant":
        # Filtrer les notes de l'étudiant connecté
        notes = etudiants_manager.df[etudiants_manager.df['Email'] == current_user.email]
        return render_template('index.html', etudiants=notes.to_dict('records'), is_etudiant=True)
    else:
        # Pour l'admin et les professeurs, regrouper les étudiants par matière
        etudiants_par_matiere = etudiants_manager.df.groupby('Matière').apply(lambda x: x.to_dict('records')).to_dict()
        return render_template('index.html', etudiants_par_matiere=etudiants_par_matiere, is_etudiant=False)

@app.route('/ajouter', methods=['GET', 'POST'])
@login_required
def ajouter():
    if current_user.role not in ["admin", "professeur"]:
        flash("Accès refusé.", "error")
        return redirect(url_for('index'))

    if request.method == 'POST':
        nom = request.form['nom']
        prenom = request.form['prenom']
        email = request.form['email']
        matiere = request.form['matiere']
        note = float(request.form['note'])

        # Validation des données
        if not nom or not prenom or not email or not matiere:
            flash("Tous les champs sont obligatoires.", "error")
        elif "@" not in email:
            flash("L'email doit contenir un @.", "error")
        elif note < 0 or note > 20:
            flash("La note doit être comprise entre 0 et 20.", "error")
        else:
            etudiants_manager.ajouter_etudiant(nom, prenom, email, matiere, note)
            etudiants_manager.recharger_donnees()
            flash("Étudiant ajouté avec succès !", "success")
            return redirect(url_for('index'))

    return render_template('ajouter.html')
@app.route('/stats')
@login_required
def stats():
    moyennes = etudiants_manager.df.groupby('Matière')['Note'].mean().reset_index()
    return render_template('stats.html', moyennes=moyennes.to_dict('records'))

@app.route('/rechercher', methods=['GET', 'POST'])
@login_required
def rechercher():
    if request.method == 'POST':
        recherche = request.form.get('recherche', '').strip()
        filtre = request.form.get('filtre', 'nom')  # Par défaut, filtrer par nom

        df = etudiants_manager.df

        # Appliquer le filtre
        if filtre == "nom":
            df = df[df['Nom'].str.contains(recherche, case=False, na=False)]
        elif filtre == "prenom":
            df = df[df['Prénom'].str.contains(recherche, case=False, na=False)]
        elif filtre == "matiere":
            df = df[df['Matière'].str.contains(recherche, case=False, na=False)]
        elif filtre == "note_min":
            note_min = float(recherche) if recherche else 0
            df = df[df['Note'] >= note_min]
        elif filtre == "note_max":
            note_max = float(recherche) if recherche else 20
            df = df[df['Note'] <= note_max]

        historique_manager.ajouter_action(
            "Recherche",
            current_user.username,
            f"Recherche effectuée : {recherche} (filtre : {filtre})"
        )

        # Regrouper les étudiants par matière pour l'affichage
        etudiants_par_matiere = df.groupby('Matière').apply(lambda x: x.to_dict('records')).to_dict()

        return render_template('index.html', etudiants=df.to_dict('records'), etudiants_par_matiere=etudiants_par_matiere)
    
    return redirect(url_for('index'))

@app.route('/export')
@login_required
def export():
    if current_user.role not in ["admin", "professeur"]:
        flash("Accès refusé.", "error")
        return redirect(url_for('index'))
    etudiants_manager.df.to_csv("export_etudiants.csv", index=False)
    return send_file("export_etudiants.csv", as_attachment=True)

@app.route('/inscription', methods=['GET', 'POST'])
def inscription():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        cne = request.form['cne']
        password = request.form['password']

        # Vérifier si l'email ou le CNE existe déjà
        if email in users_manager.df['Email'].values:
            flash("Cet email est déjà utilisé.", "error")
        elif cne in users_manager.df['CNE'].values:
            flash("Ce CNE est déjà utilisé.", "error")
        elif username in users_manager.df['Username'].values:
            flash("Ce nom d'utilisateur est déjà pris.", "error")
        else:
            # Ajouter le nouvel utilisateur (par défaut, rôle = étudiant)
            users_manager.ajouter_utilisateur(username, email, cne, password, "etudiant")
            flash("Inscription réussie ! Vous pouvez maintenant vous connecter.", "success")
            return redirect(url_for('login'))

    return render_template('inscription.html')
@app.route('/admin/ajouter-utilisateur', methods=['GET', 'POST'])
@login_required
def ajouter_utilisateur_admin():
    if current_user.role != "admin":
        flash("Accès refusé.", "error")
        return redirect(url_for('index'))

    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        cne = request.form['cne']
        password = request.form['password']
        role = request.form['role']

        # Vérifier si l'email ou le CNE existe déjà
        if email in users_manager.df['Email'].values:
            flash("Cet email est déjà utilisé.", "error")
        elif cne in users_manager.df['CNE'].values:
            flash("Ce CNE est déjà utilisé.", "error")
        elif username in users_manager.df['Username'].values:
            flash("Ce nom d'utilisateur est déjà pris.", "error")
        else:
            # Ajouter le nouvel utilisateur
            users_manager.ajouter_utilisateur(username, email, cne, password, role)
            flash("Utilisateur ajouté avec succès !", "success")
            return redirect(url_for('ajouter_utilisateur_admin'))

    return render_template('ajouter_utilisateur_admin.html')
historique_manager = HistoriqueManager("data/historique.csv")

@app.route('/supprimer/<int:id>')
@login_required
def supprimer(id):
    if current_user.role != "admin":
        flash("Accès refusé.", "error")
        return redirect(url_for('index'))

    etudiant = etudiants_manager.df[etudiants_manager.df['ID'] == id]
    if not etudiant.empty:
        etudiants_manager.supprimer_etudiant(id)
        historique_manager.ajouter_action(
            "Suppression",
            current_user.username,
            f"Étudiant supprimé : {etudiant.iloc[0]['Nom']} {etudiant.iloc[0]['Prénom']}"
        )
        etudiants_manager.recharger_donnees()
        flash("Étudiant supprimé avec succès !", "success")
    else:
        flash("Étudiant non trouvé.", "error")
    return redirect(url_for('index'))

@app.route('/modifier/<int:id>', methods=['GET', 'POST'])
@login_required
def modifier_etudiant(id):
    if current_user.role not in ["admin", "professeur"]:
        flash("Accès refusé.", "error")
        return redirect(url_for('index'))

    etudiant = etudiants_manager.df[etudiants_manager.df['ID'] == id]
    if etudiant.empty:
        flash("Étudiant non trouvé.", "error")
        return redirect(url_for('index'))

    if request.method == 'POST':
        nom = request.form['nom']
        prenom = request.form['prenom']
        email = request.form['email']
        matiere = request.form['matiere']
        note = float(request.form['note'])

        etudiants_manager.modifier_etudiant(id, nom, prenom, email, matiere, note)
        historique_manager.ajouter_action(
            "Modification",
            current_user.username,
            f"Étudiant modifié : {nom} {prenom}"
        )
        etudiants_manager.recharger_donnees()
        flash("Étudiant modifié avec succès !", "success")
        return redirect(url_for('index'))

    return render_template('modifier_etudiant.html', etudiant=etudiant.iloc[0])
@app.route('/historique')
@login_required
def historique():
    if current_user.role == "admin":
        historique = historique_manager.df.to_dict('records')
    else:
        historique = historique_manager.df[historique_manager.df['Utilisateur'] == current_user.username].to_dict('records')
    return render_template('historique.html', historique=historique)
matiere_manager = MatiereManager("data/matieres.csv")

@app.route('/matieres')
@login_required
def matieres():
    if current_user.role != "admin":
        flash("Accès refusé.", "error")
        return redirect(url_for('index'))
    return render_template('matieres.html', matieres=matiere_manager.df.to_dict('records'))

@app.route('/ajouter-matiere', methods=['POST'])
@login_required
def ajouter_matiere():
    if current_user.role != "admin":
        flash("Accès refusé.", "error")
        return redirect(url_for('index'))

    nom = request.form['nom']
    matiere_manager.ajouter_matiere(nom)
    historique_manager.ajouter_action(
        "Ajout de matière",
        current_user.username,
        f"Matière ajoutée : {nom}"
    )
    flash("Matière ajoutée avec succès !", "success")
    return redirect(url_for('matieres'))

@app.route('/supprimer-matiere/<int:id>')
@login_required
def supprimer_matiere(id):
    if current_user.role != "admin":
        flash("Accès refusé.", "error")
        return redirect(url_for('index'))

    matiere_manager.supprimer_matiere(id)
    flash("Matière supprimée avec succès !", "success")
    return redirect(url_for('matieres'))
@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if current_user.role != "admin":
        flash("Accès refusé.", "error")
        return redirect(url_for('index'))

    nombre_etudiants = len(etudiants_manager.df)
    moyenne_generale = etudiants_manager.calculer_moyenne_generale()
    note_data = etudiants_manager.df['Note'].value_counts().to_dict()
    matiere_data = etudiants_manager.df['Matière'].value_counts().to_dict()
    moyennes = etudiants_manager.df.groupby('Matière')['Note'].mean().reset_index().to_dict('records')

    return render_template('admin_dashboard.html', 
                          nombre_etudiants=nombre_etudiants, 
                          moyenne_generale=moyenne_generale,
                          note_data=note_data,
                          matiere_data=matiere_data,
                          moyennes=moyennes)
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Déconnexion réussie.", "success")
    return redirect(url_for('login'))

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
import matplotlib.pyplot as plt
from io import BytesIO

def generer_pdf_dashboard(nombre_etudiants, moyenne_generale, note_data, matiere_data):
    """Génère un PDF avec un design moderne et des couleurs alignées sur le template HTML."""
    buffer = BytesIO()  # Crée un buffer en mémoire pour stocker le PDF
    pdf = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []

    # Styles
    styles = getSampleStyleSheet()

    # Style personnalisé pour le titre
    title_style = ParagraphStyle(
        name='CustomTitle',
        parent=styles['Title'],
        fontName='Helvetica-Bold',  # Police en gras
        fontSize=18,
        textColor=colors.HexColor("#4a148c"),  # Couleur du texte
        spaceAfter=12,  # Espacement après le titre
        alignment=1  # Centrer le texte
    )

    # Titre du document avec le style personnalisé
    elements.append(Paragraph("Tableau de Bord Administrateur", title_style))
    elements.append(Paragraph("", title_style))

    # Informations générales (tableau)
    data = [
        ["Nombre d'étudiants", nombre_etudiants],
        ["Moyenne générale", f"{moyenne_generale:.2f}"]
    ]
    table = Table(data, colWidths=[300, 150])  # Tableau plus large

    # Style du tableau avec une hauteur de ligne augmentée
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#F3E5F5")),  # Couleur de fond du header (violet)
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),  # Couleur du texte du header
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor("#F3E5F5")),  # Couleur de fond des lignes (violet clair)
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor("#D1C4E9")),  # Couleur de la grille (violet très clair)
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#9C27B0")),  # Bordure du tableau
        ('ROWHEIGHTS', (0, 0), (-1, -1), 45), 
    ]))
    elements.append(table)
    elements.append(Spacer(1, 35))  # Espacement après le tableau

    # Répartition des notes (graphique)
    plt.figure(figsize=(5, 3))
    plt.bar(
        note_data.keys(), 
        note_data.values(), 
        color=(156/255, 39/255, 176/255, 0.2),  # Couleur RGBA (violet avec transparence)
        edgecolor=(156/255, 39/255, 176/255, 1),  # Bordure RGBA (violet opaque)
        linewidth=1
    )
    plt.title("Répartition des notes", fontsize=12, color='#333333')
    plt.xlabel("Note", fontsize=10, color='#333333')
    plt.ylabel("Nombre d'étudiants", fontsize=10, color='#333333')
    plt.xticks(color='#333333')
    plt.yticks(color='#333333')
    plt.tight_layout()

    # Sauvegarde le graphique dans un buffer
    graph_buffer1 = BytesIO()
    plt.savefig(graph_buffer1, format='png')
    plt.close()
    graph_buffer1.seek(0)

    # Étudiants par matière (graphique)
    plt.figure(figsize=(5, 3))
    colors_pie = [
        (225/255, 190/255, 231/255, 0.8),  # Mauve clair (#E1BEE7)
        (186/255, 104/255, 200/255, 0.8),  # Mauve moyen (#BA68C8)
        (123/255, 31/255, 162/255, 0.8)    # Mauve foncé (#7B1FA2)
    ]
    plt.pie(
        matiere_data.values(), 
        labels=matiere_data.keys(), 
        autopct='%1.1f%%', 
        colors=colors_pie, 
        wedgeprops={'linewidth': 1, 'edgecolor': 'white'}
    )
    plt.title("Étudiants par matière", fontsize=12, color='#333333')
    plt.tight_layout()

    # Sauvegarde le graphique dans un buffer
    graph_buffer2 = BytesIO()
    plt.savefig(graph_buffer2, format='png')
    plt.close()
    graph_buffer2.seek(0)

    # Ajouter les graphiques côte à côte
    graph_table_data = [
        [Image(graph_buffer1, width=300, height=200), Image(graph_buffer2, width=300, height=200)]
    ]
    graph_table = Table(graph_table_data, colWidths=[300, 300])
    graph_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    elements.append(Paragraph("Répartition des notes", styles['Heading2']))
    elements.append(Spacer(1, 12))
    elements.append(graph_table)

    # Génère le PDF
    pdf.build(elements)

    # Récupère le contenu du buffer
    buffer.seek(0)
    return buffer
@app.route('/admin/exporter-dashboard-pdf')
@login_required
def exporter_dashboard_pdf():
    if current_user.role != "admin":
        flash("Accès refusé.", "error")
        return redirect(url_for('index'))

    # Récupère les données du tableau de bord
    nombre_etudiants = len(etudiants_manager.df)
    moyenne_generale = etudiants_manager.calculer_moyenne_generale()
    note_data = etudiants_manager.df['Note'].value_counts().to_dict()
    matiere_data = etudiants_manager.df['Matière'].value_counts().to_dict()

    # Génère le PDF
    pdf_buffer = generer_pdf_dashboard(nombre_etudiants, moyenne_generale, note_data, matiere_data)

    # Renvoie le PDF en téléchargement
    return send_file(
        pdf_buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name='dashboard_export.pdf'
    )
if __name__ == '__main__':
    app.run(debug=True)