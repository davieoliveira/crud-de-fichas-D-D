from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_personagens, name='lista_personagens'),
    path('personagem/novo/', views.criar_personagem, name='criar_personagem'),
    path('personagem/<int:pk>/', views.ficha_detalhe, name='ficha_detalhe'),
    path('personagem/<int:pk>/editar/', views.editar_personagem, name='editar_personagem'),
    path('personagem/<int:pk>/excluir/', views.excluir_personagem, name='excluir_personagem'),

    # APIs de edição inline & modais
    path('api/personagem/<int:pk>/salvar-geral/', views.api_salvar_geral, name='api_salvar_geral'),
    path('api/personagem/<int:pk>/foto/', views.api_foto_personagem, name='api_foto_personagem'),
    path('api/personagem/<int:pk>/pv/', views.api_atualizar_pv, name='api_atualizar_pv'),
    path('api/personagem/<int:pk>/salvaguarda/', views.api_toggle_salvaguarda, name='api_toggle_salvaguarda'),
    path('api/personagem/<int:pk>/pericia/<int:pericia_id>/', views.api_toggle_pericia, name='api_toggle_pericia'),
    path('api/personagem/<int:pk>/crud/<str:tipo>/', views.api_item_crud, name='api_item_crud'),
    path('api/personagem/<int:pk>/log/', views.api_registrar_log, name='api_registrar_log'),
    path('api/personagem/<int:pk>/log/limpar/', views.api_limpar_logs, name='api_limpar_logs'),
]
