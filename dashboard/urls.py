from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('predict/', views.predict, name='predict'),
    path('technical/', views.technical, name='technical'),
    path('portfolio/', views.portfolio, name='portfolio'),
    path('portfolio/add/', views.add_stock, name='add_stock'),
    path('news/', views.news, name='news'),
    path('api/chart/<str:ticker>/<str:period>/', views.api_chart_data, name='api_chart_data'),
    path('api/predict/<str:ticker>/', views.api_predict_stock, name='api_predict_stock'),
    path('api/technical/<str:ticker>/', views.api_technical_data, name='api_technical_data'),
    path('api/export/<str:ticker>/<str:period>/', views.api_export_data, name='api_export_data'),
    path('signup/', views.signup, name='signup'),
    path('logout/', views.custom_logout, name='logout'),
]
