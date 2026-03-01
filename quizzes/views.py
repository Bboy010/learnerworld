"""
Vues Quiz — Tests intermédiaires et examens de chapitre
- Test intermédiaire : 100% requis, indices uniquement (pas de réponses)
- Examen de chapitre : 80% requis, indices + explications après correction
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Quiz, QuizAttempt, QuizAnswer


@login_required
def take_quiz(request, quiz_id):
    """Afficher le quiz pour le passer"""
    quiz = get_object_or_404(Quiz, id=quiz_id)
    user = request.user

    # Vérifier le nombre de tentatives
    attempts_count = QuizAttempt.objects.filter(user=user, quiz=quiz).count()
    if quiz.max_attempts > 0 and attempts_count >= quiz.max_attempts:
        messages.warning(request, f"Vous avez atteint le nombre maximum de tentatives ({quiz.max_attempts}).")
        return redirect('quiz_results', quiz_id=quiz.id)

    # Vérifier si déjà réussi
    already_passed = QuizAttempt.objects.filter(user=user, quiz=quiz, passed=True).exists()

    questions = quiz.questions.prefetch_related('choices').all()

    context = {
        'quiz': quiz,
        'questions': questions,
        'attempts_count': attempts_count,
        'already_passed': already_passed,
    }
    return render(request, 'quizzes/take_quiz.html', context)


@login_required
def submit_quiz(request, quiz_id):
    """Corriger et enregistrer une tentative"""
    if request.method != 'POST':
        return redirect('take_quiz', quiz_id=quiz_id)

    quiz = get_object_or_404(Quiz, id=quiz_id)
    user = request.user
    questions = quiz.questions.prefetch_related('choices').all()

    # Créer la tentative
    attempt = QuizAttempt.objects.create(
        user=user, quiz=quiz,
        total_points=quiz.total_points,
        completed_at=timezone.now()
    )

    # Corriger chaque réponse
    score = 0
    for question in questions:
        choice_id = request.POST.get(f'question_{question.id}')
        if choice_id:
            try:
                choice = question.choices.get(id=choice_id)
                is_correct = choice.is_correct
                if is_correct:
                    score += question.points

                QuizAnswer.objects.create(
                    attempt=attempt,
                    question=question,
                    selected_choice=choice,
                    is_correct=is_correct
                )
            except Exception:
                pass

    # Calculer le résultat
    attempt.score = score
    percent = attempt.score_percent
    attempt.passed = percent >= quiz.passing_score
    attempt.save()

    if attempt.passed:
        messages.success(request, f"Bravo ! Vous avez réussi avec {percent}% ! 🎉")
    else:
        if quiz.is_intermediate:
            messages.warning(
                request,
                f"Score : {percent}%. Il faut 100% pour valider ce test. "
                f"Consultez les indices pour vous améliorer !"
            )
        else:
            messages.warning(
                request,
                f"Score : {percent}%. Il faut {quiz.passing_score}% minimum. "
                f"Révisez les explications et réessayez !"
            )

    return redirect('quiz_result_detail', attempt_id=attempt.id)


@login_required
def quiz_result_detail(request, attempt_id):
    """
    Détail d'une tentative — affichage adapté au type de quiz
    - Intermédiaire : indices uniquement, PAS de bonne réponse
    - Examen : indices + explication + correction complète
    """
    attempt = get_object_or_404(
        QuizAttempt.objects.select_related('quiz', 'quiz__module', 'quiz__module__course'),
        id=attempt_id, user=request.user
    )
    quiz = attempt.quiz
    answers = attempt.answers.select_related('question', 'selected_choice').all()

    # Enrichir les réponses avec les choix possibles
    results = []
    for answer in answers:
        question = answer.question
        all_choices = question.choices.all()
        correct_choice = all_choices.filter(is_correct=True).first()

        results.append({
            'question': question,
            'selected': answer.selected_choice,
            'correct': correct_choice,
            'is_correct': answer.is_correct,
            'all_choices': all_choices,
            'hint': question.hint,
            'explanation': question.explanation,
        })

    context = {
        'attempt': attempt,
        'quiz': quiz,
        'results': results,
        'is_intermediate': quiz.is_intermediate,
        'is_exam': quiz.is_exam,
        'course': quiz.module.course,
    }
    return render(request, 'quizzes/result_detail.html', context)


@login_required
def quiz_results(request, quiz_id):
    """Historique des tentatives"""
    quiz = get_object_or_404(Quiz, id=quiz_id)
    attempts = QuizAttempt.objects.filter(user=request.user, quiz=quiz)

    context = {
        'quiz': quiz,
        'attempts': attempts,
        'course': quiz.module.course,
    }
    return render(request, 'quizzes/results.html', context)
