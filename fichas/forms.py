from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import (
    Personagem, Campanha, PerfilUsuario,
    EspecieModelo, ClasseModelo, SubclasseModelo
)


class CadastroUsuarioForm(UserCreationForm):
    first_name = forms.CharField(max_length=150, required=True, label='Nome')
    email = forms.EmailField(required=False, label='E-mail (opcional)')
    papel = forms.ChoiceField(
        choices=PerfilUsuario.PAPEL_CHOICES,
        initial=PerfilUsuario.PAPEL_JOGADOR,
        label='Tipo de Conta',
        widget=forms.RadioSelect
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'email', 'papel')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name']
        user.email = self.cleaned_data.get('email', '')
        if commit:
            user.save()
            perfil, _ = PerfilUsuario.objects.get_or_create(user=user)
            perfil.papel = self.cleaned_data['papel']
            perfil.save()
        return user


class CampanhaForm(forms.ModelForm):
    class Meta:
        model = Campanha
        fields = ['nome', 'ato_atual', 'descricao', 'ativa']
        widgets = {
            'descricao': forms.Textarea(attrs={'rows': 4}),
        }


class PersonagemNovoForm(forms.ModelForm):
    especie_modelo = forms.ModelChoiceField(
        queryset=EspecieModelo.objects.all(),
        required=False,
        empty_label='-- Selecione uma Espécie do Catálogo (ou preencha livremente abaixo) --',
        label='Espécie / Raça (Catálogo do Mestre)'
    )
    classe_modelo = forms.ModelChoiceField(
        queryset=ClasseModelo.objects.all(),
        required=False,
        empty_label='-- Selecione uma Classe do Catálogo (ou preencha livremente abaixo) --',
        label='Classe (Catálogo do Mestre)'
    )
    subclasse_modelo = forms.ModelChoiceField(
        queryset=SubclasseModelo.objects.select_related('classe').all(),
        required=False,
        empty_label='-- Nenhuma / Selecione a Subclasse --',
        label='Subclasse (Catálogo do Mestre)'
    )

    class Meta:
        model = Personagem
        fields = [
            'nome', 'subtitulo',
            'especie_modelo', 'raca',
            'classe_modelo', 'subclasse_modelo', 'classe_nivel', 'nivel',
            'antecedente', 'alinhamento', 'pv_max', 'ca', 'iniciativa_bonus',
            'deslocamento', 'forca', 'destreza', 'constituicao',
            'inteligencia', 'sabedoria', 'carisma', 'retrato', 'retrato_url'
        ]
        labels = {
            'raca': 'Nome da Espécie / Raça na Ficha',
            'classe_nivel': 'Texto de Classe & Nível na Ficha',
        }
