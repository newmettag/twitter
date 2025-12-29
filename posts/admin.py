from django.contrib import admin
from .models import Post, Comment, Notification

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    # Какие колонки показывать в списке
    list_display = ('author', 'content', 'created_at')
    # По каким полям можно искать
    search_fields = ('content', 'author__username')
    # Фильтр справа
    list_filter = ('created_at', 'author')

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('author', 'post', 'text', 'created_at')
    search_fields = ('text',)

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'sender', 'notification_type', 'is_read', 'created_at')
