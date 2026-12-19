# Diffusion vidéo en direct avec Python et UDP

**Auteur : MiscoDemax — Développeur 100 % autodidacte**

## Présentation

Ce projet consiste à développer un système de diffusion vidéo en direct entre deux ordinateurs connectés au même réseau, en utilisant Python et le protocole UDP.

L'objectif était de comprendre concrètement comment transmettre un flux vidéo sur un réseau, depuis la capture d'images jusqu'à leur reconstruction sur une autre machine.

Je suis parti d'une webcam, d'un émetteur et d'un récepteur que j'ai développés séparément.

## Fonctionnement

Le projet est divisé en deux programmes :

- `sender.py` : capture les images de la webcam et les transmet.
- `receiver.py` : reçoit les paquets, reconstruit les images et les affiche.

Du côté de l'émetteur, OpenCV capture les images de la webcam. Chaque image est ensuite encodée au format JPEG afin de réduire sa taille avant son envoi.

Le problème est qu'une image JPEG peut atteindre plusieurs dizaines de kilo-octets. L'envoyer dans un seul datagramme UDP n'est donc pas adapté.

J'ai choisi de découper chaque image en plusieurs morceaux, appelés *chunks*, d'environ 1400 octets.

Pour permettre au récepteur de reconstruire correctement les images, chaque paquet contient un en-tête contenant trois informations :

| Champ | Rôle |
|---|---|
| `frame_id` | Identifiant de l'image |
| `index` | Position du morceau dans l'image |
| `total_chunks` | Nombre total de morceaux de l'image |

Cet en-tête est construit avec le module `struct` de Python :

```python
struct.pack("!IHH", frame_id, index, total_chunks)
```

Le récepteur utilise ces informations pour regrouper les morceaux appartenant à une même image et les remettre dans le bon ordre.

Une fois l'image reconstruite, ses données sont converties en tableau NumPy, puis décodées avec OpenCV pour être affichées.

## Architecture

```text
ÉMETTEUR
   |
   v
Webcam
   |
   v
Capture avec OpenCV
   |
   v
Encodage JPEG
   |
   v
Découpage en chunks
   |
   v
Ajout des en-têtes
   |
   v
Envoi des paquets UDP
   |
   |       Réseau
   |
   v
RÉCEPTEUR
   |
   v
Réception des paquets
   |
   v
Regroupement par frame_id
   |
   v
Réorganisation des chunks
   |
   v
Reconstruction de l'image
   |
   v
Décodage JPEG avec OpenCV
   |
   v
Affichage vidéo
```

## Pourquoi UDP ?

J'ai choisi UDP pour expérimenter la communication par datagrammes et comprendre les contraintes liées à la transmission de données sur un réseau.

Contrairement à TCP, UDP ne garantit ni la livraison des paquets, ni leur ordre d'arrivée. Il ne prévoit pas non plus de retransmission automatique en cas de perte.

Cela pose un problème particulier pour la transmission d'images : si un seul morceau manque, le récepteur risque de ne pas pouvoir reconstruire l'image complète.

C'est l'un des principaux problèmes auxquels j'ai été confronté pendant le développement.

## Problèmes rencontrés

Le premier problème concernait la taille des images. Certaines images JPEG atteignaient environ 70 Ko, ce qui rendait leur transmission difficile sous forme d'un seul datagramme UDP.

J'ai donc mis en place un mécanisme de découpage en morceaux d'environ 1400 octets.

Le deuxième problème concernait la perte de paquets. Lorsqu'un morceau n'arrivait pas au récepteur, l'image correspondante ne pouvait pas être reconstruite correctement.

J'ai alors expérimenté la réduction de la résolution et de la qualité JPEG afin de diminuer la quantité de données à transmettre.

Cette approche a permis d'améliorer la stabilité de la transmission pendant mes tests.

## Installation

Le projet nécessite Python 3 ainsi que les bibliothèques suivantes :

- OpenCV
- NumPy

Installation :

```bash
pip install opencv-python numpy
```

## Configuration

Dans le programme émetteur, il faut renseigner l'adresse IP de l'ordinateur récepteur :

```python
RECEIVER_IP = "192.168.1.X"
PORT = 9999
```

Du côté du récepteur, le programme écoute sur le port UDP choisi :

```python
HOST = "0.0.0.0"
PORT = 9999
```

Il faut remplacer `192.168.1.X` par l'adresse IP locale réelle de l'ordinateur récepteur.

Les deux machines doivent pouvoir communiquer sur le réseau. Selon la configuration, le pare-feu peut également devoir autoriser le trafic UDP sur le port utilisé.

## Exécution

Lancer d'abord le récepteur :

```bash
python3 receiver.py
```

Puis lancer l'émetteur :

```bash
python3 sender.py
```

La vidéo capturée par la webcam doit alors apparaître sur l'ordinateur récepteur.

## Limites et améliorations possibles

Ce projet est une première implémentation de transmission vidéo par UDP. Il reste plusieurs aspects à améliorer :

- Mettre en place un mécanisme de récupération des paquets perdus.
- Améliorer la gestion des images incomplètes.
- Optimiser le débit et la fluidité de la transmission.
- Ajouter une gestion adaptative de la qualité vidéo.
- Étudier le chiffrement des données transmises.

## Technologies utilisées

- Python
- Sockets UDP
- OpenCV
- NumPy
- Struct

---

Développé par **MiscoDemax**, développeur 100 % autodidacte.