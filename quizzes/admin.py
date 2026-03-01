from django.contrib import admin
from .models import Quiz, Question, Choice, QuizAttempt


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 4  # 4 choix par défaut


class QuestionInline(admin.StackedInline):
    model = Question
    extra = 1
    fields = ['text', 'hint', 'explanation', 'points', 'order']


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ['title', 'module', 'quiz_type', 'passing_score', 'question_count', 'order']
    list_filter = ['quiz_type', 'module__course']
    list_editable = ['quiz_type', 'order']
    inlines = [QuestionInline]

    fieldsets = (
        (None, {
            'fields': ('module', 'title', 'description', 'quiz_type', 'order')
        }),
        ('Paramètres', {
            'fields': ('passing_score', 'time_limit_minutes', 'max_attempts'),
            'description': 'Test intermédiaire = 100%, 5 questions | Examen = 80%, 10 questions'
        }),
    )


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'quiz', 'points', 'order']
    list_filter = ['quiz__module__course', 'quiz']
    search_fields = ['text']
    inlines = [ChoiceInline]
    fields = ['quiz', 'text', 'hint', 'explanation', 'points', 'order']


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ['user', 'quiz', 'score_percent', 'passed', 'started_at']
    list_filter = ['passed', 'quiz__module__course']
    readonly_fields = ['started_at', 'completed_at']
