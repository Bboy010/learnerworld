# 🌍 LearnerWorld — Plateforme e-learning

Plateforme d'apprentissage en ligne pour le marché africain francophone.
Informatique, statistiques, intelligence artificielle.

## 🚀 Installation rapide

```bash
# Cloner le projet
git clone https://github.com/Bboy010/learnerworld.git
cd learnerworld

# Installation automatique
bash setup.sh

# Lancer le serveur
source venv/bin/activate
python manage.py runserver
```

**Accès :**
- Site → http://localhost:8000
- Admin → http://localhost:8000/admin

**Comptes de test :**
| Rôle | Identifiant | Mot de passe |
|------|------------|--------------|
| Admin | admin | admin123 |
| Formateur | formateur | formateur123 |
| Apprenant | apprenant | apprenant123 |

## 📋 Fonctionnalités

### Pour les apprenants
- Catalogue de cours avec filtres (catégorie, niveau, recherche)
- Lecture de leçons : vidéos YouTube/Vimeo, articles texte, PDF, slides
- Suivi de progression (leçon par leçon, % du cours)
- Quiz par chapitre (QCM avec corrections et explications)
- Tableau de bord personnel
- Gestion du profil

### Pour l'administrateur
- Admin Django personnalisé (ajout de cours en quelques clics)
- Gestion inline : Cours → Modules → Leçons → Quiz (tout sur une page)
- Suivi des inscriptions et de la progression des apprenants
- Gestion des paiements

### Monétisation
- 3 plans : Gratuit (2 cours), Essentiel (1 500 FCFA/mois), Premium (3 000 FCFA/mois)
- Paiements via CinetPay : Orange Money, Wave, MTN, Moov, Djamo, Visa
- Webhook automatique pour activation des abonnements

## 🏗️ Architecture

```
learnerworld/
├── accounts/        # Utilisateurs, rôles, abonnements
├── courses/         # Catégories, cours, modules, leçons, progression
├── quizzes/         # Quiz QCM, tentatives, résultats
├── payments/        # CinetPay, paiements mobile money
├── templates/       # HTML (Tailwind CSS, responsive)
├── static/          # CSS, JS, images
├── learnerworld/    # Settings, URLs, WSGI
├── setup.sh         # Installation locale
└── deploy.sh        # Déploiement Hostinger VPS
```

**Stack :** Django 5.1, SQLite (dev) / PostgreSQL (prod), Tailwind CSS (CDN), Lucide Icons

## 🖥️ Déploiement (Hostinger VPS)

```bash
# Sur le VPS (Ubuntu 22+)
bash deploy.sh
```

Le script configure automatiquement : Gunicorn, Nginx, SSL Let's Encrypt.

## ⚙️ Configuration CinetPay

1. Créer un compte sur [cinetpay.com](https://cinetpay.com)
2. Récupérer les clés API
3. Ajouter dans `.env` :
```
CINETPAY_API_KEY=votre_api_key
CINETPAY_SITE_ID=votre_site_id
CINETPAY_SECRET_KEY=votre_secret_key
```

## 📱 Ajouter un cours (admin)

1. Aller sur `/admin` → Cours → Ajouter un cours
2. Remplir titre, catégorie, description, formateur
3. Ajouter les modules (inline sur la même page)
4. Cliquer sur le module → ajouter les leçons (vidéo/texte/PDF)
5. Ajouter un quiz pour chaque module
6. Cocher "Publié" quand le cours est prêt

## 📄 Licence

Projet privé — LearnerWorld © 2025
