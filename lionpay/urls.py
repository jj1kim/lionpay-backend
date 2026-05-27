from django.urls import path

from .views import (
    SignupView,
    LoginView,
    MeView,
    UserDetailView,
    UserListView,
    TransferView,
    TransactionListView,
)

urlpatterns = [
    path('auth/signup/', SignupView.as_view()),
    path('auth/login/', LoginView.as_view()),
    path('users/me/', MeView.as_view()),
    path('users/<int:pk>/', UserDetailView.as_view()),
    path('users/', UserListView.as_view()),
    path('transfer/', TransferView.as_view()),
    path('transactions/', TransactionListView.as_view()),
]
