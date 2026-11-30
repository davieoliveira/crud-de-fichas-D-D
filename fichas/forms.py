from django import forms
from .models import Personagem

class PersonagemNovoForm(forms.ModelForm):
    class Meta:
        model = Personagem
        fields = [
            'nome', 'subtitulo', 'raca', 'classe_nivel', 'nivel',
            'antecedente', 'alinhamento', 'pv_max', 'ca', 'iniciativa_bonus',
            'deslocamento', 'forca', 'destreza', 'constituicao',
            'inteligencia', 'sabedoria', 'carisma', 'retrato', 'retrato_url'
        ]
