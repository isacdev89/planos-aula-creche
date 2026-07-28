from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('plano/novo/', views.plano_novo, name='plano_novo'),
    path('plano/<int:pk>/', views.plano_detalhe, name='plano_detalhe'),
    path('plano/<int:pk>/editar/', views.plano_editar, name='plano_editar'),
    path('plano/<int:pk>/excluir/', views.plano_excluir, name='plano_excluir'),
    path('plano/<int:plano_pk>/atividade/nova/', views.atividade_nova, name='atividade_nova'),
    path('atividade/<int:pk>/editar/', views.atividade_editar, name='atividade_editar'),
    path('atividade/<int:pk>/excluir/', views.atividade_excluir, name='atividade_excluir'),
    path('plano/<int:pk>/exportar-docx/', views.plano_exportar_docx, name='plano_exportar_docx'),
    path('escola/nova/', views.escola_nova, name='escola_nova'),
    path('educadora/nova/', views.educadora_nova, name='educadora_nova'),
]
