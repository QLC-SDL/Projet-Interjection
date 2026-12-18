# Outil d'extraction des interjections du corpus ESLO

Nous avons élaboré un script qui permet d'extraire l'ensemble des interjections du corpus ESLO à partir des transcription disponibles sur les sites comme Cocoon et Ortolang.

Le code permet d'extraire une interjection:

* Isolée de tout contexte avec une marge de 0.4 pour la rendre audible
* Au sein d'un segment établi par un annotateur
* Dans un contexte plus grand, soit une marge de 15sec avant l'interjection et 15sec après

## Déroulement du traitement
```
Dossier contenants un ensemble de transcription + Dossier Contenant un ensemble de fichier audio
|
| Localisation d'un segment contenant une annotation
|
--> Création automatique du dossier "Segments en contexte"
--> Création automatique du dossier "Segments" dans lequel se trouve l'ensemble des segment contenant des interjections
    |
    | Utilisation du Montréal Forced Aligner pour créer un segment ciblant précisément l'interjection 
    |
    --> Création de l'index align qui renseigne le timecode de l'interjection isolé
    |
    |
    --> Création automatique du dossier interjection_cible qui contient chaque interjection isolée avec une marge de 0.4 sec
```
## Outils

| **Python** | langage du projet | 3.13 |
| **Montréal Forced Aligner** | ciblage de l'interjection dans un segment | 3.4.3 |
| **Praat** (via **Parselmouth**) | découpage des segments | Parselmouth 0.4.7 (Praat 6.1.38) |

Le reste des outils font partie des bibliothèque de base Python.

## Installation

### Montréal Forced Aligner
L’exécution du code nécessite la création d'un environnement MFA
Les étapes de l'installation y sont détaillés dans le lien suivant:
[Guide d'installation du Montréal Forced aligner](https://montreal-forced-aligner.readthedocs.io/en/latest/installation.html)
Le dictionnaire Français est également à intaller comme indiquer dans la documentation suivante:
[French MFA dictionary v2.0.0](https://mfa-models.readthedocs.io/en/latest/dictionary/French/French%20MFA%20dictionary%20v2_0_0.html)

### Parselmouth
Ouvrir le terminal (PowerShell, Invite de commandes) et coller la ligne ci-dessous
```bash
pip install praat-parselmouth
```
Dans le cas d'une utilisation de Spyder, copié la ligne suivante dans Anaconda Prompt
```bash
conda install -c conda-forge praat-parselmouth
```

## Utilisation

Pour fonctionner le code nécessite de rentrer manuellement le chemin de deux dossiers, l'un contenant l'ensemble des transcriptions, l'autre l'ensemble des fichiers audios.

Le chemin du dossier des transcriptions est a renseigné :
***ligne 63*** dans la variable **"dossier"**
***ligne 79*** dans la variable **"TRS"**

Le chemin du dossier des enregistrements est à renseigné :
***ligne 81*** dans la variable **"WAV"**

Le script créera automatiquement les dossier "segments", "segments_en_contexte", "aligne" et "interjection_cible", attention à ce que votre espace de stockage puisse recevoir l'ensemble des fichiers qui vont être crées.

**!! LES FICHIERS AUDIOS ET LES TRANSCRIPTIONS DOIVENT CORRESPONDRE !!**
Si le dossier de transcription contient "ESLO2_REPAS_1023_C" mais que l'enregistrement "ESLO2_REPAS_1023" n'est pas présent dans le dossier des audios l'extraction rencontrera une erreur.

### Modifications des interjections ciblés

Si vous souhaitez modifier les interjections à cibler, il vous suffit de modifier l'expression régulière ligne 37
Attention à ce que l'interjection ajouté fasse bien partie des interjections indiquées à la page 38 du [guide d'annotation ESLO](https://api.nakala.fr/embed/10.34847/nkl.47530wys/0d3fa8b1f46fc71ce277697e40ea641180ab8a44) 

## Obtenir d'autres fichiers ESLO

Pour téléchargé des fichiers ESLO il est possible d'aller sur Cocoon pour avoir accès à [ESLO1](https://cocoon.huma-num.fr/exist/crdo/search2.xql?lang=fr&collection=http%3A%2F%2Fcocoon.huma-num.fr%2Fpub%2FCOLLECTION_cocoon-a2122bda-ca53-3bfd-8605-cd644967c300) et [ESLO2](https://cocoon.huma-num.fr/exist/crdo/search2.xql?lang=fr&collection=http%3A%2F%2Fcocoon.huma-num.fr%2Fpub%2FCOLLECTION_cocoon-9d359d67-480c-3eb5-85f4-0f63f7d22581)

Téléchargez le fichier XML/Transcriber et le fichier audio correspondant, et ajouter les dans vos dossier contenants vos transcription et vos fichiers audios.
