from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.room_create, name='room_create'),
    path('<int:pk>/detail/', views.room_detail, name='room_detail'),
    path('<int:pk>/update/', views.room_update, name='room_update'),
    path('<int:pk>/delete/', views.room_delete, name='room_delete'),
]
