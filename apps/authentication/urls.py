from django.urls import path
from .views import LoginView,RefreshTokenView, LogoutView,CurrentUserView

urlpatterns = [
    path('login', LoginView.as_view(),name = "login"),
    path('refresh', RefreshTokenView.as_view(), name ="refresh_token"),
    path('logout', LogoutView.as_view(), name = "logout"),
    path('me',CurrentUserView.as_view(),name="current-user")
]
