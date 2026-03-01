"""
Vues comptes utilisateurs — inscription, connexion, dashboards par rôle
+ Gestion CRUD cours (admin/formateur)
+ Approbation formateurs
+ Suivi progression et finances
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count, Sum, Avg, Q, Max
from django.http import JsonResponse
from .forms import RegisterForm, LoginForm, ProfileForm
from .models import User
from courses.models import Course, Module, Lesson, Enrollment, LessonProgress, Certificate, Category


def register_view(request):
    """Inscription d'un nouvel apprenant"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'apprenant'
            user.save()
            login(request, user)
            messages.success(request, f"Bienvenue {user.first_name} ! Votre compte a été créé.")
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Connexion"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Content de vous revoir, {user.first_name or user.username} !")
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    """Déconnexion"""
    logout(request)
    messages.info(request, "Vous avez été déconnecté.")
    return redirect('home')


@login_required
def dashboard_view(request):
    """Router vers le bon dashboard selon le rôle"""
    user = request.user
    if user.is_admin_user:
        return admin_dashboard(request)
    elif user.is_formateur:
        return instructor_dashboard(request)
    else:
        return learner_dashboard(request)


# ═══════════════════════════════════════════════════════
# DASHBOARD APPRENANT
# ═══════════════════════════════════════════════════════

def learner_dashboard(request):
    """Tableau de bord apprenant — avec photo de profil"""
    user = request.user
    enrollments = Enrollment.objects.filter(user=user).select_related(
        'course', 'course__category', 'course__instructor'
    ).order_by('-enrolled_at')

    total_courses = enrollments.count()
    completed_courses = enrollments.filter(completed=True).count()
    in_progress = total_courses - completed_courses
    certificates = Certificate.objects.filter(user=user).select_related('course')

    # Calculer la progression pour chaque inscription
    enrollment_data = []
    for enrollment in enrollments[:6]:
        enrollment_data.append({
            'enrollment': enrollment,
            'progress': enrollment.course.get_user_progress(user),
        })

    context = {
        'enrollments': enrollments,
        'enrollment_data': enrollment_data,
        'total_courses': total_courses,
        'completed_courses': completed_courses,
        'in_progress': in_progress,
        'certificates': certificates,
    }
    return render(request, 'accounts/dashboard.html', context)


# ═══════════════════════════════════════════════════════
# DASHBOARD FORMATEUR
# ═══════════════════════════════════════════════════════

def instructor_dashboard(request):
    """Tableau de bord formateur — lister et gérer ses cours"""
    user = request.user
    courses = Course.objects.filter(instructor=user).annotate(
        student_count=Count('enrollments', distinct=True),
        lesson_count=Count('modules__lessons', distinct=True),
    ).order_by('-created_at')

    total_students = Enrollment.objects.filter(course__instructor=user).values('user').distinct().count()
    total_courses = courses.count()
    published_courses = courses.filter(is_published=True).count()

    recent_enrollments = Enrollment.objects.filter(
        course__instructor=user
    ).select_related('course', 'user').order_by('-enrolled_at')[:10]

    context = {
        'courses': courses,
        'total_students': total_students,
        'total_courses': total_courses,
        'published_courses': published_courses,
        'recent_enrollments': recent_enrollments,
    }
    return render(request, 'accounts/dashboard_instructor.html', context)


@login_required
def instructor_add_course(request):
    """Formateur : créer un nouveau cours"""
    user = request.user
    if not (user.is_formateur or user.is_admin_user):
        messages.error(request, "Accès réservé aux formateurs.")
        return redirect('dashboard')

    categories = Category.objects.all()

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        category_id = request.POST.get('category')
        level = request.POST.get('level', 'debutant')
        description = request.POST.get('description', '')
        short_description = request.POST.get('short_description', '')
        programme = request.POST.get('programme', '')
        skills = request.POST.get('skills', '')
        promo_video_url = request.POST.get('promo_video_url', '')
        duration_weeks = int(request.POST.get('duration_weeks', 4))
        is_free = request.POST.get('is_free') == 'on'

        if not title or not category_id:
            messages.error(request, "Le titre et la catégorie sont obligatoires.")
        else:
            from django.utils.text import slugify
            slug = slugify(title)
            if Course.objects.filter(slug=slug).exists():
                slug = f"{slug}-{timezone.now().strftime('%H%M%S')}"

            course = Course.objects.create(
                title=title,
                slug=slug,
                category_id=category_id,
                instructor=user,
                level=level,
                description=description,
                short_description=short_description,
                programme=programme,
                skills=skills,
                promo_video_url=promo_video_url,
                duration_weeks=duration_weeks,
                is_free=is_free,
                is_published=False,
            )
            if 'thumbnail' in request.FILES:
                course.thumbnail = request.FILES['thumbnail']
                course.save()

            messages.success(request, f"Cours « {title} » créé ! Ajoutez maintenant des modules et leçons.")
            return redirect('instructor_edit_course', course_id=course.id)

    context = {
        'categories': categories,
        'levels': Course.Level.choices,
    }
    return render(request, 'accounts/instructor_add_course.html', context)


@login_required
def instructor_edit_course(request, course_id):
    """Formateur : modifier un cours + gérer modules/leçons"""
    user = request.user
    if user.is_admin_user:
        course = get_object_or_404(Course, id=course_id)
    else:
        course = get_object_or_404(Course, id=course_id, instructor=user)

    categories = Category.objects.all()

    if request.method == 'POST':
        action = request.POST.get('action', 'update_course')

        if action == 'update_course':
            course.title = request.POST.get('title', course.title)
            course.category_id = request.POST.get('category', course.category_id)
            course.level = request.POST.get('level', course.level)
            course.description = request.POST.get('description', course.description)
            course.short_description = request.POST.get('short_description', course.short_description)
            course.programme = request.POST.get('programme', course.programme)
            course.skills = request.POST.get('skills', course.skills)
            course.promo_video_url = request.POST.get('promo_video_url', course.promo_video_url)
            course.duration_weeks = int(request.POST.get('duration_weeks', course.duration_weeks))
            course.is_free = request.POST.get('is_free') == 'on'
            if 'thumbnail' in request.FILES:
                course.thumbnail = request.FILES['thumbnail']
            course.save()
            messages.success(request, "Cours mis à jour !")

        elif action == 'add_module':
            module_title = request.POST.get('module_title', '').strip()
            module_description = request.POST.get('module_description', '')
            if module_title:
                max_order = course.modules.aggregate(m=Max('order'))['m'] or 0
                Module.objects.create(
                    course=course, title=module_title,
                    description=module_description, order=max_order + 1,
                )
                messages.success(request, f"Module « {module_title} » ajouté !")
            else:
                messages.error(request, "Le titre du module est obligatoire.")

        elif action == 'delete_module':
            module_id = request.POST.get('module_id')
            module = get_object_or_404(Module, id=module_id, course=course)
            name = module.title
            module.delete()
            messages.success(request, f"Module « {name} » supprimé.")

        elif action == 'add_lesson':
            module_id = request.POST.get('module_id')
            module = get_object_or_404(Module, id=module_id, course=course)
            lesson_title = request.POST.get('lesson_title', '').strip()
            if lesson_title:
                max_order = module.lessons.aggregate(m=Max('order'))['m'] or 0
                lesson = Lesson.objects.create(
                    module=module,
                    title=lesson_title,
                    description=request.POST.get('lesson_description', ''),
                    content_type=request.POST.get('content_type', 'video'),
                    video_url=request.POST.get('video_url', ''),
                    text_content=request.POST.get('text_content', ''),
                    duration_minutes=int(request.POST.get('duration_minutes', 5)),
                    is_preview=request.POST.get('is_preview') == 'on',
                    order=max_order + 1,
                )
                if 'lesson_file' in request.FILES:
                    lesson.file = request.FILES['lesson_file']
                    lesson.save()
                messages.success(request, f"Leçon « {lesson_title} » ajoutée !")
            else:
                messages.error(request, "Le titre de la leçon est obligatoire.")

        elif action == 'delete_lesson':
            lesson_id = request.POST.get('lesson_id')
            lesson = get_object_or_404(Lesson, id=lesson_id, module__course=course)
            name = lesson.title
            lesson.delete()
            messages.success(request, f"Leçon « {name} » supprimée.")

        elif action == 'edit_lesson':
            lesson_id = request.POST.get('lesson_id')
            lesson = get_object_or_404(Lesson, id=lesson_id, module__course=course)
            lesson.title = request.POST.get('lesson_title', lesson.title)
            lesson.description = request.POST.get('lesson_description', lesson.description)
            lesson.content_type = request.POST.get('content_type', lesson.content_type)
            lesson.video_url = request.POST.get('video_url', lesson.video_url)
            lesson.text_content = request.POST.get('text_content', lesson.text_content)
            lesson.duration_minutes = int(request.POST.get('duration_minutes', lesson.duration_minutes))
            lesson.is_preview = request.POST.get('is_preview') == 'on'
            if 'lesson_file' in request.FILES:
                lesson.file = request.FILES['lesson_file']
            lesson.save()
            messages.success(request, f"Leçon « {lesson.title} » mise à jour !")

        elif action == 'toggle_publish':
            course.is_published = not course.is_published
            course.save()
            status = "publié" if course.is_published else "mis en brouillon"
            messages.success(request, f"Cours {status} !")

        return redirect('instructor_edit_course', course_id=course.id)

    modules = course.modules.prefetch_related('lessons').order_by('order')
    from quizzes.models import Quiz
    module_quizzes = {}
    for module in modules:
        module_quizzes[module.id] = Quiz.objects.filter(module=module).order_by('order')

    context = {
        'course': course,
        'categories': categories,
        'levels': Course.Level.choices,
        'modules': modules,
        'module_quizzes': module_quizzes,
        'content_types': Lesson.ContentType.choices,
    }
    return render(request, 'accounts/instructor_edit_course.html', context)


@login_required
def instructor_delete_course(request, course_id):
    """Formateur/Admin : supprimer un cours"""
    user = request.user
    if user.is_admin_user:
        course = get_object_or_404(Course, id=course_id)
    else:
        course = get_object_or_404(Course, id=course_id, instructor=user)

    if request.method == 'POST':
        title = course.title
        course.delete()
        messages.success(request, f"Cours « {title} » supprimé définitivement.")
        return redirect('dashboard')

    return render(request, 'accounts/confirm_delete.html', {
        'object': course,
        'object_type': 'cours',
    })


# ═══════════════════════════════════════════════════════
# DASHBOARD ADMIN
# ═══════════════════════════════════════════════════════

def admin_dashboard(request):
    """Tableau de bord administrateur — vue d'ensemble complète"""
    from payments.models import Payment

    total_users = User.objects.count()
    total_learners = User.objects.filter(role='apprenant').count()
    total_instructors = User.objects.filter(role='formateur').count()
    total_courses = Course.objects.count()
    published_courses = Course.objects.filter(is_published=True).count()
    total_enrollments = Enrollment.objects.count()

    # Formateurs en attente
    pending_instructors = User.objects.filter(
        role='apprenant', is_active=True, bio__startswith='[CANDIDATURE FORMATEUR]'
    ).order_by('-date_joined')

    # Finances
    total_revenue = Payment.objects.filter(status='completed').aggregate(
        total=Sum('amount'))['total'] or 0
    monthly_revenue = Payment.objects.filter(
        status='completed',
        created_at__month=timezone.now().month,
        created_at__year=timezone.now().year,
    ).aggregate(total=Sum('amount'))['total'] or 0
    recent_payments = Payment.objects.filter(status='completed').order_by('-created_at')[:10]

    premium_count = User.objects.filter(subscription='premium').count()
    essentiel_count = User.objects.filter(subscription='essentiel').count()

    all_courses = Course.objects.annotate(
        student_count=Count('enrollments', distinct=True),
        lesson_count=Count('modules__lessons', distinct=True),
    ).select_related('category', 'instructor').order_by('-created_at')

    recent_enrollments = Enrollment.objects.select_related(
        'user', 'course'
    ).order_by('-enrolled_at')[:15]

    learner_progress = []
    active_enrollments = Enrollment.objects.filter(completed=False).select_related(
        'user', 'course'
    ).order_by('-enrolled_at')[:20]
    for e in active_enrollments:
        learner_progress.append({
            'user': e.user,
            'course': e.course,
            'progress': e.progress,
            'enrolled_at': e.enrolled_at,
        })

    categories_stats = Category.objects.annotate(
        course_total=Count('courses'),
        enrollment_total=Count('courses__enrollments')
    )

    context = {
        'total_users': total_users,
        'total_learners': total_learners,
        'total_instructors': total_instructors,
        'total_courses': total_courses,
        'published_courses': published_courses,
        'total_enrollments': total_enrollments,
        'total_revenue': total_revenue,
        'monthly_revenue': monthly_revenue,
        'recent_payments': recent_payments,
        'recent_enrollments': recent_enrollments,
        'learner_progress': learner_progress,
        'categories_stats': categories_stats,
        'pending_instructors': pending_instructors,
        'all_courses': all_courses,
        'premium_count': premium_count,
        'essentiel_count': essentiel_count,
    }
    return render(request, 'accounts/dashboard_admin.html', context)


@login_required
def admin_approve_instructor(request, user_id):
    """Admin : approuver/refuser une candidature formateur"""
    if not request.user.is_admin_user:
        messages.error(request, "Accès réservé aux administrateurs.")
        return redirect('dashboard')

    candidate = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'approve':
            candidate.role = 'formateur'
            candidate.bio = candidate.bio.replace('[CANDIDATURE FORMATEUR] ', '')
            candidate.save()
            messages.success(request, f"{candidate.get_full_name() or candidate.username} est maintenant formateur !")
        elif action == 'reject':
            candidate.bio = ''
            candidate.save()
            messages.info(request, f"Candidature de {candidate.get_full_name() or candidate.username} refusée.")
    return redirect('dashboard')


@login_required
def admin_toggle_course(request, course_id):
    """Admin : publier/suspendre/supprimer un cours"""
    if not request.user.is_admin_user:
        messages.error(request, "Accès réservé aux administrateurs.")
        return redirect('dashboard')

    course = get_object_or_404(Course, id=course_id)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'publish':
            course.is_published = True
            course.save()
            messages.success(request, f"Cours « {course.title} » publié.")
        elif action == 'unpublish':
            course.is_published = False
            course.save()
            messages.success(request, f"Cours « {course.title} » suspendu.")
        elif action == 'delete':
            title = course.title
            course.delete()
            messages.success(request, f"Cours « {title} » supprimé.")
    return redirect('dashboard')


# ═══════════════════════════════════════════════════════
# PROFIL
# ═══════════════════════════════════════════════════════

@login_required
def profile_view(request):
    """Profil utilisateur"""
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil mis à jour !")
            return redirect('profile')
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})


@login_required
def apply_instructor(request):
    """Postuler comme formateur"""
    if request.user.is_formateur:
        messages.info(request, "Vous êtes déjà formateur.")
        return redirect('dashboard')
    if request.method == 'POST':
        bio = request.POST.get('motivation', '')
        request.user.bio = f"[CANDIDATURE FORMATEUR] {bio}"
        request.user.save()
        messages.success(request, "Votre candidature a été envoyée ! L'équipe l'examinera dans les 48h.")
        return redirect('dashboard')
    return render(request, 'accounts/apply_instructor.html')
