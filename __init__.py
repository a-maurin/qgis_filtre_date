from .filtre_date_plugin import FiltreDatePlugin


def classFactory(iface):
    """
    Point d'entrée du plugin pour QGIS.
    """
    return FiltreDatePlugin(iface)

