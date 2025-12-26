from django.urls import path
from . import views
from .views import MyActivityView, post_list_create, post_detail, create_comment, toggle_post_like, edit_or_delete_comment, edit_or_delete_post


app_name='community'

urlpatterns = [
    path('my-activity/', MyActivityView.as_view(), name='my-activity'),
    path('posts/', views.post_list_create, name='post_list_create'),
    path('posts/<int:post_id>/detail/', views.post_detail, name='post_detail'),
    path('posts/<int:post_id>/comments/', views.create_comment, name='create_comment'),
    path('posts/<int:post_id>/like/', views.toggle_post_like, name='toggle_post_like'),
    path('comments/<int:comment_id>/', views.edit_or_delete_comment, name='edit_or_delete_comment'),
    path('posts/<int:post_id>/', views.edit_or_delete_post, name='edit_or_delete_post'),

]