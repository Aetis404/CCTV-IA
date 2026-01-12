"""
IA CCTV - Système de surveillance intelligent par détection de mouvement
Détecte les mouvements via webcam et enregistre automatiquement les vidéos
"""

import os
import time
import numpy as np
import cv2
import requests
import json

with open('info.json') as fichier:
    data = json.load(fichier)[0]

KERNEL_BLUR = 3
SEUIL_DETECTION = 15
SEUIL_PIXELS = 5000
DOSSIER_VIDEOS = "videos"
DUREE_VIDEO = 60
FRAME_RATE = 15

COULEUR_FOND = (100, 100, 100)
COULEUR_TEXTE = (255, 255, 255)
COULEUR_ALERTE = (0, 0, 255)
COULEUR_FIN_ALERTE = (0, 128, 255)

def initialiser_camera(source=0):
    """Initialise la caméra et retourne le premier frame"""
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        print("Erreur: Impossible d'ouvrir la caméra")
        exit(1)
    
    ret, frame = cap.read()
    if not ret:
        print("Erreur: Impossible de lire la caméra")
        exit(1)
    
    return cap, frame

def preparer_dossier_videos(dossier):
    """Crée le dossier de vidéos s'il n'existe pas"""
    if not os.path.exists(dossier):
        os.makedirs(dossier)
        print(f"Dossier '{dossier}' créé")

def envoyer_sms():
    """Envoie un SMS d'alerte"""
    try:
        resp = requests.post('https://textbelt.com/text', {
            'phone': data["numero"],
            'message': 'Un intrus a été détecté ! Veuillez vous connecter à la caméra de surveillance.',
            'key': 'textbelt',
        })
        print(f"SMS envoyé: {resp.json()}")
    except Exception as e:
        print(f"Erreur envoi SMS: {e}")

def detecter_mouvement(frame_reference, frame_actuel, seuil):
    """Détecte le mouvement entre deux frames"""
    gray = cv2.cvtColor(frame_actuel, cv2.COLOR_BGR2GRAY)
    gray_blur = cv2.GaussianBlur(gray, (KERNEL_BLUR, KERNEL_BLUR), 0)
    
    diff = cv2.absdiff(frame_reference, gray_blur)
    _, mask = cv2.threshold(diff, seuil, 255, cv2.THRESH_BINARY)
    
    pixels_changes = int(np.sum(mask) / 255)
    return pixels_changes, gray_blur

def creer_graphique(tab, largeur, hauteur, seuil_pixels):
    """Crée le graphique de détection en temps réel"""
    graph = np.full((hauteur, largeur, 3), COULEUR_FOND, dtype=np.float32)
    ligne_seuil = int(seuil_pixels / 300)
    
    for i in range(largeur):
        couleur = (0, 0, 255) if tab[i] > ligne_seuil else (0, 255, 0)
        cv2.line(graph, (i, hauteur), (i, hauteur - tab[i]), couleur, 1)
    
    cv2.line(graph, (0, hauteur - ligne_seuil), (largeur, hauteur - ligne_seuil), (0, 0, 255), 1)
    return graph

def main():
    print("=== IA CCTV - Démarrage ===")
    
    cap, frame_initial = initialiser_camera(0)
    preparer_dossier_videos(DOSSIER_VIDEOS)
    
    hauteur, largeur, _ = frame_initial.shape
    hauteur_graph = 50
    
    frame_reference = cv2.cvtColor(frame_initial, cv2.COLOR_BGR2GRAY)
    frame_reference = cv2.GaussianBlur(frame_reference, (KERNEL_BLUR, KERNEL_BLUR), 0)
    
    historique = np.zeros(largeur, dtype=np.int32)
    image_affichage = np.zeros((hauteur + hauteur_graph, largeur, 3), dtype=np.uint8)
    video_writer = None
    nom_fichier_video = None
    seuil_pixels = SEUIL_PIXELS
    
    en_alerte = False
    temps_debut_alerte = None
    
    print("Surveillance active. Appuyez sur 'q' pour quitter")
    print("Touches: [p] augmenter seuil | [m] diminuer seuil")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Erreur de lecture caméra")
            break
        
        pixels_changes, frame_blur = detecter_mouvement(frame_reference, frame, SEUIL_DETECTION)
        mouvement_detecte = pixels_changes > seuil_pixels
        
        image_affichage[:hauteur, :, :] = frame
        cv2.rectangle(image_affichage, (0, 0), (largeur, 30), COULEUR_FOND, cv2.FILLED)
        
        if mouvement_detecte and not en_alerte:
            en_alerte = True
            temps_debut_alerte = time.time()
            nom_fichier_video = os.path.join(DOSSIER_VIDEOS, time.strftime("%Y_%m_%d_%H_%M_%S") + ".avi")
            video_writer = cv2.VideoWriter(nom_fichier_video, 
                                          cv2.VideoWriter_fourcc(*'DIVX'), 
                                          FRAME_RATE, 
                                          (largeur, hauteur))
            print(f"ALERTE ! Enregistrement: {nom_fichier_video}")
            envoyer_sms()
        
        if en_alerte:
            cv2.putText(image_affichage, "ALERTE", (largeur - 80, 20), 
                       cv2.FONT_HERSHEY_PLAIN, 1, COULEUR_ALERTE, 2)
            video_writer.write(frame)
            
            if time.time() - temps_debut_alerte > DUREE_VIDEO:
                video_writer.release()
                print(f"Enregistrement terminé: {nom_fichier_video}")
                en_alerte = False
                video_writer = None
                nom_fichier_video = None
        
        historique = np.roll(historique, 1)
        historique[0] = int(pixels_changes / 300)
        graph = creer_graphique(historique, largeur, hauteur_graph, seuil_pixels)
        image_affichage[hauteur:, :, :] = graph
        
        texte = f"[p|m] Seuil: {seuil_pixels:d}  Pixels: {pixels_changes:06d}"
        cv2.putText(image_affichage, texte, (5, 20), cv2.FONT_HERSHEY_PLAIN, 1, COULEUR_TEXTE, 2)
        
        frame_reference = frame_blur
        
        cv2.imshow("IA CCTV - Surveillance", image_affichage)
        
        key = cv2.waitKey(50) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('p'):
            seuil_pixels += 100
            print(f"Seuil augmenté: {seuil_pixels}")
        elif key == ord('m'):
            seuil_pixels = max(100, seuil_pixels - 100)
            print(f"Seuil diminué: {seuil_pixels}")
    
    if video_writer is not None:
        video_writer.release()
    cap.release()
    cv2.destroyAllWindows()
    print("Surveillance arrêtée")

if __name__ == "__main__":
    main()
