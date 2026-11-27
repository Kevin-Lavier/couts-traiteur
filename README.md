# Coûts Traiteur

Petit logiciel Windows pour calculer les coûts d'un traiteur : prix d'achat, prix de revient et prix de vente, par prestation et par personne, avec la liste de courses.

- `app/index.html` : l'interface (HTML/CSS/JS, sans dépendance)
- `main.py` : la fenêtre (pywebview) et l'enregistrement dans `donnees.json`, à côté du `.exe`
- `.github/workflows/build-windows.yml` : fabrique le dossier Windows (PyInstaller, onedir) à chaque push sur `main`

Télécharger le build : onglet **Actions** → dernier run → artefact **Couts-Traiteur-Windows**.

Lancer en local (Mac/Linux, pour tester) : `pip install -r requirements.txt && python main.py`
