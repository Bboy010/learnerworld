"""
Vues pour les cours, modules et leçons
Gère l'affichage du catalogue, le détail des cours, et la progression
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from django.conf import settings
from .models import Category, Course, Module, Lesson, Enrollment, LessonProgress


def home(request):
    """Page d'accueil — vitrine de la plateforme"""
    categories = Category.objects.all()[:6]
    featured_courses = Course.objects.filter(is_published=True).select_related('category', 'instructor')[:6]
    stats = {
        'courses': Course.objects.filter(is_published=True).count(),
        'students': Enrollment.objects.values('user').distinct().count(),
        'categories': Category.objects.count(),
    }
    context = {
        'categories': categories,
        'featured_courses': featured_courses,
        'stats': stats,
    }
    return render(request, 'courses/home.html', context)


def course_catalog(request):
    """Catalogue de tous les cours avec filtres"""
    courses = Course.objects.filter(is_published=True).select_related('category', 'instructor')
    categories = Category.objects.all()

    # Filtres
    category_slug = request.GET.get('categorie')
    level = request.GET.get('niveau')
    search = request.GET.get('q')

    if category_slug:
        courses = courses.filter(category__slug=category_slug)
    if level:
        courses = courses.filter(level=level)
    if search:
        courses = courses.filter(title__icontains=search) | courses.filter(description__icontains=search)

    context = {
        'courses': courses,
        'categories': categories,
        'current_category': category_slug,
        'current_level': level,
        'search_query': search or '',
        'levels': Course.Level.choices,
    }
    return render(request, 'courses/catalog.html', context)


def course_detail(request, slug):
    """Page détail d'un cours — syllabus, modules, formateur"""
    course = get_object_or_404(
        Course.objects.select_related('category', 'instructor').prefetch_related('modules__lessons'),
        slug=slug, is_published=True
    )

    # Vérifier si l'utilisateur est inscrit
    is_enrolled = False
    user_progress = 0
    completed_lessons = set()

    if request.user.is_authenticated:
        is_enrolled = Enrollment.objects.filter(user=request.user, course=course).exists()
        if is_enrolled:
            user_progress = course.get_user_progress(request.user)
            completed_lessons = set(
                LessonProgress.objects.filter(
                    user=request.user, lesson__module__course=course, completed=True
                ).values_list('lesson_id', flat=True)
            )

    # Cours similaires
    similar_courses = Course.objects.filter(
        category=course.category, is_published=True
    ).exclude(id=course.id)[:3]

    context = {
        'course': course,
        'is_enrolled': is_enrolled,
        'user_progress': user_progress,
        'completed_lessons': completed_lessons,
        'similar_courses': similar_courses,
    }
    return render(request, 'courses/detail.html', context)


@login_required
def enroll_course(request, slug):
    """Inscription à un cours"""
    course = get_object_or_404(Course, slug=slug, is_published=True)
    user = request.user

    # Vérifier si déjà inscrit
    if Enrollment.objects.filter(user=user, course=course).exists():
        messages.info(request, "Vous êtes déjà inscrit à ce cours.")
        return redirect('course_detail', slug=slug)

    # Vérifier les limites du plan gratuit
    if not course.is_free and user.subscription == 'gratuit':
        max_courses = settings.PRICING['gratuit']['max_courses']
        current_count = Enrollment.objects.filter(user=user).count()
        if current_count >= max_courses:
            messages.warning(
                request,
                f"Votre plan gratuit est limité à {max_courses} cours. "
                "Passez à Essentiel ou Premium pour un accès illimité !"
            )
            return redirect('pricing')

    # Créer l'inscription
    Enrollment.objects.create(user=user, course=course)
    messages.success(request, f"Vous êtes inscrit au cours « {course.title} » !")

    # Rediriger vers la première leçon
    first_module = course.modules.first()
    if first_module:
        first_lesson = first_module.lessons.first()
        if first_lesson:
            return redirect('lesson_view', slug=slug, lesson_id=first_lesson.id)

    return redirect('course_detail', slug=slug)


@login_required
def lesson_view(request, slug, lesson_id):
    """Affichage d'une leçon avec navigation"""
    course = get_object_or_404(Course, slug=slug, is_published=True)
    lesson = get_object_or_404(Lesson, id=lesson_id, module__course=course)

    # Vérifier l'inscription (sauf aperçu gratuit)
    is_enrolled = Enrollment.objects.filter(user=request.user, course=course).exists()
    if not is_enrolled and not lesson.is_preview:
        messages.warning(request, "Vous devez vous inscrire pour accéder à cette leçon.")
        return redirect('course_detail', slug=slug)

    # Vérifier l'abonnement pour les fichiers PDF (Essentiel+)
    can_download_pdf = request.user.is_essentiel or request.user.is_premium

    # Progression de l'utilisateur
    progress, _ = LessonProgress.objects.get_or_create(user=request.user, lesson=lesson)

    # Navigation : leçon précédente / suivante
    all_lessons = Lesson.objects.filter(module__course=course).order_by('module__order', 'order')
    lesson_list = list(all_lessons)
    current_index = next((i for i, l in enumerate(lesson_list) if l.id == lesson.id), 0)
    prev_lesson = lesson_list[current_index - 1] if current_index > 0 else None
    next_lesson = lesson_list[current_index + 1] if current_index < len(lesson_list) - 1 else None

    # Progression globale du cours
    user_progress = course.get_user_progress(request.user)

    # Vérifier si un quiz existe pour ce module
    has_quiz = lesson.module.quizzes.exists()

    # Leçons complétées pour la sidebar
    completed_lessons = set(
        LessonProgress.objects.filter(
            user=request.user, lesson__module__course=course, completed=True
        ).values_list('lesson_id', flat=True)
    )

    context = {
        'course': course,
        'lesson': lesson,
        'progress': progress,
        'prev_lesson': prev_lesson,
        'next_lesson': next_lesson,
        'user_progress': user_progress,
        'can_download_pdf': can_download_pdf,
        'has_quiz': has_quiz,
        'is_enrolled': is_enrolled,
        'completed_lessons': completed_lessons,
    }
    return render(request, 'courses/lesson.html', context)


@login_required
def mark_lesson_complete(request, slug, lesson_id):
    """Marquer une leçon comme terminée"""
    if request.method != 'POST':
        return redirect('lesson_view', slug=slug, lesson_id=lesson_id)

    course = get_object_or_404(Course, slug=slug)
    lesson = get_object_or_404(Lesson, id=lesson_id, module__course=course)

    progress, created = LessonProgress.objects.get_or_create(
        user=request.user, lesson=lesson
    )

    if not progress.completed:
        progress.completed = True
        progress.completed_at = timezone.now()
        progress.save()

    # Vérifier si le cours est terminé
    total_lessons = course.total_lessons
    completed_count = LessonProgress.objects.filter(
        user=request.user, lesson__module__course=course, completed=True
    ).count()

    course_completed = completed_count >= total_lessons

    if course_completed:
        enrollment = Enrollment.objects.filter(user=request.user, course=course).first()
        if enrollment and not enrollment.completed:
            enrollment.completed = True
            enrollment.completed_at = timezone.now()
            enrollment.save()
        messages.success(request, f"Félicitations ! Vous avez terminé le cours « {course.title} » ! 🎉")
        return redirect('course_detail', slug=slug)

    messages.success(request, "Leçon marquée comme terminée !")

    # Trouver la leçon suivante
    all_lessons = list(Lesson.objects.filter(module__course=course).order_by('module__order', 'order'))
    current_idx = next((i for i, l in enumerate(all_lessons) if l.id == lesson.id), 0)
    if current_idx < len(all_lessons) - 1:
        return redirect('lesson_view', slug=slug, lesson_id=all_lessons[current_idx + 1].id)

    return redirect('lesson_view', slug=slug, lesson_id=lesson_id)


def pricing_view(request):
    """Page des tarifs"""
    context = {
        'pricing': settings.PRICING,
    }
    return render(request, 'courses/pricing.html', context)


def about_view(request):
    """Page À propos"""
    stats = {
        'courses': Course.objects.filter(is_published=True).count(),
        'students': Enrollment.objects.values('user').distinct().count(),
        'categories': Category.objects.count(),
    }
    return render(request, 'courses/about.html', {'stats': stats})


def contact_view(request):
    """Page Contact"""
    if request.method == 'POST':
        # Traiter le formulaire de contact
        name = request.POST.get('name', '')
        email = request.POST.get('email', '')
        subject = request.POST.get('subject', '')
        message_text = request.POST.get('message', '')

        if name and email and message_text:
            # En production : envoyer un email
            # Pour l'instant on confirme simplement
            messages.success(request, "Merci ! Votre message a bien été envoyé. Nous vous répondrons sous 48h.")
            return redirect('contact')
        else:
            messages.error(request, "Veuillez remplir tous les champs obligatoires.")

    return render(request, 'courses/contact.html')


def instructor_profile(request, username):
    """Profil public d'un formateur"""
    from accounts.models import User
    instructor = get_object_or_404(User, username=username, role='formateur')
    taught_courses = Course.objects.filter(
        instructor=instructor, is_published=True
    ).select_related('category')

    total_students = Enrollment.objects.filter(
        course__instructor=instructor
    ).values('user').distinct().count()

    context = {
        'instructor': instructor,
        'courses': taught_courses,
        'total_students': total_students,
    }
    return render(request, 'courses/instructor_profile.html', context)


@login_required
def request_certificate(request, slug):
    """
    Demander un certificat pour un cours terminé
    Conditions : Premium + 100% progression + tous quiz réussis
    """
    course = get_object_or_404(Course, slug=slug)
    user = request.user

    # Vérifier que l'utilisateur est Premium
    if not user.is_premium:
        messages.warning(
            request,
            "Les certificats sont réservés aux abonnés Premium. "
            "Passez à Premium pour obtenir vos certificats !"
        )
        return redirect('pricing')

    # Vérifier l'inscription
    enrollment = Enrollment.objects.filter(user=user, course=course).first()
    if not enrollment:
        messages.error(request, "Vous n'êtes pas inscrit à ce cours.")
        return redirect('course_detail', slug=slug)

    # Vérifier la progression (100%)
    progress = course.get_user_progress(user)
    if progress < 100:
        messages.warning(
            request,
            f"Vous devez terminer toutes les leçons pour obtenir le certificat. "
            f"Progression actuelle : {progress}%"
        )
        return redirect('course_detail', slug=slug)

    # Vérifier que tous les quiz sont réussis
    from quizzes.models import Quiz, QuizAttempt
    module_ids = course.modules.values_list('id', flat=True)
    quizzes = Quiz.objects.filter(module_id__in=module_ids)

    for quiz in quizzes:
        passed = QuizAttempt.objects.filter(user=user, quiz=quiz, passed=True).exists()
        if not passed:
            messages.warning(
                request,
                f"Vous devez réussir le quiz « {quiz.title} » pour obtenir le certificat."
            )
            return redirect('course_detail', slug=slug)

    # Vérifier si le certificat existe déjà
    from .models import Certificate
    certificate, created = Certificate.objects.get_or_create(
        user=user, course=course
    )

    if created:
        # Générer le PDF
        from .certificate_generator import generate_certificate_pdf
        pdf_buffer = generate_certificate_pdf(certificate)

        # Sauvegarder le fichier
        from django.core.files.base import ContentFile
        filename = f"certificat-{certificate.certificate_id}.pdf"
        certificate.pdf_file.save(filename, ContentFile(pdf_buffer.read()), save=True)

        messages.success(request, f"Votre certificat a été généré ! N° {certificate.certificate_id}")
    else:
        messages.info(request, "Votre certificat est déjà disponible.")

    return redirect('view_certificate', certificate_id=certificate.certificate_id)


@login_required
def view_certificate(request, certificate_id):
    """Afficher un certificat"""
    from .models import Certificate
    certificate = get_object_or_404(Certificate, certificate_id=certificate_id)

    # Le propriétaire ou un admin peut voir le certificat
    if certificate.user != request.user and not request.user.is_admin_user:
        messages.error(request, "Vous n'avez pas accès à ce certificat.")
        return redirect('dashboard')

    context = {
        'certificate': certificate,
        'course': certificate.course,
    }
    return render(request, 'courses/certificate.html', context)


def verify_certificate(request, certificate_id):
    """Page publique de vérification d'un certificat"""
    from .models import Certificate
    try:
        certificate = Certificate.objects.select_related('user', 'course').get(
            certificate_id=certificate_id
        )
        found = True
    except Certificate.DoesNotExist:
        certificate = None
        found = False

    context = {
        'certificate': certificate,
        'certificate_id': certificate_id,
        'found': found,
    }
    return render(request, 'courses/verify_certificate.html', context)


@login_required
def download_certificate(request, certificate_id):
    """Télécharger le PDF du certificat"""
    from .models import Certificate
    certificate = get_object_or_404(
        Certificate, certificate_id=certificate_id, user=request.user
    )

    if certificate.pdf_file:
        from django.http import FileResponse
        response = FileResponse(
            certificate.pdf_file.open('rb'),
            content_type='application/pdf'
        )
        response['Content-Disposition'] = f'attachment; filename="certificat-{certificate.certificate_id}.pdf"'
        return response
    else:
        messages.error(request, "Le fichier PDF n'est pas encore disponible.")
        return redirect('view_certificate', certificate_id=certificate_id)

@login_required
def subscribe_view(request, plan):
    """Page de confirmation d'abonnement avant paiement"""
    if plan not in ['essentiel', 'premium']:
        messages.error(request, "Plan invalide.")
        return redirect('pricing')

    pricing = settings.PRICING.get(plan)
    period = request.GET.get('period', 'monthly')
    is_annual = period == 'annual'

    if is_annual:
        amount = pricing.get('price_annual', pricing['price'] * 12)
        duration_label = "12 mois"
    else:
        amount = pricing['price']
        duration_label = "1 mois"

    context = {
        'plan': plan,
        'plan_name': pricing['name'],
        'amount': amount,
        'is_annual': is_annual,
        'duration_label': duration_label,
        'features': pricing,
        'period': period,
    }
    return render(request, 'payments/subscribe.html', context)
