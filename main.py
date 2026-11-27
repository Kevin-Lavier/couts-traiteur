"""Coûts Traiteur — petit logiciel Windows (pywebview).

Les données sont enregistrées dans le dossier du logiciel :
  donnees.json            -> toutes les données (ingrédients, recettes, prestations)
  sauvegardes/            -> une copie de secours par jour (les 90 dernières)
"""
import json
import os
import sys
from datetime import date

APP_NAME = "Coûts Traiteur"


def resource_dir():
    """Dossier des fichiers embarqués (interface HTML)."""
    if getattr(sys, "frozen", False):
        return getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def data_dir():
    """Dossier des données : à côté du .exe ; sinon dans AppData si ce dossier est en lecture seule."""
    base = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
    try:
        test = os.path.join(base, ".test_ecriture")
        with open(test, "w", encoding="utf-8") as f:
            f.write("ok")
        os.remove(test)
        return base
    except OSError:
        alt = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "CoutsTraiteur")
        os.makedirs(alt, exist_ok=True)
        return alt


def write_atomic(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


class Api:
    """Fonctions appelées depuis l'interface (window.pywebview.api.*)."""

    def __init__(self, folder):
        self.folder = folder
        self.file = os.path.join(folder, "donnees.json")
        self.backups = os.path.join(folder, "sauvegardes")
        self.window = None

    def load(self):
        if not os.path.exists(self.file):
            return None
        with open(self.file, encoding="utf-8") as f:
            text = f.read()
        json.loads(text)  # vérifie que le fichier est lisible
        return text

    def save(self, text):
        data = json.loads(text)
        if not all(isinstance(data.get(k), list) for k in ("ing", "rec", "pre")):
            raise ValueError("données invalides")
        pretty = json.dumps(data, ensure_ascii=False, indent=1)
        write_atomic(self.file, pretty)
        os.makedirs(self.backups, exist_ok=True)
        write_atomic(os.path.join(self.backups, f"donnees-{date.today().isoformat()}.json"), pretty)
        old = sorted(n for n in os.listdir(self.backups) if n.startswith("donnees-") and n.endswith(".json"))
        for name in old[:-90]:
            try:
                os.remove(os.path.join(self.backups, name))
            except OSError:
                pass
        return True

    def export_copy(self, text):
        import webview
        kind = getattr(getattr(webview, "FileDialog", None), "SAVE", None) or webview.SAVE_DIALOG
        res = self.window.create_file_dialog(
            kind,
            save_filename=f"couts-traiteur-copie-{date.today().isoformat()}.json",
            file_types=("Fichier de données (*.json)",),
        )
        if not res:
            return ""
        path = res if isinstance(res, str) else res[0]
        if not path.lower().endswith(".json"):
            path += ".json"
        write_atomic(path, text)
        return path

    def import_copy(self):
        import webview
        kind = getattr(getattr(webview, "FileDialog", None), "OPEN", None) or webview.OPEN_DIALOG
        res = self.window.create_file_dialog(kind, file_types=("Fichier de données (*.json)",))
        if not res:
            return ""
        path = res if isinstance(res, str) else res[0]
        with open(path, encoding="utf-8") as f:
            return f.read()


def main():
    import webview

    api = Api(data_dir())
    window = webview.create_window(
        APP_NAME,
        os.path.join(resource_dir(), "app", "index.html"),
        js_api=api,
        width=1280,
        height=860,
        min_size=(900, 600),
        text_select=True,
    )
    api.window = window
    webview.start(private_mode=False)


if __name__ == "__main__":
    main()
