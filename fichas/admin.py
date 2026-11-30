from django.contrib import admin
from .models import (
    PerfilUsuario, Campanha,
    EspecieModelo, TracoEspecieModelo,
    ClasseModelo, CaracteristicaClasseModelo,
    SubclasseModelo, CaracteristicaSubclasseModelo,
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

class TracoEspecieInline(admin.TabularInline):
    model = TracoEspecieModelo
    extra = 1

@admin.register(EspecieModelo)
class EspecieModeloAdmin(admin.ModelAdmin):
    list_display = ('nome', 'deslocamento_padrao', 'criado_por')
    inlines = [TracoEspecieInline]

class CaracteristicaClasseInline(admin.TabularInline):
    model = CaracteristicaClasseModelo
    extra = 1

@admin.register(ClasseModelo)
class ClasseModeloAdmin(admin.ModelAdmin):
    list_display = ('nome', 'dado_vida', 'salvaguardas_padrao', 'criado_por')
    inlines = [CaracteristicaClasseInline]

class CaracteristicaSubclasseInline(admin.TabularInline):
    model = CaracteristicaSubclasseModelo
    extra = 1

@admin.register(SubclasseModelo)
class SubclasseModeloAdmin(admin.ModelAdmin):
    list_display = ('nome', 'classe', 'criado_por')
    list_filter = ('classe',)
    inlines = [CaracteristicaSubclasseInline]

@admin.register(Personagem)
class PersonagemAdmin(admin.ModelAdmin):
    list_display = ('nome', 'raca', 'classe_nivel', 'jogador', 'campanha', 'atualizado_em')
    list_filter = ('campanha', 'jogador', 'classe_modelo', 'especie_modelo')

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
