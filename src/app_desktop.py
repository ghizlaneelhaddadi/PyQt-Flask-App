import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QListWidget, QListWidgetItem, QPushButton, QVBoxLayout, QWidget, QLineEdit,
    QMessageBox, QDialog, QFormLayout, QDialogButtonBox, QDoubleSpinBox, QHBoxLayout, QLabel, QFrame, QStyle,
    QSpacerItem, QSizePolicy, QToolBar, QStyleFactory
)
from PyQt5.QtGui import QIcon, QPixmap, QFont
from PyQt5.QtCore import Qt, QSize
import pandas as pd
from data_manager import DataManager
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

# Chemin vers le dossier icons (ajusté pour la structure du projet)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # Remonte à la racine du projet
ICONS_DIR = os.path.join(BASE_DIR, "icons")

class FormulaireEtudiant(QDialog):
    def __init__(self, parent=None, etudiant=None):
        super().__init__(parent)
        self.setWindowTitle("Ajouter/Modifier un Étudiant")
        self.setModal(True)
        self.setMinimumWidth(500)
        self.setStyleSheet(f"""
            QDialog {{
                background-color: #F5F5F5;
                color: #333333;
                border-radius: 12px;
                border: 1px solid #E0E0E0;
                padding: 20px;
            }}
            QLabel {{
                font-size: 14px;
                color: #333333;
                font-weight: bold;
            }}
            QLineEdit, QDoubleSpinBox {{
                background-color: #FFFFFF;
                color: #333333;
                padding: 12px;
                font-size: 14px;
                border: 2px solid rgba(69, 3, 70, 0.1);
                border-radius: 8px;
                margin-bottom: 15px;
            }}
            QLineEdit:hover, QDoubleSpinBox:hover {{
                border: 2px solid #450346;
            }}
            QLineEdit:focus, QDoubleSpinBox:focus {{
                border: 2px solid #450346;
            }}
            QDoubleSpinBox {{
                /* Désactiver les boutons de flèches */
                padding-right: 12px; /* Ajuster le padding pour compenser l'absence de boutons */
            }}
            QDialogButtonBox {{
                button-layout: right;
                margin-top: 20px;
            }}
            QDialogButtonBox QPushButton {{
                background-color: #450346;
                color: white;
                border: none;
                padding: 10px 20px;
                font-size: 14px;
                border-radius: 8px;
                font-weight: bold;
                min-width: 100px;
            }}
            QDialogButtonBox QPushButton:hover {{
                background-color: #5C3D6E;
            }}
            QDialogButtonBox QPushButton:pressed {{
                background-color: #3A2A4A;
            }}
        """)

        # Créer les champs du formulaire
        self.nom_input = QLineEdit()
        self.prenom_input = QLineEdit()
        self.email_input = QLineEdit()
        self.matiere_input = QLineEdit()
        self.note_input = QDoubleSpinBox()
        self.note_input.setRange(0, 20)
        self.note_input.setDecimals(1)
        self.note_input.setButtonSymbols(QDoubleSpinBox.NoButtons)  # Désactiver les boutons de flèches

        # Si un étudiant est passé en paramètre, pré-remplir les champs
        if etudiant is not None:
            self.nom_input.setText(etudiant['Nom'])
            self.prenom_input.setText(etudiant['Prénom'])
            self.email_input.setText(etudiant['Email'])
            self.matiere_input.setText(etudiant['Matière'])
            self.note_input.setValue(etudiant['Note'])

        # Créer le layout du formulaire
        layout = QFormLayout()
        layout.addRow("Nom :", self.nom_input)
        layout.addRow("Prénom :", self.prenom_input)
        layout.addRow("Email :", self.email_input)
        layout.addRow("Matière :", self.matiere_input)
        layout.addRow("Note :", self.note_input)

        # Ajouter les boutons OK et Annuler
        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)

        # Modifier le texte du bouton en fonction du contexte
        if etudiant is not None:
            self.buttons.button(QDialogButtonBox.Ok).setText("Confirmer")
        else:
            self.buttons.button(QDialogButtonBox.Ok).setText("Ajouter")

        # Utiliser un QHBoxLayout pour centrer les boutons
        button_layout = QHBoxLayout()
        button_layout.addStretch()  # Ajouter un espaceur à gauche
        button_layout.addWidget(self.buttons)  # Ajouter les boutons
        button_layout.addStretch()  # Ajouter un espaceur à droite

        layout.addRow(button_layout)
        self.setLayout(layout)

    def get_data(self):
        """Retourne les données du formulaire sous forme de dictionnaire."""
        return {
            "Nom": self.nom_input.text(),
            "Prénom": self.prenom_input.text(),
            "Email": self.email_input.text(),
            "Matière": self.matiere_input.text(),
            "Note": self.note_input.value()
        }
class ConfirmationDialog(QDialog):
    def __init__(self, parent=None, message=""):
        super().__init__(parent)
        self.setWindowTitle("Confirmer la suppression")
        self.setModal(True)
        self.setMinimumWidth(400)
        self.setStyleSheet("""
            QDialog {
                background-color: #ffffff;
                color: #333333;
                border-radius: 12px;
                border: 1px solid #e0e0e0;
                padding: 20px;
            }
            QLabel {
                font-size: 16px;
                color: #333333;
                font-weight: 500;
                margin-bottom: 20px;
            }
            QPushButton {
                background-color: #450346;
                color: white;
                border: none;
                padding: 10px 20px;
                font-size: 14px;
                border-radius: 8px;
                font-weight: 500;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #5C3D6E;
            }
            QPushButton:pressed {
                background-color: #3A2A4A;
            }
            QPushButton#btnCancel {
                background-color: #6c757d;
            }
            QPushButton#btnCancel:hover {
                background-color: #5a6268;
            }
            QPushButton#btnCancel:pressed {
                background-color: #4a4f54;
            }
        """)

        # Message de confirmation
        self.label = QLabel(message, self)
        self.label.setAlignment(Qt.AlignCenter)

        # Boutons Annuler et Supprimer
        self.btn_cancel = QPushButton("Annuler", self)
        self.btn_cancel.setObjectName("btnCancel")
        self.btn_delete = QPushButton("Supprimer", self)

        # Layout
        layout = QVBoxLayout()
        layout.addWidget(self.label)

        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(self.btn_cancel)
        button_layout.addWidget(self.btn_delete)
        button_layout.addStretch()
        layout.addLayout(button_layout)

        self.setLayout(layout)

        # Connecter les boutons
        self.btn_cancel.clicked.connect(self.reject)
        self.btn_delete.clicked.connect(self.accept)

class MainWindow(QMainWindow):
    def __init__(self, data_manager):
        super().__init__()
        self.data_manager = data_manager
        self.setWindowTitle("Gestion des Étudiants")
        self.setGeometry(100, 100, 1200, 600)

        # Charger les icônes personnalisées et les redimensionner
        self.add_icon = QIcon(QPixmap(os.path.join(ICONS_DIR, "add.png")).scaled(64, 64))
        self.edit_icon = QIcon(QPixmap(os.path.join(ICONS_DIR, "edit.png")).scaled(24, 24))
        self.delete_icon = QIcon(QPixmap(os.path.join(ICONS_DIR, "delete.png")).scaled(24, 24))
        self.search_icon = QIcon(QPixmap(os.path.join(ICONS_DIR, "search.png")).scaled(24, 24))
        self.refresh_icon = QIcon(QPixmap(os.path.join(ICONS_DIR, "refresh.png")).scaled(24, 24))

        # Appliquer des styles CSS pour un thème clair avec dégradé mauve
        self.setStyleSheet("""
            QMainWindow {
                background-color: #F5F5F5;
            }
            QListWidget {
                background-color: #FFFFFF;
                color: #333333;
                border: 1px solid #E0E0E0;
                font-size: 14px;
                border-radius: 8px;
            }
            QListWidget::item {
                padding: 12px;
                border-bottom: 1px solid #E0E0E0;
            }
            QListWidget::item:hover {
                background-color: #F8F8F8;
            }
            QPushButton {
                background-color: transparent;
                border: none;
                padding: 6px;
            }
            QPushButton:hover {
                background-color: rgba(108, 92, 231, 0.1);
                border-radius: 8px;
            }
            QPushButton:pressed {
                background-color: #3A3DCC;
            }
            QLineEdit {
                background-color: #FFFFFF;
                color: #333333;
                padding: 12px;
                font-size: 14px;
                border: 1px solid #E0E0E0;
                border-radius: 8px;
            }
            QMessageBox {
                background-color: #FFFFFF;
                color: #333333;
                font-size: 14px;
            }
            QToolBar {
                background-color: transparent;
                padding: 10px;
                border-radius: 8px;
            }
            QToolButton {
                color: #333333;
                font-size: 14px;
                padding: 10px;
            }
            QToolButton:hover {
                background-color: rgba(108, 92, 231, 0.1);
                border-radius: 8px;
            }
                           
                           
        """)

        # Créer une barre d'outils pour les boutons
        toolbar = QToolBar("Barre d'outils")
        toolbar.setIconSize(QSize(32, 32))
        self.addToolBar(toolbar)

        # Bouton Ajouter avec espace entre l'icône et le texte
        self.btn_ajouter = QPushButton(" Ajouter", self)
        self.btn_ajouter.setIcon(self.add_icon)
        self.btn_ajouter.setStyleSheet("""
            QPushButton {
                color: #000000;
                border: none;
                padding: 10px 20px;
                font-size: 16px;
                border-radius: 8px;
            }
            QPushButton:hover {
                color: #333333;
                background-color: rgba(69, 3, 70, 0.1);
            }
        """)
        toolbar.addWidget(self.btn_ajouter)
        # Liste des étudiants
        self.list_widget = QListWidget(self)
        self.list_widget.setStyleSheet("""
            QListWidget {
                background-color: #FFFFFF;
                color: #333333;
                border: 1px solid #E0E0E0;
                font-size: 14px;
                border-radius: 8px;
            }
            QListWidget::item {
                padding: 12px;
                border-bottom: 1px solid #E0E0E0;
            }
            QListWidget::item:hover {
                background-color: #F8F8F8;
            }
            /* Personnalisation de la barre de défilement verticale */
            QScrollBar:vertical {
                border: none;
                background-color: #F5F5F5;
                width: 11px;
                margin: 0px 0px 0px 0px;
                border-radius: 10px;
            }
            QScrollBar::handle:vertical {
                background: #450346;
                border-radius: 7px;
                min-height: 30px;
                margin: 2px;
            }
            QScrollBar::handle:vertical:hover {
                background: #5C3D6E;
            }
            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
            QScrollBar::add-page:vertical,
            QScrollBar::sub-page:vertical {
                background: none;
            }
            /* Personnalisation de la barre de défilement horizontale */
            QScrollBar:horizontal {
                border: none;
                background-color: #F5F5F5;
                height: 14px;
                margin: 0px 0px 0px 0px;
                border-radius: 10px;
            }
            QScrollBar::handle:horizontal {
                background: #450346;
                border-radius: 7px;
                min-width: 30px;
                margin: 2px;
            }
            QScrollBar::handle:horizontal:hover {
                background: #5C3D6E;
            }
            QScrollBar::add-line:horizontal,
            QScrollBar::sub-line:horizontal {
                border: none;
                background: none;
            }
            QScrollBar::add-page:horizontal,
            QScrollBar::sub-page:horizontal {
                background: none;
            }
        """)

        # Zone de recherche et bouton d'actualisation
        search_layout = QHBoxLayout()
        self.recherche_input = QLineEdit(self)
        self.recherche_input.setPlaceholderText("Rechercher par nom...")
        self.btn_rechercher = QPushButton(self)
        self.btn_rechercher.setIcon(self.search_icon)
        self.btn_rechercher.setStyleSheet("background-color: transparent; border: none;")

        self.btn_actualiser = QPushButton(self)
        self.btn_actualiser.setIcon(self.refresh_icon)
        self.btn_actualiser.setStyleSheet("background-color: transparent; border: none;")

        search_layout.addWidget(self.recherche_input)
        search_layout.addWidget(self.btn_rechercher)
        search_layout.addWidget(self.btn_actualiser)

        # Créer un conteneur pour la liste et la zone de recherche
        content_widget = QWidget()
        content_layout = QVBoxLayout()
        content_layout.addLayout(search_layout)
        content_layout.addWidget(self.list_widget)
        content_widget.setLayout(content_layout)

        # Créer un graphique en barres pour les moyennes par matière
        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)
        self.mettre_a_jour_graphique()

        # Layout principal
        main_layout = QHBoxLayout()
        main_layout.addWidget(content_widget)
        main_layout.addWidget(self.canvas)

        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

        # Connecter les boutons à leurs fonctions
        self.btn_ajouter.clicked.connect(self.ajouter_etudiant)
        self.btn_rechercher.clicked.connect(self.rechercher_etudiant)
        self.btn_actualiser.clicked.connect(self.charger_donnees)

        # Charger les données initiales
        self.charger_donnees()

    def mettre_a_jour_graphique(self):
        """Met à jour le graphique en barres avec les moyennes par matière."""
        self.figure.clear()
        ax = self.figure.add_subplot(111)

        # Calculer la moyenne des notes par matière
        moyennes_par_matiere = self.data_manager.df.groupby('Matière')['Note'].mean()

        # Créer le graphique en barres avec des couleurs personnalisées et des dégradés
        colors = ['#450346', '#5C3D6E', '#7A4E8A', '#9860A6']
        bars = ax.bar(moyennes_par_matiere.index, moyennes_par_matiere.values, color=colors, edgecolor='black')

        # Ajouter les valeurs des moyennes sur les barres
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2., height,
                    f'{height:.1f}',
                    ha='center', va='bottom', fontsize=12, color='black')

        # Ajouter un titre et des labels
        ax.set_title("Moyenne des notes par matière", fontsize=16, fontweight='bold', color='#333333')
        ax.set_ylabel("Moyenne", fontsize=14, color='#333333')
        ax.set_xlabel("Matière", fontsize=14, color='#333333')

        # Ajouter une grille
        ax.grid(False)

        # Personnaliser les ticks des axes
        ax.tick_params(axis='x', labelsize=12, rotation=45, colors='#333333')
        ax.tick_params(axis='y', labelsize=12, colors='#333333')

        # Ajouter un arrière-plan légèrement coloré
        ax.set_facecolor('#F5F5F5')
        self.figure.patch.set_facecolor('#F5F5F5')

        # Redessiner le canvas
        self.canvas.draw()

    def charger_donnees(self):
        """Charge les données dans la liste et met à jour le graphique."""
        self.list_widget.clear()  # Réinitialiser la liste

        # Grouper les étudiants par matière
        groupes_par_matiere = self.data_manager.df.groupby('Matière')

        for matiere, groupe in groupes_par_matiere:
            # Ajouter un en-tête pour la matière
            item_matiere = QListWidgetItem(f" {matiere}")
            item_matiere.setFlags(item_matiere.flags() & ~Qt.ItemIsSelectable & ~Qt.ItemIsEnabled)  # Rendre l'élément non sélectionnable
            item_matiere.setBackground(Qt.lightGray)  # Couleur de fond pour l'en-tête
            item_matiere.setFont(QFont("Arial", 12, QFont.Bold))  # Police en gras
            self.list_widget.addItem(item_matiere)

            # Ajouter les étudiants de cette matière
            for _, row in groupe.iterrows():
                item = QListWidgetItem()
                widget = QWidget()

                # Créer un layout horizontal pour organiser les informations et les boutons
                layout = QHBoxLayout(widget)
                layout.setContentsMargins(10, 10, 10, 10)  # Réduire les marges autour du contenu
                layout.setSpacing(10)  # Réduire l'espacement entre les éléments

                # Ajouter les informations de l'étudiant
                label = QLabel(f"{row['Nom']} {row['Prénom']} --> {row['Note']}")
                label.setStyleSheet("font-size: 14px;")  # Taille de la police
                layout.addWidget(label)

                # Ajouter un espaceur pour pousser les boutons à droite
                spacer = QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum)
                layout.addItem(spacer)

                # Bouton Modifier
                btn_modifier = QPushButton()
                btn_modifier.setIcon(self.edit_icon)
                btn_modifier.setToolTip("Modifier")  # Infobulle
                btn_modifier.clicked.connect(lambda _, id=row['ID']: self.modifier_etudiant(id))
                btn_modifier.setStyleSheet("""
                    QPushButton {
                        background-color: transparent;
                        border: none;
                        padding: 6px;
                    }
                    QPushButton:hover {
                        background-color: rgba(69, 3, 70, 0.1);
                        border-radius: 8px;
                    }
                """)
                layout.addWidget(btn_modifier)

                # Bouton Supprimer
                btn_supprimer = QPushButton()
                btn_supprimer.setIcon(self.delete_icon)
                btn_supprimer.setToolTip("Supprimer")  # Infobulle
                btn_supprimer.clicked.connect(lambda _, id=row['ID']: self.confirmer_suppression(id))  # Appeler la méthode de confirmation
                btn_supprimer.setStyleSheet("""
                    QPushButton {
                        background-color: transparent;
                        border: none;
                        padding: 6px;
                    }
                    QPushButton:hover {
                        background-color: rgba(255, 82, 82, 0.1);
                        border-radius: 8px;
                    }
                """)
                layout.addWidget(btn_supprimer)

                # Définir la hauteur de l'élément
                item.setSizeHint(QSize(widget.sizeHint().width(), 70))  # Hauteur fixe de 70 pixels

                # Ajouter le widget à l'élément de la liste
                self.list_widget.addItem(item)
                self.list_widget.setItemWidget(item, widget)

        # Mettre à jour le graphique
        self.mettre_a_jour_graphique()

    def ajouter_etudiant(self):
        """Ouvre une fenêtre modale pour ajouter un étudiant."""
        formulaire = FormulaireEtudiant(self)
        if formulaire.exec_() == QDialog.Accepted:
            try:
                data = formulaire.get_data()
                self.data_manager.ajouter_etudiant(data["Nom"], data["Prénom"], data["Email"], data["Matière"], data["Note"])
                self.data_manager.recharger_donnees()
                self.charger_donnees()
                QMessageBox.information(self, "Succès", "Étudiant ajouté avec succès !")
            except ValueError as e:
                QMessageBox.warning(self, "Erreur", str(e))

    def modifier_etudiant(self, id_etudiant):
        """Ouvre une fenêtre modale pour modifier un étudiant."""
        etudiant = self.data_manager.df[self.data_manager.df['ID'] == id_etudiant].iloc[0]

        # Ouvrir la fenêtre de modification
        formulaire = FormulaireEtudiant(self, etudiant)
        if formulaire.exec_() == QDialog.Accepted:
            data = formulaire.get_data()
            # Mettre à jour l'étudiant via DataManager
            self.data_manager.modifier_etudiant(id_etudiant, data["Nom"], data["Prénom"], data["Email"], data["Matière"], data["Note"])
            # Recharger les données dans la liste
            self.data_manager.recharger_donnees()
            self.charger_donnees()
            QMessageBox.information(self, "Succès", "Étudiant modifié avec succès !")

    def confirmer_suppression(self, id_etudiant):
        """Affiche une boîte de dialogue de confirmation avant de supprimer un étudiant."""
        # Récupérer les informations de l'étudiant
        etudiant = self.data_manager.df[self.data_manager.df['ID'] == id_etudiant].iloc[0]
        nom_complet = f"{etudiant['Nom']} {etudiant['Prénom']}"
        message = f"Êtes-vous sûr de vouloir supprimer l'étudiant {nom_complet} ?"

        # Créer et afficher la boîte de dialogue personnalisée
        dialog = ConfirmationDialog(self, message)
        if dialog.exec_() == QDialog.Accepted:
            self.supprimer_etudiant(id_etudiant)

    def supprimer_etudiant(self, id_etudiant):
        """Supprime l'étudiant sélectionné."""
        # Supprimer l'étudiant via DataManager
        self.data_manager.supprimer_etudiant(id_etudiant)
        # Recharger les données dans la liste
        self.data_manager.recharger_donnees()
        self.charger_donnees()
        QMessageBox.information(self, "Succès", "Étudiant supprimé avec succès !")

    def rechercher_etudiant(self):
        """Recherche un étudiant par nom."""
        nom_recherche = self.recherche_input.text().strip()
        if nom_recherche:
            resultats = self.data_manager.rechercher_etudiant(nom_recherche)
            if not resultats.empty:
                self.list_widget.clear()
                for _, row in resultats.iterrows():
                    item = QListWidgetItem()
                    widget = QWidget()

                    # Créer un layout horizontal pour organiser les informations et les boutons
                    layout = QHBoxLayout(widget)
                    layout.setContentsMargins(10, 10, 10, 10)  # Réduire les marges autour du contenu
                    layout.setSpacing(10)  # Réduire l'espacement entre les éléments

                    # Ajouter les informations de l'étudiant
                    label = QLabel(f"{row['Nom']} {row['Prénom']} - {row['Matière']} ({row['Note']})")
                    label.setStyleSheet("font-size: 14px;")  # Taille de la police
                    layout.addWidget(label)

                    # Ajouter un espaceur pour pousser les boutons à droite
                    spacer = QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum)
                    layout.addItem(spacer)

                    # Bouton Modifier
                    btn_modifier = QPushButton()
                    btn_modifier.setIcon(self.edit_icon)
                    btn_modifier.setToolTip("Modifier")  # Infobulle
                    btn_modifier.clicked.connect(lambda _, id=row['ID']: self.modifier_etudiant(id))
                    btn_modifier.setStyleSheet("""
                        QPushButton {
                            background-color: transparent;
                            border: none;
                            padding: 6px;
                        }
                        QPushButton:hover {
                            background-color: rgba(69, 3, 70, 0.1);
                            border-radius: 8px;
                        }
                    """)
                    layout.addWidget(btn_modifier)

                    # Bouton Supprimer
                    btn_supprimer = QPushButton()
                    btn_supprimer.setIcon(self.delete_icon)
                    btn_supprimer.setToolTip("Supprimer")  # Infobulle
                    btn_supprimer.clicked.connect(lambda _, id=row['ID']: self.supprimer_etudiant(id))
                    btn_supprimer.setStyleSheet("""
                        QPushButton {
                            background-color: transparent;
                            border: none;
                            padding: 6px;
                        }
                        QPushButton:hover {
                            background-color: rgba(255, 82, 82, 0.1);
                            border-radius: 8px;
                        }
                    """)
                    layout.addWidget(btn_supprimer)

                    # Définir la hauteur de l'élément
                    item.setSizeHint(QSize(widget.sizeHint().width(), 70))  # Hauteur fixe de 70 pixels

                    # Ajouter le widget à l'élément de la liste
                    self.list_widget.addItem(item)
                    self.list_widget.setItemWidget(item, widget)
            else:
                QMessageBox.information(self, "Recherche", "Aucun étudiant trouvé.")
        else:
            # Si le champ de recherche est vide, recharger toutes les données
            self.charger_donnees()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    data_manager = DataManager("data/etudiants.csv")
    window = MainWindow(data_manager)
    window.show()
    sys.exit(app.exec_())