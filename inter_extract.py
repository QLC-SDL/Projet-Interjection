import re, os
import xml.etree.ElementTree as ET
import parselmouth
from parselmouth.praat import call
import csv
import subprocess
from pathlib import Path

def aligner(corpus_dir,output_dir,model="french_mfa",dictionnaire="mfa"):
    corpus_dir =Path(corpus_dir)
    output_dir= Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(["mfa","align",str(corpus_dir),dictionnaire,model,str(output_dir),"--clean"],check=True)
    
def lire_segments(transcription_path):
    tree= ET.parse(transcription_path)
    segments = []
    for turn in tree.iter("Turn"):
        turn_end = float(turn.get("endTime"))
        courant_debut = float(turn.get("startTime"))
        texte = (turn.text or "").strip()

        for el in turn:
            if el.tag == "Sync":
                nouveau = float(el.get("time"))
                if texte.strip():
                    segments.append((courant_debut, nouveau, texte.strip()))
                courant_debut = nouveau
                texte = (el.tail or "")
            else:
                texte += " " + (el.tail or "")
        if texte.strip():
            segments.append((courant_debut, turn_end, texte.strip()))
    return segments


interjection=r"\bhé\b|\bah\b|\boh\b|\bouf\b|\bhou\b"
# Cette expression peut être modifier selon les interjections à cibler


def trouver_occurrences(segments, mot):
    motif = re.compile(interjection)
    return [(d, f, t, len(motif.findall(t))) for d, f, t in segments if motif.search(t)]

def nettoyer(texte):
    texte = re.sub(r"\[.*?\]|\(.*?\)", " ", texte)
    texte = texte.lower()
    texte = re.sub(r"[^\w'\- ]", " ", texte)
    return re.sub(r"\s+", " ", texte).strip()

exp= re.compile(r"^(ESLO[1-2]_.*_\d{4}\b)")
def indexer(dossier, extension):
  index={}
  for nom in os.listdir(dossier):
    if nom.lower().endswith(extension):
      m = exp.match(nom)
      if m:
        index[m.group(1)]= os.path.join(dossier,nom)
  return index

motif= re.compile(r"^(.*)_C(\.[^.]+)$")

dossier = "/transcription"
#dossier doit contenir le chemin du fichier contenant la transcription

for nom in sorted(os.listdir(dossier)):
    m= motif.match(nom)
    if not m:
        continue
    nouveau= m.group(1)+m.group(2)
    src= os.path.join(dossier,nom)
    dst= os.path.join(dossier,nouveau)
    if os.path.exists(dst):
        print(f"ignoré (existe déjà): {nom} -> {nouveau}")
        continue
    print(f"{nom} -> {nouveau}")
    os.rename(src, dst)

TRS="/transcription"
# TRS doit contenir le chemin du fichier contenant les transcription
WAV="/audio"
# WAV doit contenir le chemin du fichier contenant les fichiers audios

trs_par_key = indexer(TRS, ".trs")
wav_par_key = indexer(WAV, ".wav")

keys= sorted(trs_par_key.keys() & wav_par_key.keys())
CORPUS = [(trs_par_key[k], wav_par_key[k]) for k in keys]

MOT = "interjections"

MARGE_A = 0.0
# Pour assurer le fonctionnement optimal du MFA la marge A 
# ne doit pas être modifiée

MARGE_B = 15.0
# La marge B peut être modifiée selon la quantité de contexte
# sonore souhaitée

SORTIE_A = "segments"
SORTIE_B = "segment_en_contexte"
os.makedirs(SORTIE_A, exist_ok=True)
os.makedirs(SORTIE_B,exist_ok=True)

trs_par_key = indexer(TRS, ".trs")
wav_par_key = indexer(WAV, ".wav")

keys= sorted(trs_par_key.keys() & wav_par_key.keys())
CORPUS = [(trs_par_key[k], wav_par_key[k]) for k in keys]

with open("index.tsv", "w", encoding="utf-8", newline="") as idx_a, \
    open("idex_marge.tsv","w", encoding ="utf-8", newline="") as idx_b:
    wa = csv.writer(idx_a, delimiter="\t")
    wb = csv.writer(idx_b, delimiter="\t")
    wa.writerow(["nom", "wav_source", "offset"])
    wb.writerow(["nom","wav_source","offset"])
    for trs, wav in CORPUS:
        base = os.path.splitext(os.path.basename(trs))[0]
        son = parselmouth.Sound(wav)
        occ = trouver_occurrences(lire_segments(trs), MOT)
        for i, (debut, fin, texte, n) in enumerate(occ, 1):
            texte_net = nettoyer(texte)
            if not texte_net:
                continue
            nom = f"{base}_{i:04d}"
            # Segment pour le MFA
            d = max(0.0, debut - MARGE_A)
            f = min(son.xmax, fin + MARGE_A)
            son.extract_part(d, f, preserve_times=False).save(f"{SORTIE_A}/{nom}.wav", "WAV")
            with open(f"{SORTIE_A}/{nom}.txt", "w", encoding="utf-8") as t:
                t.write(texte_net)
            wa.writerow([nom,wav,f"{d:.4f}"])
            # Segment qui donne le contexte
            d = max(0.0,debut - MARGE_B)
            f = min(son.xmax,fin + MARGE_B)
            son.extract_part(d, f, preserve_times=False).save(f"{SORTIE_B}/{nom}.wav", "WAV")
            wb.writerow([nom, wav, f"{d:.4f}"])

#mfa validate segments french_mfa french_mfa
#mfa align segments french_mfa french_mfa aligne --clean
#   Les deux lignes précédentes servent a vérifier le fonctionnement du
#   MFA, le 1er # vérifie que le modèle french_mfa est implémenté,
#   Le 2nd # est a utilisé en cas d'erreur d'exécution du MFA

aligner("segments","aligne",model="french_mfa",dictionnaire="french_mfa")

os.makedirs("interjection_cible", exist_ok=True)
index = {}
with open("index.tsv", encoding="utf-8") as f:
    for ligne in csv.DictReader(f, delimiter="\t"):
        index[ligne["nom"]] = (ligne["wav_source"], float(ligne["offset"]))
if not index:
    raise RuntimeError("index.tsv est vide, la création de segement doit être relancée")
    
mots_cibles = [mot.replace(r'\b', '') for mot in interjection.split('|')]
MARGE_CIBLE = 0.4
sons = {}
resultats = []
k = 0
print("Entrées dans index.tsv :", len(index))
print("Premières entrées :", list(index.items())[:3])
print("WAV dans segments :", len(list(Path("segments").glob("*.wav"))))
print("TXT dans segments :", len(list(Path("segments").glob("*.txt"))))
print("TextGrid dans aligne :", len(list(Path("aligne").glob("*.TextGrid"))))
for nom, (wav, offset) in index.items():
    chemin_tg = f"aligne/{nom}.TextGrid"
    if not os.path.exists(chemin_tg):   # segment que MFA n'a pas pu aligner
        continue
    tg = parselmouth.read(chemin_tg)

    nb_tiers = call(tg, "Get number of tiers")
    tier = next(i for i in range(1, nb_tiers + 1)
                if call(tg, "Get tier name", i).endswith("words"))
    if wav not in sons:
        sons[wav] = parselmouth.Sound(wav)
    son = sons[wav]
    for i in range(1, call(tg, "Get number of intervals", tier) + 1):
        label_extrait = call(tg, "Get label of interval", tier, i).lower().strip()
        if label_extrait in mots_cibles:
            debut_original = call(tg, "Get start time of interval", tier, i) + offset
            fin_original = call(tg, "Get end time of interval", tier, i) + offset
            d = max(0, debut_original - MARGE_CIBLE)
            f = min(son.xmax, fin_original + MARGE_CIBLE)
            k += 1
            sortie = f"interjection_cible/interjection_{nom}.wav"
            son.extract_part(d, f, preserve_times=False).save(sortie, "WAV")
            resultats.append((sortie, wav, d, f))

with open("interjection_cible/liste.tsv", "w", encoding="utf-8") as out:
    for s, w, d, f in resultats:
        out.write(f"{s}\t{w}\n")
print(k, "occurrences extraites avec marge de 0.4s")