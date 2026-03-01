"""
Modèles Quiz — Évaluations intermédiaires et examens de chapitre
- Quiz intermédiaire : 5 questions, 100% requis, indices (pas de réponses)
- Examen de chapitre : 10 questions, 80% requis, indices + explications
"""
from django.db import models
from django.conf import settings
from courses.models import Module


class Quiz(models.Model):
    """Quiz lié à un module de cours"""

    class QuizType(models.TextChoices):
        INTERMEDIATE = 'intermediate', 'Test intermédiaire (5 questions, 100%)'
        EXAM = 'exam', 'Examen de chapitre (10 questions, 80%)'

    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='quizzes', verbose_name="Module")
    title = models.CharField(max_length=200, verbose_name="Titre du quiz")
    description = models.TextField(blank=True, verbose_name="Instructions")
    quiz_type = models.CharField(
        max_length=20, choices=QuizType.choices, default=QuizType.INTERMEDIATE,
        verbose_name="Type de quiz"
    )
    # Score minimum auto-calculé selon le type, mais modifiable
    passing_score = models.PositiveIntegerField(
        default=100, verbose_name="Score minimum (%)",
        help_text="Intermédiaire = 100%, Examen = 80%"
    )
    time_limit_minutes = models.PositiveIntegerField(
        default=0, verbose_name="Limite de temps (min)",
        help_text="0 = pas de limite"
    )
    max_attempts = models.PositiveIntegerField(
        default=0, verbose_name="Tentatives max",
        help_text="0 = illimité"
    )
    order = models.PositiveIntegerField(default=0, verbose_name="Ordre dans le module")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Quiz"
        verbose_name_plural = "Quiz"
        ordering = ['order']

    def __str__(self):
        type_label = "📝" if self.quiz_type == 'intermediate' else "📋"
        return f"{type_label} {self.title}"

    def save(self, *args, **kwargs):
        # Auto-set passing score selon le type
        if not self.pk:  # Seulement à la création
            if self.quiz_type == self.QuizType.INTERMEDIATE:
                self.passing_score = 100
            elif self.quiz_type == self.QuizType.EXAM:
                self.passing_score = 80
        super().save(*args, **kwargs)

    @property
    def question_count(self):
        return self.questions.count()

    @property
    def total_points(self):
        return self.questions.aggregate(total=models.Sum('points'))['total'] or 0

    @property
    def is_intermediate(self):
        return self.quiz_type == self.QuizType.INTERMEDIATE

    @property
    def is_exam(self):
        return self.quiz_type == self.QuizType.EXAM

    @property
    def expected_questions(self):
        """Nombre de questions attendu selon le type"""
        return 5 if self.is_intermediate else 10


class Question(models.Model):
    """Question QCM dans un quiz"""
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions', verbose_name="Quiz")
    text = models.TextField(verbose_name="Question")
    # Indice : affiché quand l'apprenant se trompe (au lieu de la réponse)
    hint = models.TextField(
        blank=True, verbose_name="Indice",
        help_text="Affiché quand l'apprenant se trompe (obligatoire pour les tests intermédiaires)"
    )
    # Explication : affichée uniquement dans les examens de chapitre après correction
    explanation = models.TextField(
        blank=True, verbose_name="Explication",
        help_text="Affichée uniquement après l'examen de chapitre (pas les tests intermédiaires)"
    )
    points = models.PositiveIntegerField(default=1, verbose_name="Points")
    order = models.PositiveIntegerField(default=0, verbose_name="Ordre")

    class Meta:
        verbose_name = "Question"
        verbose_name_plural = "Questions"
        ordering = ['order']

    def __str__(self):
        return f"Q{self.order}: {self.text[:80]}"


class Choice(models.Model):
    """Choix de réponse pour une question QCM"""
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices', verbose_name="Question")
    text = models.CharField(max_length=500, verbose_name="Réponse")
    is_correct = models.BooleanField(default=False, verbose_name="Correcte")

    class Meta:
        verbose_name = "Choix"
        verbose_name_plural = "Choix"

    def __str__(self):
        mark = "✓" if self.is_correct else "✗"
        return f"{mark} {self.text[:60]}"


class QuizAttempt(models.Model):
    """Tentative de quiz par un apprenant"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='quiz_attempts')
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='attempts')
    score = models.PositiveIntegerField(default=0, verbose_name="Score obtenu")
    total_points = models.PositiveIntegerField(default=0, verbose_name="Total points")
    passed = models.BooleanField(default=False, verbose_name="Réussi")
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Tentative"
        verbose_name_plural = "Tentatives"
        ordering = ['-started_at']

    def __str__(self):
        status = "✓" if self.passed else "✗"
        return f"{status} {self.user.username} - {self.quiz.title} ({self.score_percent}%)"

    @property
    def score_percent(self):
        if self.total_points == 0:
            return 0
        return int((self.score / self.total_points) * 100)

    @property
    def attempt_number(self):
        return QuizAttempt.objects.filter(
            user=self.user, quiz=self.quiz, started_at__lte=self.started_at
        ).count()


class QuizAnswer(models.Model):
    """Réponse individuelle dans une tentative"""
    attempt = models.ForeignKey(QuizAttempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_choice = models.ForeignKey(Choice, on_delete=models.CASCADE)
    is_correct = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Réponse"
        verbose_name_plural = "Réponses"
        unique_together = ['attempt', 'question']
