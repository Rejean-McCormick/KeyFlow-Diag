# LevelUpDiag — KeyFlow 0.1.0

Adaptation autonome du cadre LevelUpDiag fourni par le propriétaire, sans
campagnes Orgo, base de données ou intégrations distantes. Le dossier doit
rester séparé du dépôt KeyFlow. Les rapports sont conservés dans
`.levelupdiag/runs/` de cette application.

Windows : double-cliquer `RUN_KEYFLOW_DIAG.bat` (Python 3.10+ avec Tkinter).
Le chemin par défaut pointe vers le checkout KeyFlow : `C:\mycode\KeyFlow\KeyFlow`.
Choisir un autre dossier si nécessaire. Node.js 20+ est requis pour le profil
standard, sans npm install.

CLI :
```powershell
python levelupdiag.py --target "C:\mycode\KeyFlow\KeyFlow" run baseline
python levelupdiag.py --target "C:\mycode\KeyFlow\KeyFlow" run standard
```

- baseline : intégrité, contexte, inventaire, hygiène, outillage, heuristiques
  de secrets, présence documentaire.
- standard : baseline, contrat des sources du candidat, exécution réelle des
  tests du moteur et smoke test HTTP sur un port loopback éphémère. Le serveur
  de test est arrêté. Aucun accès à une base de données, aucun déploiement,
  aucune installation de dépendances, aucun reset ni restauration automatique.
- La campagne exécute le code de test et le launcher du dépôt sélectionné :
  utiliser un checkout de confiance. LevelUpDiag n'est pas une sandbox.
- PASS ne signifie ni certification, ni navigateur qualifié, ni sécurité
  production. WARN indique notamment un risque ou une preuve limitée ;
  un prérequis absent bloque les preuves requises.
