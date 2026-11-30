from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Personagem, Campanha, PerfilUsuario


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
    class Meta:
        model = Personagem
        fields = [
            'nome', 'subtitulo', 'raca', 'classe_nivel', 'nivel',
            'antecedente', 'alinhamento', 'pv_max', 'ca', 'iniciativa_bonus',
            'deslocamento', 'forca', 'destreza', 'constituicao',
            'inteligencia', 'sabedoria', 'carisma', 'retrato', 'retrato_url'
        ]
