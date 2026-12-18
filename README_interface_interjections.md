# Catalogue acoustique des interjections du corpus ESLO

Cet outil construit automatiquement un catalogue acoustique des interjections d'enregistrements du corpus ESLO, ainsi qu'une interface web pour le consulter. Il a été conçu pour être réutilisé de façon autonome : avec le code et les fichiers d'entrée, on peut l'appliquer à de nouveaux enregistrements ou à d'autres interjections, sans modifier le code.

Pour chaque occurrence, le catalogue permet :

* l'écoute de l'interjection seule, du segment et du contexte
* des mesures acoustiques : durée, contour de F0, F0 et intensité comparées à la voix habituelle du locuteur, qualité de voix
* les métadonnées ESLO de l'enregistrement et du locuteur

Une interface de consultation permet la recherche, le filtrage, le tri et l'écoute.

## Étapes de traitement

```
Enregistrements ESLO (.wav) + transcriptions
        │
        ▼  Extraction des segments qui contiennent une interjection (script Python de l'équipe)
segments/  (.wav + .txt)
        │
        ▼  Alignement forcé (Montreal Forced Aligner)
aligne/  (TextGrid : niveaux « words » et « phones »)
        │
        ▼  Découpage de chaque interjection avec 0,4 s avant et après (script Python de l'équipe)
interjection_cible/  (+ segment_en_contexte/)
        │
        ▼  Analyse acoustique, métadonnées, z-scores (notebook Jupyter)
catalogue_interjections.csv
        │
        ▼  Interface de consultation (interface.ipynb)
interface_interjections.html
```

## Outils utilisés

|Outil|Rôle|Version utilisée|
|-|-|-|
|**Python**|langage du projet|3.13|
|**Jupyter Notebook**|exécution pas à pas du code|—|
|**Praat** (via **Parselmouth**)|toutes les analyses acoustiques (F0, intensité, HNR, jitter, shimmer, formants, spectrogrammes)|Parselmouth 0.4.7 (Praat 6.1.38)|
|**pandas**|tableaux de données, fusion des métadonnées, export CSV|—|
|**NumPy**|calculs (niveaux en dB, corrélation par FFT, z-scores)|—|
|**Matplotlib**|graphiques et spectrogrammes|3.11.2|
|**scikit-learn**|regroupements automatiques (k-means)|1.10.0|
|**ipywidgets**|menus interactifs dans Jupyter|—|
|**HTML / CSS / JavaScript**|page de consultation produite par `interface.ipynb`|—|

Bibliothèques standard de Python utilisées : `os`, `glob`, `shutil`, `pathlib`, `json`, `urllib`.

## Données d'entrée

L'outil a besoin de :

* **quatre dossiers de fichiers** : `interjection_cible`, `segments`, `aligne` et `segment_en_contexte`. Les fichiers d'une même occurrence doivent porter le même code (voir « Hiérarchie des dossiers »)
* **deux fichiers de métadonnées d'ESLO** :

  * `metadata_enregistrement_2025.csv` : durée, participants, modalité, qualité acoustique, type de discours, remarques
  * `metadata_locuteur_2025.csv` : sexe, année de naissance, tranche d'âge, niveau d'études, profession, langues

**Nota :** les fichiers audio et les TextGrid ne sont pas déposés dans ce dépôt, car ils sont trop lourds et ESLO ne permet pas de les rediffuser. 

Pour reproduire l'analyse, il faut placer les quatre dossiers `interjection_cible`, `segments`, `aligne` et `segment_en_contexte` à côté du notebook.

## Hiérarchie des dossiers

```
projet/
├── README.md
├── interjections.ipynb                    notebook principal
├── interface.ipynb                        génération de l'interface de consultation
├── metadata_enregistrement_2025.csv       métadonnées ESLO des enregistrements
├── metadata_locuteur_2025.csv             métadonnées ESLO des locuteurs
│
├── interjection_cible/      extraits de l'équipe : interjection ± 0,4 s       (non déposé)
├── segments/                segments : .wav + .txt (texte du segment)         (non déposé)
├── aligne/                  TextGrid produits par MFA                         (non déposé)
├── segment_en_contexte/     interjection dans son contexte (.wav)             (non déposé)
│
└── produits par le notebook :
    ├── interjection_exacte/         interjection découpée sur le bon micro
    ├── spectrogrammes/              images des spectrogrammes de l'interface
    ├── catalogue_interjections.csv
    └── interface_interjections.html
```

Les fichiers d'une même occurrence partagent le même code, par exemple `ESLO2_ENT_1001_0001` :
`interjection_cible/interjection_ESLO2_ENT_1001_0001.wav`, `segments/ESLO2_ENT_1001_0001.wav`, `segments/ESLO2_ENT_1001_0001.txt`, `aligne/ESLO2_ENT_1001_0001.TextGrid`, `segment_en_contexte/ESLO2_ENT_1001_0001.wav`.

## Installation

```bash
python -m pip install praat-parselmouth pandas numpy matplotlib scikit-learn ipywidgets notebook
python -m notebook
```

Sous Windows, il faut lancer ces commandes dans PowerShell, depuis le dossier du projet.

## Utilisation

Ouvrir `interjections.ipynb` dans Jupyter, puis lancer toutes les cellules (**Run → Run All Cells**). Les étapes 5 et 7 peuvent prendre plusieurs minutes. Le fichier `interface.ipynb` doit se trouver dans le même dossier : le notebook principal l'exécute lui-même à l'étape 13.

|Étape|Ce qu'elle fait|
|-|-|
|1–4|Importation des bibliothèques, choix des dossiers, récupération automatique des fichiers ESLO et de `interface.ipynb`, définition des fonctions : chercher les fichiers, placer l'extrait dans le segment, trouver le mot dans le TextGrid, effectuer les mesures acoustiques|
|5|Analyse acoustique de toutes les interjections de la liste `INTERJECTIONS`|
|6|Nombre d'occurrences de chaque forme|
|7|Découpage de l'interjection exacte sur le micro du locuteur|
|8|`verifier(numero)` : écouter l'interjection, l'extrait de l'équipe, le segment, puis chaque micro séparément|
|9|Métadonnées de l'enregistrement|
|10|Métadonnées du locuteur|
|10 bis|Qui parle : le témoin ou l'enquêteur|
|11|Demi-tons et z-scores|
|12|Moyennes par forme, comparaison femmes / hommes|
|13|Création de l'interface web `interface_interjections.html` et export de `catalogue_interjections.csv`|
|14|Interface dans Jupyter|
|15–16|Graphiques et regroupements (k-means)|

Pour ouvrir l'interface web, il faut faire un double-clic sur `interface_interjections.html`.

**Attention :** le fichier de l'interface web doit rester dans le même dossier que les fichiers audio.

L'interface permet de :

* alterner entre Hertz et z-score
* rechercher, trier chaque colonne et filtrer par forme, par personne et par rôle (témoin ou enquêteur)
* masquer les interjections signalées par une alerte
* afficher le spectrogramme de chaque interjection avec sa courbe de F0 (un clic sur le spectrogramme lance l'écoute)
* écouter l'interjection, le segment et le contexte
* voir les mesures et les métadonnées, et exporter la sélection au format CSV

## Utiliser sur de nouveaux corpus

1. Placer les fichiers des nouveaux enregistrements dans les quatre dossiers d'entrée, en respectant le code commun à chaque occurrence (par exemple `ESLO2_ENT_1020_0001`).
2. Vérifier que ces enregistrements et leurs locuteurs figurent dans les deux fichiers de métadonnées d'ESLO : sinon, leurs métadonnées resteront vides.
3. La liste `INTERJECTIONS` (étapes 1–4) contient les formes recherchées : `["ah", "oh", "hé", "eh", "hou", "ouh", "ouf"]`. Pour analyser une autre interjection, il suffit de l'y ajouter. Le choix des formes à étudier se fait ensuite dans l'interface, avec les filtres.
4. Relancer toutes les cellules du notebook : le catalogue, les spectrogrammes et la page web sont recréés. Le code de l'interface n'a pas à être modifié.


## Méthode

Les mesures portent sur l'interjection, entre les bornes du TextGrid. Pour les interjections de moins de 0,1 s, la fenêtre de mesure est élargie à 0,1 s, afin que toutes les analyses de Praat puissent être calculées :

* durée : bornes du TextGrid
* F0 moyenne, minimale et maximale
* contour de F0 : 10 points répartis sur l'interjection
* intensité moyenne (dB, moyenne en énergie)
* HNR
* jitter et shimmer locaux (impulsions entre 75 et 600 Hz)
* F1 et F2 au milieu de l'interjection (méthode de Burg)

**Comparaison à la voix habituelle :**

* Par interjection, sur le même micro du fichier de contexte : `f0_zscore = (F0 − F0 moyenne du contexte) / écart-type du contexte`, ainsi que l'écart en demi-tons (`12 × log2(F0 / F0 de référence)`) et le z-score d'intensité.
* Par personne dans l'interface : la plage de F0 est adaptée à chaque locuteur en deux passes (plancher = 0,75 × Q1, plafond = 1,5 × Q3 ; Hirst, 2011). La moyenne et l'écart-type sont calculés sur tous ses contextes. L'excursion de l'interjection est l'écart entre les 10e et 90e centiles de sa F0.
* Par rapport au catalogue entier : colonnes `_z`.

**Alignements à vérifier :** une interjection est signalée quand l'alignement lui donne moins de 50 ms, ou quand elle est plus de 20 dB plus faible que le moment le plus fort de son segment.

**Témoin ou enquêteur :** dans chaque entretien, le micro du témoin est celui qui porte le plus de parole dans les contextes. Une interjection sur l'autre micro est attribuée à l'enquêteur. Ce choix peut être corrigé à la main dans `MICRO_TEMOIN`.

**Lien entre enregistrement et locuteur :** les métadonnées ESLO ne permettent pas de savoir qui parle dans quel enregistrement. Le numéro final du code du témoin correspond au numéro de l'entretien (BV1 → ESLO2_ENT_1001, HF8 → ESLO2_ENT_1008…). Cette correspondance a été vérifiée avec les descriptions d'ESLO.


## Fichier de sortie

`catalogue_interjections.csv` (séparateur `;`, décimales `,`, encodage UTF-8 lisible par Excel) : une ligne par interjection.

|Groupe|Colonnes|
|-|-|
|Identification|`id`, `forme`, `transcription`, `enregistrement`, `micro`, `role`|
|Fichiers|`fichier_isole`, `fichier_isole_equipe`, `fichier_segment`, `fichier_contexte`, `fichier_textgrid`|
|Mesures|`duree`, `f0_moyenne`, `f0_min`, `f0_max`, `f0_point1` à `f0_point10`, `intensite`, `hnr`, `jitter`, `shimmer`, `F1`, `F2`|
|Référence et z-scores|`ref_f0_moyenne`, `ref_f0_ecart_type`, `f0_demitons`, `f0_zscore`, `intensite_zscore`, `f0_point1_z`…, colonnes `_z`|
|Par personne|`personne`, `f0_moy_hz`, `f0_moy_z`, `excursion_hz`, `excursion_z`, `excursion_st`, `voisement`|
|Contrôle|`alignement_douteux`, `ecart_db`|
|Enregistrement|`duree_enregistrement_min`, `nombre_locuteurs`, `modalite`, `qualite_enregistrement`, `type_discours`, `date_enregistrement`, `remarques_eslo`|
|Locuteur|`identifiant_locuteur`, `genre`, `age`, `tranche_age`, `niveau_etude`, `profession`, `langues`|
