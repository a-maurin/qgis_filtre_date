from datetime import datetime
import os
import re

from qgis.core import QgsProject
from qgis.utils import iface as qgis_iface
from qgis.PyQt.QtCore import QCoreApplication
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import (
    QAction,
    QInputDialog,
    QMessageBox,
    QDialog,
    QVBoxLayout,
    QListWidget,
    QPushButton,
    QListWidgetItem,
)


def detecter_format_date(valeur_date):
    """
    Détecte le format de date parmi quelques formats courants.
    """
    if isinstance(valeur_date, str):
        if re.match(r"^\d{4}-\d{2}-\d{2}$", valeur_date):
            return "AAAA-MM-JJ"
        elif re.match(r"^\d{2}/\d{2}/\d{4}$", valeur_date):
            return "JJ/MM/AAAA"
        elif re.match(r"^\d{2}-\d{2}-\d{4} \d{2}:\d{2}:\d{2}$", valeur_date):
            return "JJ-MM-AAAA HH:MM:SS"
    return None


def est_champ_date_valide(couche, champ_nom):
    """
    Vérifie si le champ contient des valeurs de date valides.
    """
    format_date = None
    for feature in couche.getFeatures():
        valeur = feature[champ_nom]
        if valeur:
            format_date = detecter_format_date(str(valeur))
            if format_date:
                return True, format_date
    return False, None


def filtrer_couches_par_periode(iface):
    """
    Affiche une boîte de dialogue permettant de filtrer plusieurs couches
    en fonction d'une période temporelle.
    """
    # Récupérer toutes les couches vectorielles du projet
    couches = [
        couche
        for couche in QgsProject.instance().mapLayers().values()
        if couche.type() == 0  # 0 = couche vectorielle
    ]

    if not couches:
        QMessageBox.warning(
            iface.mainWindow(),
            "Avertissement",
            "Aucune couche vectorielle trouvée dans le projet.",
        )
        return

    # Créer une boîte de dialogue personnalisée pour sélectionner plusieurs couches
    dialog = QDialog(iface.mainWindow())
    dialog.setWindowTitle("Sélection des couches")
    layout = QVBoxLayout(dialog)

    list_widget = QListWidget()
    for couche in couches:
        item = QListWidgetItem(couche.name())
        item.setCheckState(2)  # 2 = coché
        list_widget.addItem(item)
    layout.addWidget(list_widget)

    ok_button = QPushButton("OK")
    ok_button.clicked.connect(dialog.accept)
    layout.addWidget(ok_button)

    if not dialog.exec_():
        return

    # Récupérer les couches sélectionnées
    couches_a_filtrer = []
    for i in range(list_widget.count()):
        item = list_widget.item(i)
        if item.checkState() == 2:  # 2 = coché
            couches_a_filtrer.append(item.text())

    if not couches_a_filtrer:
        return

    # Demander les dates de début et de fin
    date_debut_str, ok_debut = QInputDialog.getText(
        iface.mainWindow(),
        "Date de début",
        "Entrez la date de début (format : AAAA-MM-JJ, laisser vide pour supprimer les filtres) :",
    )
    if not ok_debut:
        return

    date_fin_str, ok_fin = QInputDialog.getText(
        iface.mainWindow(),
        "Date de fin",
        "Entrez la date de fin (format : AAAA-MM-JJ, laisser vide pour supprimer les filtres) :",
    )
    if not ok_fin:
        return

    date_debut_str = date_debut_str.strip()
    date_fin_str = date_fin_str.strip()

    # Si les deux dates sont vides, on supprime simplement les filtres existants
    if date_debut_str == "" and date_fin_str == "":
        for nom_couche in couches_a_filtrer:
            couche = QgsProject.instance().mapLayersByName(nom_couche)[0]
            couche.setSubsetString("")
            iface.messageBar().pushMessage(
                "Filtres supprimés",
                f"Les filtres par date ont été supprimés pour la couche '{nom_couche}'.",
            )
        return

    # Sinon, on attend deux dates valides au format AAAA-MM-JJ
    try:
        date_debut = datetime.strptime(date_debut_str, "%Y-%m-%d")
        date_fin = datetime.strptime(date_fin_str, "%Y-%m-%d")
    except ValueError:
        QMessageBox.critical(
            iface.mainWindow(),
            "Erreur",
            "Format de date incorrect. Utilisez le format AAAA-MM-JJ, "
            "ou laissez les deux champs vides pour supprimer les filtres.",
        )
        return

    # Parcourir les couches sélectionnées
    for nom_couche in couches_a_filtrer:
        couche = QgsProject.instance().mapLayersByName(nom_couche)[0]

        # Identifier les champs potentiellement de type date ou texte contenant des dates
        champs_date = []
        for champ in couche.fields():
            if champ.isDateOrTime():
                champs_date.append(champ.name())
            elif champ.typeName() == "String" and (
                "date" in champ.name().lower() or "dt" in champ.name().lower()
            ):
                est_valide, _ = est_champ_date_valide(couche, champ.name())
                if est_valide:
                    champs_date.append(champ.name())

        if not champs_date:
            iface.messageBar().pushMessage(
                "Aucun champ de date valide trouvé",
                f"Couche '{nom_couche}' ignorée.",
                level=Qgis.Warning if "Qgis" in globals() else 1,
            )
            continue

        # Prendre uniquement le premier champ de date valide
        champ_date = champs_date[0]

        # Déterminer le format de date pour les champs de type texte
        format_date = None
        champ_index = couche.fields().indexFromName(champ_date)
        champ_def = couche.fields()[champ_index]
        if champ_def.typeName() == "String":
            _, format_date = est_champ_date_valide(couche, champ_date)

        # Construire l'expression de filtre en fonction du type de champ et du format
        if champ_def.isDateOrTime():
            expression = (
                f'"{champ_date}" >= \'{date_debut_str}\' '
                f'AND "{champ_date}" <= \'{date_fin_str}\''
            )
        elif format_date == "AAAA-MM-JJ":
            expression = (
                f'"{champ_date}" >= \'{date_debut_str}\' '
                f'AND "{champ_date}" <= \'{date_fin_str}\''
            )
        elif format_date == "JJ/MM/AAAA":
            date_debut_formatee = date_debut.strftime("%d/%m/%Y")
            date_fin_formatee = date_fin.strftime("%d/%m/%Y")
            expression = (
                f'"{champ_date}" >= \'{date_debut_formatee}\' '
                f'AND "{champ_date}" <= \'{date_fin_formatee}\''
            )
        elif format_date == "JJ-MM-AAAA HH:MM:SS":
            date_debut_formatee = date_debut.strftime("%d-%m-%Y 00:00:00")
            date_fin_formatee = date_fin.strftime("%d-%m-%Y 23:59:59")
            expression = (
                f'"{champ_date}" >= \'{date_debut_formatee}\' '
                f'AND "{champ_date}" <= \'{date_fin_formatee}\''
            )
        else:
            iface.messageBar().pushMessage(
                "Format de date non géré",
                f"Couche '{nom_couche}', champ '{champ_date}' ignoré.",
                level=Qgis.Warning if "Qgis" in globals() else 1,
            )
            continue

        # Appliquer le filtre
        couche.setSubsetString(expression)
        iface.messageBar().pushMessage(
            "Filtre appliqué",
            (
                f"Couche '{nom_couche}' filtrée sur le champ "
                f"'{champ_date}' entre {date_debut_str} et {date_fin_str}"
            ),
        )


class FiltreDatePlugin:
    """
    Plugin QGIS pour filtrer plusieurs couches vectorielles
    sur une période de dates.
    """

    def __init__(self, iface=None):
        self.iface = iface or qgis_iface
        self.action = None

    def tr(self, message):
        return QCoreApplication.translate("FiltreDatePlugin", message)

    def initGui(self):
        icon_path = os.path.join(os.path.dirname(__file__), "calendar.svg")
        icon = QIcon(icon_path)

        self.action = QAction(icon, self.tr("Filtrer les couches par période"), self.iface.mainWindow())
        self.action.triggered.connect(self.run)

        self.iface.addPluginToMenu(self.tr("&Filtre par date"), self.action)
        self.iface.addToolBarIcon(self.action)

    def unload(self):
        if self.action is not None:
            self.iface.removePluginMenu(self.tr("&Filtre par date"), self.action)
            self.iface.removeToolBarIcon(self.action)

    def run(self):
        filtrer_couches_par_periode(self.iface)

