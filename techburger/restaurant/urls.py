from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/manager/', views.ManagerSignUpView.as_view(), name='manager_signup'),
    path('signup/customer/', views.CustomerSignUpView.as_view(), name='customer_signup'),
    path('login/', auth_views.LoginView.as_view(template_name='restaurant/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('ingredients/', views.ingredient_list, name='ingredient_list'),
    path('ingredients/add/', views.ingredient_create, name='ingredient_create'),
    path('ingredients/<int:pk>/update/', views.ingredient_update, name='ingredient_update'),
    path('ingredients/<int:pk>/delete/', views.ingredient_delete, name='ingredient_delete'),
    path('burgers/', views.burger_list, name='burger_list'),
    path('burgers/add/', views.burger_create, name='burger_create'),
    path('burgers/<int:pk>/update/', views.burger_update, name='burger_update'),
    path('burgers/<int:pk>/delete/', views.burger_delete, name='burger_delete'),
    path('menu/', views.burger_menu, name='burger_menu'),
    path('cart/add/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.view_cart, name='view_cart'),
    path('cart/remove/<int:pk>/', views.remove_from_cart, name='remove_from_cart'), # Add this URL
    path('checkout/', views.checkout, name='checkout'),
]