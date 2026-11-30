from django.urls import path
from . import views

urlpatterns = [
    # Autenticação
    path('login/', views.login_view, name='login'),
    path('cadastro/', views.cadastro_view, name='cadastro'),
    path('logout/', views.logout_view, name='logout'),

    # Fichas & Personagens
    path('', views.lista_personagens, name='lista_personagens'),
    path('personagem/novo/', views.criar_personagem, name='criar_personagem'),
    path('personagem/<int:pk>/', views.ficha_detalhe, name='ficha_detalhe'),
    path('personagem/<int:pk>/editar/', views.editar_personagem, name='editar_personagem'),
    path('personagem/<int:pk>/excluir/', views.excluir_personagem, name='excluir_personagem'),
    path('personagem/<int:pk>/vincular-campanha/', views.vincular_campanha_personagem, name='vincular_campanha_personagem'),

    # Campanhas (Mestre)
    path('campanhas/', views.lista_campanhas, name='lista_campanhas'),
    path('campanhas/nova/', views.criar_campanha, name='criar_campanha'),
    path('campanhas/<int:pk>/', views.detalhe_campanha, name='detalhe_campanha'),
    path('campanhas/<int:pk>/editar/', views.editar_campanha, name='editar_campanha'),
    path('campanhas/<int:pk>/excluir/', views.excluir_campanha, name='excluir_campanha'),
    path('campanhas/<int:pk>/vincular/', views.campanha_vincular_ficha, name='campanha_vincular_ficha'),
    path('campanhas/<int:pk>/desvincular/<int:personagem_pk>/', views.campanha_desvincular_ficha, name='campanha_desvincular_ficha'),

    # Gerenciar Dados de Ficha — Catálogo do Mestre (Classes, Subclasses, Espécies)
    path('gerenciar-dados/', views.gerenciar_dados_ficha, name='gerenciar_dados_ficha'),
    path('api/catalogo/crud/<str:tipo>/', views.api_catalogo_crud, name='api_catalogo_crud'),

    # APIs de edição inline, aplicação automática & modais da ficha
    path('api/personagem/<int:pk>/salvar-geral/', views.api_salvar_geral, name='api_salvar_geral'),
    path('api/personagem/<int:pk>/aplicar-catalogo/', views.api_aplicar_catalogo, name='api_aplicar_catalogo'),
    path('api/personagem/<int:pk>/foto/', views.api_foto_personagem, name='api_foto_personagem'),
    path('api/personagem/<int:pk>/pv/', views.api_atualizar_pv, name='api_atualizar_pv'),
    path('api/personagem/<int:pk>/salvaguarda/', views.api_toggle_salvaguarda, name='api_toggle_salvaguarda'),
    path('api/personagem/<int:pk>/pericia/<int:pericia_id>/', views.api_toggle_pericia, name='api_toggle_pericia'),
    path('api/personagem/<int:pk>/crud/<str:tipo>/', views.api_item_crud, name='api_item_crud'),
    path('api/personagem/<int:pk>/log/', views.api_registrar_log, name='api_registrar_log'),
    path('api/personagem/<int:pk>/log/limpar/', views.api_limpar_logs, name='api_limpar_logs'),
]
