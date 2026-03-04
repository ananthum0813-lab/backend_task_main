from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from calculator.views import RegisterView, LoginView,LogoutView
from calculator.views import AddView,SubtractView,MultiplyView,DivideView


urlpatterns = [

    # Authentication endpoints
    path("register/",      RegisterView.as_view()),
    path("login/",         LoginView.as_view()),
    path("logout/",        LogoutView.as_view()),
    path("token/refresh/", TokenRefreshView.as_view()),

     # Arithmetic operations endpoints
    path("add/",           AddView.as_view()),
    path("subtract/",      SubtractView.as_view()),
    path("multiply/",      MultiplyView.as_view()),
    path("divide/",        DivideView.as_view()),
]