from django.contrib import admin
from .models import (
    Personagem, Pericia, AcaoCombate, Magia,
    Recurso, CaracteristicaClasse, CaracteristicaEspecie,
    Idioma, ItemEquipamento, MembroGrupo, RegistroLog
)

admin.site.register(Personagem)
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
