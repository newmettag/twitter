from django.urls import path
from . import views

urlpatterns = [
    path('', views.feed, name='feed'),
    path('new/', views.create_post, name='create_post'),
    path('signup/', views.SignUpView.as_view(), name='signup'),
    path('profile/<str:username>/', views.profile, name='profile'),
    path('like/<int:post_id>/', views.like_post, name='like_post'),
    path('comment/<int:post_id>/', views.add_comment, name='add_comment'),
    path('settings/profile/', views.edit_profile, name='edit_profile'),
    path('post/<int:post_id>/delete/', views.delete_post, name='delete_post'),
path('comment/<int:comment_id>/delete/', views.delete_comment, name='delete_comment'),
path('notifications/', views.notifications_view, name='notifications'),
path('settings/delete-account/', views.delete_account, name='delete_account'),


]
