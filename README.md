# IA CCTV - Système de Surveillance Intelligent

## 📹 Description

IA CCTV est un système de surveillance intelligent basé sur la détection de mouvement en temps réel. Il utilise votre webcam pour détecter automatiquement les mouvements, enregistrer des vidéos et **envoyer un SMS d'alerte** lorsqu'une activité suspecte est détectée.

## ✨ Fonctionnalités

- **Détection de mouvement en temps réel** : Analyse chaque frame pour détecter les changements
- **Enregistrement automatique** : Sauvegarde des vidéos dès qu'un mouvement est détecté
- **Alertes SMS** : Envoi automatique d'un SMS lors d'une détection
- **Graphique en direct** : Visualisation de l'activité de détection
- **Seuil ajustable** : Modification du seuil de sensibilité à la volée
- **Interface visuelle** : Affichage en temps réel avec indicateurs d'alerte

## 🔧 Prérequis

- Python 3.x
- OpenCV (cv2)
- NumPy
- Requests

## 📦 Installation

1. **Cloner ou télécharger le projet**

2. **Installer les dépendances** :
```bash
pip install opencv-python
pip install numpy 
pip install requests
```

3. **Créer le fichier de configuration** `info.json` :
```json
[
    {
        "numero": "+33612345678"
    }
]
```

Remplacez `+33612345678` par votre numéro de téléphone au format international.

## 🚀 Utilisation

### Démarrage du programme

```bash
python IA_CCTV.py
```

### Contrôles clavier

- **`q`** : Quitter le programme
- **`p`** : Augmenter le seuil de détection (+100 pixels)
- **`m`** : Diminuer le seuil de détection (-100 pixels)

### Configuration

Vous pouvez modifier les paramètres dans le fichier `IA_CCTV.py` :

```python
SEUIL_PIXELS = 5000        # Sensibilité de détection (plus bas = plus sensible)
DUREE_VIDEO = 60           # Durée d'enregistrement après détection (secondes)
FRAME_RATE = 15            # Images par seconde pour les vidéos
DOSSIER_VIDEOS = "videos"  # Dossier de sauvegarde des vidéos
```

## 📂 Structure

```
camerasurveillance/
├── IA_CCTV.py              # Programme principal
├── README.md               # Documentation
├── info.json               # Configuration (numéro de téléphone)
└── videos/                 # Dossier des enregistrements (créé automatiquement)
    └── YYYY_MM_DD_HH_MM_SS.avi
```

## 🎯 Comment ça marche ?

1. **Capture vidéo** : Le programme accède à votre webcam (source 0)
2. **Analyse des frames** : Chaque image est comparée à la précédente
3. **Détection** : Si le nombre de pixels modifiés dépasse le seuil, une alerte est déclenchée
4. **Notification SMS** : Un SMS d'alerte est immédiatement envoyé au numéro configuré
5. **Enregistrement** : Une vidéo est sauvegardée pendant 60 secondes après la détection
6. **Graphique** : Un historique visuel montre l'activité en temps réel

### Algorithme de détection

1. Conversion en niveaux de gris
2. Application d'un flou gaussien (réduction du bruit)
3. Différence absolue entre frames
4. Seuillage binaire
5. Comptage des pixels modifiés

## 🎨 Interface

L'interface affiche :
- **Vue caméra** : Flux vidéo en direct
- **Indicateur d'alerte** : "ALERTE" en rouge lors d'une détection
- **Graphique** : Courbe d'activité (vert = normal, rouge = alerte)
- **Informations** : Seuil actuel et nombre de pixels détectés

## 📹 Format des vidéos

- **Format** : AVI (codec DIVX)
- **Nom** : `YYYY_MM_DD_HH_MM_SS.avi`
- **Emplacement** : Dossier `videos/`

## 📱 Alertes SMS

Le système utilise le service **TextBelt** pour l'envoi de SMS.

**Note** : TextBelt offre 1 SMS gratuit par jour par numéro. Pour un usage professionnel ou régulier, vous pouvez :
- Acheter des crédits sur https://textbelt.com
- Remplacer par un autre service SMS (Twilio, etc.)

**Format du numéro** : Utilisez le format international (ex: +33612345678 pour la France)

## ⚙️ Ajustement du seuil

- **Trop de fausses alertes** : Augmentez le seuil (touche `p`)
- **Pas assez de détections** : Diminuez le seuil (touche `m`)
- **Valeur recommandée** : Entre 3000 et 7000 selon l'environnement

## 🐛 Résolution de problèmes

### La caméra ne fonctionne pas
```python
# Essayez de changer la source de caméra dans initialiser_camera()
cap = cv2.VideoCapture(0)  # Essayez 1, 2, etc.
```



**Note** : Ce système est conçu pour un usage domestique. Pour une utilisation professionnelle, des fonctionnalités supplémentaires de sécurité et de fiabilité sont recommandées.
