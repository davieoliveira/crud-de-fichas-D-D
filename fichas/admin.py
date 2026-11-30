from django.contrib import admin
from .models import (
    PerfilUsuario, Campanha,
    Personagem, Pericia, AcaoCombate, Magia,
    Recurso, CaracteristicaClasse, CaracteristicaEspecie,
    Idioma, ItemEquipamento, MembroGrupo, RegistroLog
)

@admin.register(PerfilUsuario)
class PerfilUsuarioAdmin(admin.ModelAdmin):
    list_display = ('user', 'papel')
    list_filter = ('papel',)

@admin.register(Campanha)
class CampanhaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'mestre', 'ato_atual', 'ativa', 'atualizada_em')
    list_filter = ('ativa', 'mestre')

@admin.register(Personagem)
class PersonagemAdmin(admin.ModelAdmin):
    list_display = ('nome', 'classe_nivel', 'jogador', 'campanha', 'atualizado_em')
    list_filter = ('campanha', 'jogador')

admin.site.register(Pericia)
admin.site.register(AcaoCombate)
admin.site.register(Magia)
admin.site.register(Recurso)
admin.site.register(CaracteristicaClasse)
admin.site.register(CaracteristicaEspecie)
admin.site.register(Idioma)
admin.site.register(ItemEquipamento)
admin.site.register(MembroGrupo)
admin.site.register(RegistroLog)
