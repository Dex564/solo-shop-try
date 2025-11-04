from django.urls import path
from . import views

from django.contrib.auth.views import LogoutView



app_name = 'users_auth'

urlpatterns = [
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', LogoutView.as_view(next_page='main:main_page'), name='logout'),
]
