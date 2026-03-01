#!/bin/bash
echo "═══════════════════════════════════════════"
echo "  🚀 Installation LearnerWorld"
echo "═══════════════════════════════════════════"

# Vérifier Python
python3 --version || { echo "❌ Python 3 requis"; exit 1; }

# Créer l'environnement virtuel
echo "📦 Création de l'environnement virtuel..."
python3 -m venv venv
source venv/bin/activate

# Installer les dépendances
echo "📥 Installation des dépendances..."
pip install --upgrade pip
pip install -r requirements.txt

# Créer les dossiers médias
mkdir -p media/avatars media/certificates media/courses static/img

# Migrations (supprimer les anciennes en cas de conflit)
echo "🗄️ Migrations de la base de données..."
python manage.py makemigrations accounts courses quizzes payments blog
python manage.py migrate

# Charger les données de démo
echo "🌱 Chargement des données de démo..."
python manage.py seed

echo ""
echo "═══════════════════════════════════════════"
echo "  ✅ Installation terminée !"
echo ""
echo "  📍 Pour lancer le serveur :"
echo "     source venv/bin/activate"
echo "     python manage.py runserver"
echo ""
echo "  🔐 Comptes de test :"
echo "     Admin:     admin / admin123"
echo "     Formateur: formateur / formateur123"
echo "     Apprenant: apprenant / apprenant123"
echo ""
echo "  🖼️ LOGO : Place ton logo.png dans static/img/"
echo "═══════════════════════════════════════════"
