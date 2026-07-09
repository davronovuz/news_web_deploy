from django.urls import path
from .views import home_page,detail_page,ContactPage,sport_news_page

urlpatterns=[
    path('',home_page,name='home'),
    path('sports/',sport_news_page,name='sports'),
    path('contact/',ContactPage.as_view(),name='c'),
    path('new/<slug:slug>/',detail_page,name='detail'),
]