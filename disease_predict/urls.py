from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("home/", views.home, name="home"),
    path("upload/", views.upload_view, name="upload"),
    path("chat/", views.chat_view, name="chat"),
    path("catalog/", views.catalog_view, name="catalog"),
    path("get_response/", views.get_response, name="get_response"),
    path("sprinkler/", views.sprinkler_view, name="sprinkler"),
    path("home_recommend/", views.home_recommend, name="home_recommend"),
    path('dashboard/', views.dashboard_view, name='dashboard'),
]
