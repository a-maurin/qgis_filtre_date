## FiltreDate – Plugin QGIS

**FiltreDate** est un plugin QGIS qui permet de filtrer plusieurs couches vectorielles en fonction d’une période de dates.  
Il détecte automatiquement certains formats de dates dans les champs (dont `AAAA-MM-JJ`, `JJ/MM/AAAA`, `JJ-MM-AAAA HH:MM:SS`) et applique un filtre attributaire sur le champ de date le plus pertinent trouvé.

### Installation

- **Depuis les sources** :
  - Copier le dossier `qgis_filtre_date` (ou le contenu de ce dépôt) dans le répertoire des plugins utilisateur de QGIS :
    - Sous Windows : `C:\Users\<votre_utilisateur>\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\`
  - Redémarrer QGIS.
  - Activer le plugin via le menu `Extensions` → `Gérer et installer les extensions…`.

- **Depuis le dépôt officiel des plugins QGIS** (lorsqu’il sera publié) :
  - Ouvrir `Extensions` → `Gérer et installer les extensions…`.
  - Onglet **Tous** ou **Non installé**.
  - Rechercher `FiltreDate`.
  - Cliquer sur **Installer le plugin**.

### Utilisation

- Charger votre projet avec les couches vectorielles contenant un champ de date (ou un champ texte avec des dates).
- Dans le menu `Extensions`, choisir **Filtre par date → Filtrer les couches par période**.
- Sélectionner les couches à filtrer dans la boîte de dialogue.
- Saisir la **date de début** et la **date de fin** au format `AAAA-MM-JJ`.
- Le plugin applique automatiquement un filtre sur la première colonne de type date (ou chaîne de caractères contenant des dates valides) trouvée pour chaque couche sélectionnée.

### Captures d’écran

Ajoutez ici vos captures d’écran une fois le plugin installé, par exemple :

- `images/filtredate_menu.png` : entrée de menu dans QGIS.
- `images/filtredate_dialog.png` : boîte de dialogue de sélection des couches et des dates.

### Licence

Ce plugin est distribué sous licence **Apache License 2.0**.  
Voir le fichier `LICENSE` pour le texte complet de la licence.

## Contact

- **Auteur** : Aguirre MAURIN  
- **Service** : Service départemental de la Côte-d'Or – Office Français de la Biodiversité  
- **Courriel** : aguirre.maurin@ofb.gouv.fr

