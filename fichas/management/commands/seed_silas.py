from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from fichas.models import (
    PerfilUsuario, Campanha, Personagem, Pericia, AcaoCombate, Magia,
    CaracteristicaClasse, CaracteristicaEspecie, Idioma, ItemEquipamento, Recurso
)
from fichas.views import PERICIAS_PADRAO_DND


class Command(BaseCommand):
    help = 'Cria usuários (Mestre e Jogador), campanha de exemplo e popula o personagem Silas'

    def handle(self, *args, **kwargs):
        mestre, m_created = User.objects.get_or_create(
            username='mestre',
            defaults={'first_name': 'Mestre Arcano', 'email': 'mestre@cronicas.local'}
        )
        if m_created:
            mestre.set_password('mestre123')
            mestre.save()
        PerfilUsuario.objects.update_or_create(user=mestre, defaults={'papel': PerfilUsuario.PAPEL_MESTRE})

        jogador, j_created = User.objects.get_or_create(
            username='jogador',
            defaults={'first_name': 'Aventureiro', 'email': 'jogador@cronicas.local'}
        )
        if j_created:
            jogador.set_password('jogador123')
            jogador.save()
        PerfilUsuario.objects.update_or_create(user=jogador, defaults={'papel': PerfilUsuario.PAPEL_JOGADOR})

        campanha, _ = Campanha.objects.get_or_create(
            nome='Crônicas dos Reinos',
            mestre=mestre,
            defaults={
                'ato_atual': 'Campanha · Ato I',
                'descricao': 'Campanha inicial do grupo de aventureiros.',
                'ativa': True,
            }
        )

        silas, created = Personagem.objects.get_or_create(
            nome="Silas",
            defaults={
                "jogador": jogador,
                "campanha": campanha,
                "titulo_campanha": campanha.nome,
                "ato_campanha": campanha.ato_atual,
                "subtitulo": "Renascido · Mago da Escola de Adivinhação · Nível 3",
                "raca": "Renascido (Reborn)",
                "classe_nivel": "Mago (Adivinhação) 3",
                "antecedente": "Sábio",
                "alinhamento": "Neutro e Bom",
                "nivel": 3,
                "pv_atual": 16,
                "pv_max": 19,
                "ca": 12,
                "iniciativa_bonus": 2,
                "forca": 8,
                "destreza": 14,
                "constituicao": 14,
                "inteligencia": 17,
                "sabedoria": 12,
                "carisma": 10,
                "moeda_po": 42,
                "moeda_pp": 15,
            }
        )
        if not created and not silas.jogador:
            silas.jogador = jogador
            silas.campanha = campanha
            silas.save()

        if created:
            profs = {"Arcanismo", "História", "Investigação", "Intuição", "Percepção"}
            for nome, attr in PERICIAS_PADRAO_DND:
                Pericia.objects.create(personagem=silas, nome=nome, atributo=attr, proficiente=(nome in profs))

            AcaoCombate.objects.create(personagem=silas, simbolo="✦", nome="Raio de Fogo", descricao="Ataque mágico à distância", formula_dado="1d20+5")
            AcaoCombate.objects.create(personagem=silas, simbolo="🗡", nome="Adaga", descricao="Corpo a corpo ou arremesso", formula_dado="1d20+4")
            Magia.objects.create(personagem=silas, nome="Mísseis Mágicos", nivel=1, escola="Evocação", descricao="3 dardos de força (1d4+1 cada).")
            Magia.objects.create(personagem=silas, nome="Detectar Magia", nivel=1, escola="Adivinhação", descricao="Percebe auras mágicas a até 9m.")
            Magia.objects.create(personagem=silas, nome="Passo Nebuloso", nivel=2, escola="Conjuração", tempo_conjuracao="1 Ação Bônus", alcance="Pessoal", descricao="Teletransporta-se até 9m para um espaço visível.")
            Recurso.objects.create(personagem=silas, nome="Presságio (Portent)", atual=2, maximo=2, descricao_extra="Dados de d20 rolados ao amanhecer")
            CaracteristicaClasse.objects.create(personagem=silas, titulo="Presságio (Portent)", nivel_obtido="Mago · Nível 2", descricao="Role 2d20 após descanso longo e substitua qualquer rolagem de ataque, teste ou salvaguarda vista.")
            CaracteristicaClasse.objects.create(personagem=silas, titulo="Recuperação Arcana", nivel_obtido="Mago · Nível 1", descricao="Uma vez por dia ao terminar um descanso curto, recupera espaços de magia gastos.")
            CaracteristicaEspecie.objects.create(personagem=silas, titulo="Natureza Imortal", descricao="Não precisa comer, beber ou respirar, e não pode ser colocado para dormir por magia.")
            CaracteristicaEspecie.objects.create(personagem=silas, titulo="Conhecimento de Vidas Passadas", descricao="Ao realizar um teste de perícia, pode adicionar 1d6 ao resultado após ver a rolagem.")
            Idioma.objects.create(personagem=silas, nome="Comum", alfabeto="Comum", observacao="Nativo")
            Idioma.objects.create(personagem=silas, nome="Élfico", alfabeto="Élfico", observacao="Antecedente Sábio")
            Idioma.objects.create(personagem=silas, nome="Dracônico", alfabeto="Dracônico", observacao="Estudos Arcanos")
            ItemEquipamento.objects.create(personagem=silas, nome="Grimório Encadernado", quantidade=1, detalhes="Contém todas as magias conhecidas")
            ItemEquipamento.objects.create(personagem=silas, nome="Foco Arcano (Orbe de Cristal)", quantidade=1, detalhes="Substitui componentes materiais sem custo")

        self.stdout.write(self.style.SUCCESS("Seed concluído! Mestre: mestre/mestre123 | Jogador: jogador/jogador123"))
