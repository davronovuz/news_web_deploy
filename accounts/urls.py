from django.urls import path
from .views import profile_page

urlpatterns=[
    path('profile/<int:pk>/',profile_page,name='p'),
]