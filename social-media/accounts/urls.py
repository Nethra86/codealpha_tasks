from django.urls import path
from . import views
urlpatterns = [
    path("register/", views.register, name="register"),
    path("login/", views.user_login, name="login"),
    path("logout/", views.user_logout, name="logout"),
    path("profile/<str:username>/", views.profile, name="profile"),
    path("profile/<str:username>/follow/", views.follow_toggle, name="follow_toggle"),
    path("edit-profile/", views.edit_profile, name="edit_profile"),
]
