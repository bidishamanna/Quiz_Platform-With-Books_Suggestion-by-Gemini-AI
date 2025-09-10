from django.shortcuts import render


from django.shortcuts import render,redirect
from category.models import Category
from subject.models import Subject
from django.shortcuts import render
from category.models import Category
from subject.models import Subject


from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from category.models import Category
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from question_sets.models import Set

def home(request):
    categories = Category.objects.filter(delflag=False)
    return render(request, 'about/home.html', {'categories': categories})


from django.shortcuts import render, get_object_or_404
# from .models import Category, Set
from django.http import JsonResponse

# def get_sets(request, category_slug):
#     # Fetch category by slug (not deleted)
#     category = get_object_or_404(Category, slug=category_slug, delflag=False)
    
#     # Fetch sets belonging to the category (not deleted)
#     sets = Set.objects.filter(category=category, delflag=False).values("id", "name")
    
#     if not sets:
#         return JsonResponse({"message": "No sets found for this category."}, status=404)
    
#     return JsonResponse(list(sets), safe=False)

def category_sets_page(request, category_slug):
    # Fetch category by slug (not deleted)
    category = get_object_or_404(Category, slug=category_slug, delflag=False)
    
    # Fetch sets belonging to the category (not deleted)
    sets = Set.objects.filter(category=category, delflag=False)
    
    return render(request, 'about/category_sets_page.html', {'category': category, 'sets': sets})

# from django.shortcuts import render, get_object_or_404
# # from .models import Category, Set

# def category_view(request, category_id):
#     # Fetch category by ID (not deleted)
#     category = get_object_or_404(Category, id=category_id, delflag=False)
    
#     # Fetch sets belonging to the category (not deleted)
#     sets = Set.objects.filter(category=category, delflag=False)
    
#     return render(request, 'about/category_view.html', {'category': category, 'sets': sets})

def contact(request):
    return render(request,'about/contact.html')

def about(request):
    return render(request,'about/about.html')

from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Sum
from questions.models import UserAnswer, Attempt
from account.models import User
from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Count, Q
# from .models import UserAnswer
from django.db.models import Count, Q, Subquery, OuterRef

def home_leaderboard_view(request):
    """
    Returns all highest scorers from each set (username, score, category, set).
    - Only considers the LATEST attempt per student.
    - Skips sets with no attempts or 0 score.
    """
    leaderboard = []

    for quiz_set in Set.objects.all():
        # ✅ Unique users who attempted this set
        users = set(
            Attempt.objects.filter(set=quiz_set).values_list("user", flat=True)
        )

        user_scores = []   # store latest score/user
        max_score = 0

        for user_id in users:
            # Latest attempt per user in this set
            latest_attempt = (
                Attempt.objects.filter(set=quiz_set, user_id=user_id)
                .order_by("-started_at")
                .first()
            )

            if not latest_attempt:
                continue

            # Correct answers count = score
            score = UserAnswer.objects.filter(
                attempt=latest_attempt, is_correct=True
            ).count()

            # Track max score
            if score > max_score:
                max_score = score

            user_scores.append({
                "user__username": latest_attempt.user.username,
                "attempt__set__name": quiz_set.name,
                "attempt__set__category__name": quiz_set.category.name,
                "score": score
            })

        # ✅ Add all users who matched the max score (and score > 0)
        if max_score > 0:
            for u in user_scores:
                if u["score"] == max_score:
                    leaderboard.append(u)

    # AJAX → return JSON
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({"leaderboard": leaderboard})

    # Normal page render
    return render(request, "home_leaderboard.html", {"leaderboard": leaderboard})
