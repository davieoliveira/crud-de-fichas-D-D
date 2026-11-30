import math
from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

ATRIBUTOS_CHOICES = [
    ('FOR', 'Força'),
    ('DES', 'Destreza'),
    ('CON', 'Constituição'),
    ('INT', 'Inteligência'),
    ('SAB', 'Sabedoria'),
    ('CAR', 'Carisma'),
]


class PerfilUsuario(models.Model):
    PAPEL_JOGADOR = 'JOGADOR'
    PAPEL_MESTRE = 'MESTRE'
    PAPEL_CHOICES = [
        (PAPEL_JOGADOR, 'Jogador'),
        (PAPEL_MESTRE, 'Mestre'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='perfil'
    )
    papel = models.CharField(
        max_length=10,
        choices=PAPEL_CHOICES,
        default=PAPEL_JOGADOR,
        verbose_name='Papel'
    )

    @property
    def is_mestre(self):
        return self.papel == self.PAPEL_MESTRE or self.user.is_superuser

    @property
    def is_jogador(self):
        return not self.is_mestre

    def __str__(self):
        return f"{self.user.username} ({self.get_papel_display()})"


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def criar_perfil_usuario(sender, instance, created, **kwargs):
    if created:
        papel = PerfilUsuario.PAPEL_MESTRE if instance.is_superuser else PerfilUsuario.PAPEL_JOGADOR
        PerfilUsuario.objects.get_or_create(user=instance, defaults={'papel': papel})


class Campanha(models.Model):
    nome = models.CharField(max_length=120, verbose_name='Nome da Campanha')
    descricao = models.TextField(blank=True, verbose_name='Descrição / Sinopse')
    ato_atual = models.CharField(max_length=80, default='Ato I', verbose_name='Ato / Capítulo Atual')
    mestre = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='campanhas_mestradas',
        verbose_name='Mestre'
    )
    ativa = models.BooleanField(default=True, verbose_name='Campanha Ativa')
    criada_em = models.DateTimeField(auto_now_add=True)
    atualizada_em = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-atualizada_em']

    def __str__(self):
        return f"{self.nome} (Mestre: {self.mestre.username})"


class Personagem(models.Model):
    jogador = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='personagens',
        null=True,
        blank=True,
        verbose_name='Jogador'
    )
    campanha = models.ForeignKey(
        Campanha,
        on_delete=models.SET_NULL,
        related_name='personagens',
        null=True,
        blank=True,
        verbose_name='Campanha Vinculada'
    )

    titulo_campanha = models.CharField(max_length=120, default="Crônicas dos Reinos · Registro de Aventureiro")
    ato_campanha = models.CharField(max_length=80, default="Campanha · Ato I")
    eyebrow = models.CharField(max_length=100, default="Grimório Arcano · Nível 3")
    nome = models.CharField(max_length=100)
    subtitulo = models.CharField(max_length=150, blank=True)
    retrato = models.ImageField(upload_to='retratos/', blank=True, null=True)
    retrato_url = models.URLField(blank=True, null=True)

    raca = models.CharField(max_length=80, default="Renascido (Reborn)")
    classe_nivel = models.CharField(max_length=80, default="Mago (Adivinhação) 3")
    antecedente = models.CharField(max_length=80, default="Sábio")
    alinhamento = models.CharField(max_length=80, default="Neutro e Bom")
    nivel = models.PositiveIntegerField(default=3)

    pv_atual = models.IntegerField(default=16)
    pv_max = models.IntegerField(default=19)
    pv_temp = models.IntegerField(default=0)
    ca = models.IntegerField(default=12)
    iniciativa_bonus = models.IntegerField(default=2)
    deslocamento = models.CharField(max_length=30, default="9m")

    forca = models.IntegerField(default=8)
    destreza = models.IntegerField(default=14)
    constituicao = models.IntegerField(default=14)
    inteligencia = models.IntegerField(default=17)
    sabedoria = models.IntegerField(default=12)
    carisma = models.IntegerField(default=10)

    save_for = models.BooleanField(default=False)
    save_des = models.BooleanField(default=False)
    save_con = models.BooleanField(default=False)
    save_int = models.BooleanField(default=True)
    save_sab = models.BooleanField(default=True)
    save_car = models.BooleanField(default=False)

    moeda_pc = models.PositiveIntegerField(default=0)
    moeda_pp = models.PositiveIntegerField(default=15)
    moeda_pe = models.PositiveIntegerField(default=0)
    moeda_po = models.PositiveIntegerField(default=42)
    moeda_pl = models.PositiveIntegerField(default=0)

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    @property
    def imagem_ativa(self):
        if self.retrato:
            return self.retrato.url
        if self.retrato_url:
            return self.retrato_url
        return None

    @property
    def bonus_proficiencia(self):
        return math.ceil(self.nivel / 4) + 1

    def get_mod(self, valor):
        return math.floor((valor - 10) / 2)

    @property
    def mod_for(self): return self.get_mod(self.forca)
    @property
    def mod_des(self): return self.get_mod(self.destreza)
    @property
    def mod_con(self): return self.get_mod(self.constituicao)
    @property
    def mod_int(self): return self.get_mod(self.inteligencia)
    @property
    def mod_sab(self): return self.get_mod(self.sabedoria)
    @property
    def mod_car(self): return self.get_mod(self.carisma)

    @property
    def total_em_po(self):
        total = (
            self.moeda_pc * 0.01 +
            self.moeda_pp * 0.1 +
            self.moeda_pe * 0.5 +
            self.moeda_po * 1.0 +
            self.moeda_pl * 10.0
        )
        return round(total, 2)

    @property
    def percentual_pv(self):
        if self.pv_max <= 0:
            return 0
        return max(0, min(100, int((self.pv_atual / self.pv_max) * 100)))

    def __str__(self):
        return f"{self.nome} ({self.classe_nivel})"


class Pericia(models.Model):
    personagem = models.ForeignKey(Personagem, on_delete=models.CASCADE, related_name='pericias')
    nome = models.CharField(max_length=60)
    atributo = models.CharField(max_length=3, choices=ATRIBUTOS_CHOICES)
    proficiente = models.BooleanField(default=False)
    especialista = models.BooleanField(default=False)

    @property
    def bonus(self):
        mapa = {
            'FOR': self.personagem.mod_for,
            'DES': self.personagem.mod_des,
            'CON': self.personagem.mod_con,
            'INT': self.personagem.mod_int,
            'SAB': self.personagem.mod_sab,
            'CAR': self.personagem.mod_car,
        }
        base = mapa.get(self.atributo, 0)
        if self.especialista:
            return base + (self.personagem.bonus_proficiencia * 2)
        if self.proficiente:
            return base + self.personagem.bonus_proficiencia
        return base


class AcaoCombate(models.Model):
    personagem = models.ForeignKey(Personagem, on_delete=models.CASCADE, related_name='acoes')
    simbolo = models.CharField(max_length=10, default="⚔")
    nome = models.CharField(max_length=100)
    descricao = models.CharField(max_length=255)
    formula_dado = models.CharField(max_length=50, default="1d20+5")


class Magia(models.Model):
    personagem = models.ForeignKey(Personagem, on_delete=models.CASCADE, related_name='magias')
    nome = models.CharField(max_length=100)
    nivel = models.PositiveIntegerField(default=0)
    escola = models.CharField(max_length=50, default="Adivinhação")
    tempo_conjuracao = models.CharField(max_length=50, default="1 Ação")
    alcance = models.CharField(max_length=50, default="18m")
    preparada = models.BooleanField(default=True)
    descricao = models.TextField(blank=True)


class Recurso(models.Model):
    personagem = models.ForeignKey(Personagem, on_delete=models.CASCADE, related_name='recursos')
    nome = models.CharField(max_length=100)
    atual = models.IntegerField(default=2)
    maximo = models.IntegerField(default=2)
    descricao_extra = models.CharField(max_length=100, blank=True)


class CaracteristicaClasse(models.Model):
    personagem = models.ForeignKey(Personagem, on_delete=models.CASCADE, related_name='caracteristicas_classe')
    titulo = models.CharField(max_length=100)
    nivel_obtido = models.CharField(max_length=40, default="Nível 1", blank=True)
    descricao = models.TextField()


class CaracteristicaEspecie(models.Model):
    personagem = models.ForeignKey(Personagem, on_delete=models.CASCADE, related_name='caracteristicas_especie')
    titulo = models.CharField(max_length=100)
    descricao = models.TextField()


class Idioma(models.Model):
    personagem = models.ForeignKey(Personagem, on_delete=models.CASCADE, related_name='idiomas')
    nome = models.CharField(max_length=80)
    alfabeto = models.CharField(max_length=60, blank=True, default="Comum")
    observacao = models.CharField(max_length=120, blank=True)


class ItemEquipamento(models.Model):
    personagem = models.ForeignKey(Personagem, on_delete=models.CASCADE, related_name='equipamentos')
    nome = models.CharField(max_length=100)
    quantidade = models.PositiveIntegerField(default=1)
    peso = models.CharField(max_length=20, default="0,5 kg", blank=True)
    detalhes = models.CharField(max_length=255, blank=True)
    equipado = models.BooleanField(default=True)


class MembroGrupo(models.Model):
    personagem = models.ForeignKey(Personagem, on_delete=models.CASCADE, related_name='grupo')
    nome = models.CharField(max_length=100)
    papel = models.CharField(max_length=100, blank=True)


class RegistroLog(models.Model):
    personagem = models.ForeignKey(Personagem, on_delete=models.CASCADE, related_name='logs')
    mensagem = models.CharField(max_length=255)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criado_em']
