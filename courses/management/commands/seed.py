"""
Commande pour peupler la base de données avec des données de démonstration
Usage: python manage.py seed
"""
from django.core.management.base import BaseCommand
from accounts.models import User
from courses.models import Category, Course, Module, Lesson
from quizzes.models import Quiz, Question, Choice


class Command(BaseCommand):
    help = 'Peuple la base avec des données de démonstration pour Learnerworld'

    def handle(self, *args, **options):
        self.stdout.write("🌱 Création des données de démonstration...")

        # ═══ ADMIN ═══
        admin, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@learnerworld.ci',
                'first_name': 'Admin',
                'last_name': 'LW',
                'role': 'admin',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin.set_password('admin123')
            admin.save()
            self.stdout.write(self.style.SUCCESS("  ✓ Admin créé (admin / admin123)"))

        # ═══ FORMATEUR ═══
        formateur, created = User.objects.get_or_create(
            username='formateur',
            defaults={
                'email': 'formateur@learnerworld.ci',
                'first_name': 'Yao',
                'last_name': 'Koffi',
                'role': 'formateur',
                'bio': 'Développeur full-stack et formateur passionné avec 8 ans d\'expérience.',
                'city': 'Abidjan',
            }
        )
        if created:
            formateur.set_password('formateur123')
            formateur.save()
            self.stdout.write(self.style.SUCCESS("  ✓ Formateur créé (formateur / formateur123)"))

        # ═══ APPRENANT ═══
        apprenant, created = User.objects.get_or_create(
            username='apprenant',
            defaults={
                'email': 'apprenant@learnerworld.ci',
                'first_name': 'Awa',
                'last_name': 'Diop',
                'role': 'apprenant',
                'city': 'Abidjan',
            }
        )
        if created:
            apprenant.set_password('apprenant123')
            apprenant.save()
            self.stdout.write(self.style.SUCCESS("  ✓ Apprenant créé (apprenant / apprenant123)"))

        # ═══ CATÉGORIES ═══
        categories_data = [
            {'name': 'Bureautique', 'slug': 'bureautique', 'icon': 'monitor', 'color': '#3B82F6', 'order': 1},
            {'name': 'Statistiques', 'slug': 'statistiques', 'icon': 'bar-chart-2', 'color': '#8B5CF6', 'order': 2},
            {'name': 'Intelligence Artificielle', 'slug': 'ia', 'icon': 'brain', 'color': '#F28C28', 'order': 3},
            {'name': 'Développement Web', 'slug': 'dev-web', 'icon': 'code', 'color': '#2D8C4E', 'order': 4},
            {'name': 'Bioinformatique', 'slug': 'bioinformatique', 'icon': 'dna', 'color': '#EC4899', 'order': 5},
        ]
        cats = {}
        for c in categories_data:
            cat, _ = Category.objects.get_or_create(slug=c['slug'], defaults=c)
            cats[c['slug']] = cat
        self.stdout.write(self.style.SUCCESS(f"  ✓ {len(cats)} catégories créées"))

        # ═══ COURS + MODULES + LEÇONS ═══
        courses_data = [
            {
                'title': 'Maîtrisez Microsoft Excel',
                'slug': 'maitriser-excel',
                'category': 'bureautique',
                'description': 'Apprenez Excel de zéro à expert. Formules, tableaux croisés dynamiques, graphiques et macros pour devenir productif au bureau.',
                'short_description': 'De zéro à expert en Excel — formules, TCD, graphiques',
                'level': 'debutant',
                'duration_weeks': 6,
                'is_free': True,
                'skills': 'Excel, Formules, TCD, Graphiques, VBA',
                'modules': [
                    {
                        'title': 'Les bases d\'Excel', 'order': 1,
                        'lessons': [
                            {'title': 'Interface et navigation', 'content_type': 'video', 'video_url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'duration_minutes': 3, 'is_preview': True},
                            {'title': 'Saisie de données et formatage', 'content_type': 'video', 'video_url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'duration_minutes': 3},
                            {'title': 'Les formules essentielles', 'content_type': 'text', 'text_content': '<h2>Les formules de base</h2><p>Excel fonctionne avec des formules commençant par le signe <code>=</code>.</p><p><strong>SOMME</strong>: =SOMME(A1:A10) additionne les valeurs de A1 à A10</p><p><strong>MOYENNE</strong>: =MOYENNE(A1:A10) calcule la moyenne</p><p><strong>NB</strong>: =NB(A1:A10) compte les cellules contenant des nombres</p><p><strong>SI</strong>: =SI(A1>10;"Oui";"Non") teste une condition</p>', 'duration_minutes': 5},
                        ],
                        'quiz': {
                            'title': 'Quiz — Les bases d\'Excel',
                            'questions': [
                                {'text': 'Quelle formule additionne les cellules A1 à A10 ?', 'choices': [
                                    ('=SOMME(A1:A10)', True), ('=ADD(A1:A10)', False), ('=TOTAL(A1:A10)', False), ('=SUM(A1-A10)', False)
                                ]},
                                {'text': 'Par quel caractère commence une formule Excel ?', 'choices': [
                                    ('+', False), ('=', True), ('#', False), ('$', False)
                                ]},
                            ]
                        }
                    },
                    {
                        'title': 'Tableaux et graphiques', 'order': 2,
                        'lessons': [
                            {'title': 'Créer un tableau de données', 'content_type': 'video', 'video_url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'duration_minutes': 3},
                            {'title': 'Graphiques simples', 'content_type': 'video', 'video_url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'duration_minutes': 3},
                        ],
                        'quiz': {
                            'title': 'Quiz — Tableaux et graphiques',
                            'questions': [
                                {'text': 'Quel type de graphique est idéal pour montrer des proportions ?', 'choices': [
                                    ('Histogramme', False), ('Camembert', True), ('Courbe', False), ('Nuage de points', False)
                                ]},
                            ]
                        }
                    },
                ]
            },
            {
                'title': 'Introduction aux Statistiques',
                'slug': 'intro-statistiques',
                'category': 'statistiques',
                'description': 'Comprenez les statistiques descriptives et inférentielles. Moyenne, médiane, écart-type, probabilités et tests d\'hypothèse.',
                'short_description': 'Statistiques descriptives et inférentielles pour débutants',
                'level': 'debutant',
                'duration_weeks': 8,
                'skills': 'Statistiques, Probabilités, Analyse de données',
                'modules': [
                    {
                        'title': 'Statistiques descriptives', 'order': 1,
                        'lessons': [
                            {'title': 'Moyenne, médiane, mode', 'content_type': 'video', 'video_url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'duration_minutes': 3, 'is_preview': True},
                            {'title': 'Écart-type et variance', 'content_type': 'video', 'video_url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'duration_minutes': 3},
                            {'title': 'Représentations graphiques', 'content_type': 'text', 'text_content': '<h2>Histogrammes et diagrammes</h2><p>Les représentations graphiques permettent de visualiser la distribution des données.</p>', 'duration_minutes': 4},
                        ],
                        'quiz': {
                            'title': 'Quiz — Statistiques descriptives',
                            'questions': [
                                {'text': 'Quelle mesure de tendance centrale est la plus affectée par les valeurs extrêmes ?', 'choices': [
                                    ('La médiane', False), ('La moyenne', True), ('Le mode', False), ('L\'étendue', False)
                                ]},
                            ]
                        }
                    },
                ]
            },
            {
                'title': 'Découvrir l\'Intelligence Artificielle',
                'slug': 'decouvrir-ia',
                'category': 'ia',
                'description': 'Introduction accessible à l\'IA. Comprenez le machine learning, les réseaux de neurones et les applications concrètes de l\'IA dans votre quotidien.',
                'short_description': 'Comprendre l\'IA, le machine learning et ses applications',
                'level': 'debutant',
                'duration_weeks': 4,
                'skills': 'IA, Machine Learning, ChatGPT, Automatisation',
                'modules': [
                    {
                        'title': 'Qu\'est-ce que l\'IA ?', 'order': 1,
                        'lessons': [
                            {'title': 'Histoire et définition de l\'IA', 'content_type': 'video', 'video_url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'duration_minutes': 3, 'is_preview': True},
                            {'title': 'IA faible vs IA forte', 'content_type': 'text', 'text_content': '<h2>Deux types d\'IA</h2><p><strong>IA faible (narrow AI)</strong>: spécialisée dans une tâche. Ex: Siri, recommendation Netflix.</p><p><strong>IA forte (general AI)</strong>: intelligence comparable à l\'humain. N\'existe pas encore.</p>', 'duration_minutes': 3},
                        ],
                        'quiz': {
                            'title': 'Quiz — Qu\'est-ce que l\'IA ?',
                            'questions': [
                                {'text': 'ChatGPT est un exemple de quel type d\'IA ?', 'choices': [
                                    ('IA forte', False), ('IA faible', True), ('IA générale', False), ('Super IA', False)
                                ]},
                            ]
                        }
                    },
                ]
            },
            {
                'title': 'Créer son premier site web',
                'slug': 'premier-site-web',
                'category': 'dev-web',
                'description': 'Apprenez HTML, CSS et JavaScript pour créer votre premier site web. Projet pratique inclus.',
                'short_description': 'HTML, CSS, JavaScript — votre premier site en 4 semaines',
                'level': 'debutant',
                'duration_weeks': 4,
                'skills': 'HTML, CSS, JavaScript, Responsive Design',
                'modules': [
                    {
                        'title': 'HTML — La structure', 'order': 1,
                        'lessons': [
                            {'title': 'Votre première page HTML', 'content_type': 'video', 'video_url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'duration_minutes': 3, 'is_preview': True},
                            {'title': 'Balises et attributs', 'content_type': 'video', 'video_url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'duration_minutes': 3},
                        ],
                    },
                ]
            },
            {
                'title': 'Word et PowerPoint pour les pros',
                'slug': 'word-powerpoint-pro',
                'category': 'bureautique',
                'description': 'Maîtrisez Word et PowerPoint. Documents professionnels, mise en page, présentations impactantes.',
                'short_description': 'Documents pro et présentations impactantes',
                'level': 'intermediaire',
                'duration_weeks': 4,
                'skills': 'Word, PowerPoint, Mise en page, Présentations',
                'modules': [
                    {
                        'title': 'Word avancé', 'order': 1,
                        'lessons': [
                            {'title': 'Styles et sommaire automatique', 'content_type': 'video', 'video_url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'duration_minutes': 3, 'is_preview': True},
                        ],
                    },
                ]
            },
        ]

        for cd in courses_data:
            modules_data = cd.pop('modules')
            cat = cats[cd.pop('category')]
            course, _ = Course.objects.get_or_create(
                slug=cd['slug'],
                defaults={**cd, 'category': cat, 'instructor': formateur, 'is_published': True}
            )

            for md in modules_data:
                lessons_data = md.pop('lessons')
                quiz_data = md.pop('quiz', None)

                module, _ = Module.objects.get_or_create(
                    course=course, title=md['title'],
                    defaults={'order': md['order'], 'description': md.get('description', '')}
                )

                for i, ld in enumerate(lessons_data):
                    Lesson.objects.get_or_create(
                        module=module, title=ld['title'],
                        defaults={**ld, 'order': i + 1}
                    )

                # Créer le quiz (nouveau modèle : intermédiaire et examen)
                if quiz_data:
                    # Test intermédiaire (5 questions, 100%)
                    quiz, _ = Quiz.objects.get_or_create(
                        module=module, title=quiz_data['title'],
                        defaults={
                            'quiz_type': 'intermediate',
                            'passing_score': 100,
                            'max_attempts': 0,
                            'order': 1
                        }
                    )
                    for j, qd in enumerate(quiz_data.get('questions', [])[:5]):
                        question, _ = Question.objects.get_or_create(
                            quiz=quiz, text=qd['text'],
                            defaults={
                                'order': j + 1,
                                'points': 1,
                                'hint': qd.get('hint', 'Relisez attentivement la leçon correspondante.'),
                                'explanation': qd.get('explanation', ''),
                            }
                        )
                        for choice_text, is_correct in qd['choices']:
                            Choice.objects.get_or_create(
                                question=question, text=choice_text,
                                defaults={'is_correct': is_correct}
                            )

                    # Examen de chapitre (80%)
                    exam_title = quiz_data['title'].replace('Quiz', 'Examen')
                    exam, _ = Quiz.objects.get_or_create(
                        module=module, title=exam_title,
                        defaults={
                            'quiz_type': 'exam',
                            'passing_score': 80,
                            'max_attempts': 0,
                            'order': 2
                        }
                    )
                    # Réutiliser les mêmes questions pour l'examen (en production, ajoutez-en plus)
                    for j, qd in enumerate(quiz_data.get('questions', [])):
                        question, _ = Question.objects.get_or_create(
                            quiz=exam, text=qd['text'],
                            defaults={
                                'order': j + 1,
                                'points': 1,
                                'hint': qd.get('hint', 'Relisez attentivement la leçon correspondante.'),
                                'explanation': qd.get('explanation', 'Revoyez le cours pour comprendre ce concept.'),
                            }
                        )
                        for choice_text, is_correct in qd['choices']:
                            Choice.objects.get_or_create(
                                question=question, text=choice_text,
                                defaults={'is_correct': is_correct}
                            )

        self.stdout.write(self.style.SUCCESS(f"  ✓ {len(courses_data)} cours créés avec modules, leçons et quiz"))

        # ═══ BLOG ═══
        self.stdout.write("\n📝 Création des articles de blog...")
        from blog.models import Article, ArticleCategory

        blog_cats = {
            'tutoriels': ArticleCategory.objects.get_or_create(name='Tutoriels', defaults={'slug': 'tutoriels'})[0],
            'conseils': ArticleCategory.objects.get_or_create(name='Conseils carrière', defaults={'slug': 'conseils-carriere'})[0],
            'actualites': ArticleCategory.objects.get_or_create(name='Actualités tech', defaults={'slug': 'actualites-tech'})[0],
        }

        articles_data = [
            {
                'title': '5 raccourcis Excel qui vont changer votre vie',
                'slug': '5-raccourcis-excel',
                'category': blog_cats['tutoriels'],
                'excerpt': "Découvrez les raccourcis clavier indispensables pour gagner du temps sur Excel au quotidien.",
                'content': """<h2>1. CTRL + D — Remplir vers le bas</h2>
<p>Sélectionnez une cellule avec une formule, puis étendez votre sélection vers le bas. CTRL+D copie la formule dans toutes les cellules sélectionnées. Fini le copier-coller répétitif !</p>

<h2>2. ALT + = — Somme automatique</h2>
<p>Placez-vous sous une colonne de chiffres et appuyez sur ALT+=. Excel insère automatiquement la fonction SOMME() avec la bonne plage. Magique.</p>

<h2>3. CTRL + ; — Date du jour</h2>
<p>Besoin d'insérer la date du jour ? CTRL+; le fait instantanément. Pour l'heure, c'est CTRL+:</p>

<h2>4. F4 — Verrouiller une référence</h2>
<p>En mode édition de formule, appuyez sur F4 pour basculer entre référence relative (A1), absolue ($A$1) et mixte ($A1 ou A$1). Indispensable pour les formules complexes.</p>

<h2>5. CTRL + T — Créer un tableau</h2>
<p>Sélectionnez vos données et appuyez sur CTRL+T. Excel les transforme en tableau structuré avec filtres, mise en forme automatique et formules intelligentes.</p>

<blockquote><p>Astuce bonus : apprenez ces raccourcis un par un. Essayez-en un nouveau chaque jour pendant une semaine !</p></blockquote>""",
                'featured': True,
                'read_time_minutes': 4,
            },
            {
                'title': "Comment l'IA transforme le marché du travail en Afrique",
                'slug': 'ia-marche-travail-afrique',
                'category': blog_cats['actualites'],
                'excerpt': "L'intelligence artificielle arrive en force sur le continent. Quelles opportunités pour les professionnels africains ?",
                'content': """<p>L'intelligence artificielle n'est plus une technologie du futur — elle est déjà là, et elle transforme rapidement le paysage professionnel en Afrique.</p>

<h2>De nouvelles opportunités</h2>
<p>Des startups africaines utilisent l'IA pour résoudre des problèmes locaux : agriculture de précision, diagnostic médical, fintech. Ces entreprises ont besoin de talents formés aux nouvelles technologies.</p>

<h2>Les compétences les plus recherchées</h2>
<p>Analyse de données, machine learning, automatisation des processus... Les entreprises cherchent des profils capables de comprendre et d'appliquer ces technologies à des contextes africains.</p>

<h2>Se préparer dès maintenant</h2>
<p>Pas besoin d'être ingénieur pour commencer. Comprendre les bases de l'IA, savoir utiliser ChatGPT efficacement, maîtriser Excel et les outils de données — ce sont des compétences accessibles à tous.</p>

<p>C'est exactement pour ça que LearnerWorld propose des formations adaptées au marché africain, avec des paiements mobile money et des contenus en français.</p>""",
                'featured': False,
                'read_time_minutes': 6,
            },
            {
                'title': '3 conseils pour réussir votre reconversion dans le numérique',
                'slug': 'conseils-reconversion-numerique',
                'category': blog_cats['conseils'],
                'excerpt': "Vous envisagez une reconversion dans le digital ? Voici les étapes clés pour réussir votre transition.",
                'content': """<h2>1. Commencez par les fondamentaux</h2>
<p>Avant de viser le machine learning, maîtrisez les bases : bureautique, navigation web, logique algorithmique. Ces compétences sont le socle de tout métier numérique.</p>

<h2>2. Formez-vous de manière structurée</h2>
<p>Les tutoriels YouTube sont utiles, mais une formation structurée avec des objectifs clairs et un suivi de progression vous aidera à rester motivé et à ne rien oublier.</p>

<h2>3. Pratiquez sur des projets concrets</h2>
<p>La théorie sans pratique ne mène nulle part. Créez un petit site web, analysez un jeu de données réel, automatisez une tâche répétitive. C'est en faisant qu'on apprend.</p>

<blockquote><p>Le meilleur moment pour commencer était hier. Le deuxième meilleur moment, c'est maintenant.</p></blockquote>""",
                'featured': False,
                'read_time_minutes': 3,
            },
        ]

        from django.utils import timezone
        for i, ad in enumerate(articles_data):
            Article.objects.get_or_create(
                slug=ad['slug'],
                defaults={
                    'title': ad['title'],
                    'author': formateur,
                    'category': ad['category'],
                    'excerpt': ad['excerpt'],
                    'content': ad['content'],
                    'status': 'published',
                    'featured': ad['featured'],
                    'read_time_minutes': ad['read_time_minutes'],
                    'published_at': timezone.now(),
                }
            )

        self.stdout.write(self.style.SUCCESS(f"  ✓ {len(articles_data)} articles de blog créés"))

        self.stdout.write(self.style.SUCCESS("\n✅ Base de données peuplée avec succès !"))
        self.stdout.write(self.style.WARNING("\n📋 Comptes de test :"))
        self.stdout.write("  Admin     → admin / admin123")
        self.stdout.write("  Formateur → formateur / formateur123")
        self.stdout.write("  Apprenant → apprenant / apprenant123")
