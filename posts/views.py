from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.db.models import Q
from django.contrib import messages
from .models import Post, Comment, Notification

# 1. Лента новостей с поиском и счетчиком уведомлений
def feed(request):
    query = request.GET.get('q')
    if query:
        posts = Post.objects.filter(Q(content__icontains=query) | Q(author__username__icontains=query))
    else:
        posts = Post.objects.all()
    
    unread_count = 0
    if request.user.is_authenticated:
        unread_count = request.user.notifications.filter(is_read=False).count()
        
    return render(request, 'posts/feed.html', {
        'posts': posts, 
        'unread_count': unread_count,
        'query': query
    })

# 2. Создание поста
@login_required
def create_post(request):
    if request.method == 'POST':
        Post.objects.create(
            author=request.user,
            content=request.POST.get('content'),
            image=request.FILES.get('image'),
            video=request.FILES.get('video')
        )
        return redirect('feed')
    return render(request, 'posts/create_post.html')

# 3. Лайки
@login_required
def like_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if post.likes.filter(id=request.user.id).exists():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)
        if post.author != request.user:
            Notification.objects.create(
                recipient=post.author, 
                sender=request.user, 
                post=post, 
                notification_type='L' # Используем 'L' согласно модели Notification
            )
    return redirect('feed')

# 4. Комментарии
@login_required
def add_comment(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if request.method == 'POST':
        Comment.objects.create(post=post, author=request.user, text=request.POST.get('text'))
        if post.author != request.user:
            Notification.objects.create(
                recipient=post.author, 
                sender=request.user, 
                post=post, 
                notification_type='C' # Используем 'C' согласно модели Notification
            )
    return redirect('feed')

# 5. Страница уведомлений
@login_required
def notifications_view(request):
    notifications = request.user.notifications.all()
    notifications.filter(is_read=False).update(is_read=True)
    return render(request, 'posts/notifications.html', {'notifications': notifications})

# 6. Профиль пользователя
def profile(request, username):
    user_profile = get_object_or_404(User, username=username)
    posts = Post.objects.filter(author=user_profile)
    return render(request, 'posts/profile.html', {'user_profile': user_profile, 'posts': posts})

# 7. Редактирование профиля
@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = UserChangeForm(request.POST, instance=request.user)
        allowed = ['username', 'first_name', 'last_name', 'email']
        for field in list(form.fields.keys()):
            if field not in allowed: del form.fields[field]
            
        if form.is_valid():
            form.save()
            messages.success(request, "Профиль обновлен!")
            return redirect('profile', username=request.user.username)
    else:
        form = UserChangeForm(instance=request.user)
        allowed = ['username', 'first_name', 'last_name', 'email']
        for field in list(form.fields.keys()):
            if field not in allowed: del form.fields[field]
    return render(request, 'posts/edit_profile.html', {'form': form})

# 8. Регистрация ( SignUpView - Которого не хватало! )
class SignUpView(CreateView):
    form_class = UserCreationForm
    success_url = reverse_lazy('login')
    template_name = 'registration/signup.html'

# 9. Удаление поста
@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if post.author == request.user:
        post.delete()
    return redirect('feed')

# 10. Удаление комментария
@login_required
def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    if comment.author == request.user or comment.post.author == request.user:
        comment.delete()
    return redirect('feed')
from django.contrib.auth import logout

@login_required
def delete_account(request):
    if request.method == 'POST':
        user = request.user
        user.delete() # Удаляет пользователя и всё связанное (CASCADE)
        messages.success(request, "Ваш аккаунт и все данные были успешно удалены.")
        return redirect('feed')
    return render(request, 'registration/delete_confirm.html')
