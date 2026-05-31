from django.urls import path
from . import views

urlpatterns = [
    path("create/", views.seed, name="seed"),
    path("get/", views.get_all_products, name="products"),
    path('books/', views.books_view, name='books'),
    path('readers/', views.readers_view, name='readers')
]