"""
Vues du blog LearnerWorld
"""
from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from .models import Article, ArticleCategory


def blog_list(request):
    """Liste des articles avec pagination et filtres"""
    articles = Article.objects.filter(status='published').select_related('author', 'category')

    # Filtre par catégorie
    category_slug = request.GET.get('categorie')
    if category_slug:
        articles = articles.filter(category__slug=category_slug)

    # Pagination — 6 articles par page
    paginator = Paginator(articles, 6)
    page = request.GET.get('page', 1)
    articles_page = paginator.get_page(page)

    # Article mis en avant (le plus récent avec featured=True)
    featured = Article.objects.filter(status='published', featured=True).first()

    context = {
        'articles': articles_page,
        'featured': featured,
        'categories': ArticleCategory.objects.all(),
        'current_category': category_slug,
    }
    return render(request, 'blog/list.html', context)


def blog_article(request, slug):
    """Détail d'un article"""
    article = get_object_or_404(Article, slug=slug, status='published')

    # Articles similaires (même catégorie)
    related = Article.objects.filter(
        status='published', category=article.category
    ).exclude(id=article.id)[:3]

    context = {
        'article': article,
        'related_articles': related,
    }
    return render(request, 'blog/article.html', context)
