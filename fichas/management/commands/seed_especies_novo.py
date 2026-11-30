from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from fichas.models import EspecieModelo, TracoEspecieModelo


ESPECIES_55 = [
    {
        "nome": "Aasimar 5.5",
        "descricao": (
            "Viajantes ligados aos Planos Superiores, portadores de uma centelha "
            "celestial que se manifesta em luz, cura e revelação sobrenatural."
        ),
        "deslocamento_padrao": "9m",
        "tracos": [
            {
                "titulo": "Tipo de Criatura",
                "descricao": "Você é um Humanoide.",
            },
            {
                "titulo": "Tamanho",
                "descricao": "Seu tamanho é Médio (cerca de 1,50m a 2,10m).",
            },
            {
                "titulo": "Deslocamento",
                "descricao": "Seu deslocamento de caminhada é 9 metros.",
            },
            {
                "titulo": "Visão no Escuro",
                "descricao": "Você tem Visão no Escuro com alcance de 18 metros.",
            },
            {
                "titulo": "Resistência Celestial",
                "descricao": "Você tem Resistência a dano Necrótico e Radiante.",
            },
            {
                "titulo": "Mãos Curativas",
                "descricao": (
                    "Como uma ação Usar Magia, você toca uma criatura e joga um "
                    "número de d4s igual ao seu Bônus de Proficiência; o alvo recupera "
                    "Pontos de Vida iguais ao total. Usa 1 vez por Descanso Longo."
                ),
            },
            {
                "titulo": "Truque de Luz",
                "descricao": (
                    "Você conhece o truque Luz. Carisma, Inteligência ou Sabedoria é "
                    "seu atributo de conjuração (escolhido ao selecionar a espécie)."
                ),
            },
            {
                "titulo": "Revelação Celestial (Nível 3)",
                "descricao": (
                    "Ao atingir o 3º nível e uma vez por Descanso Longo, como uma Ação "
                    "Bônus, você pode manifestar sua herança por 1 minuto escolhendo "
                    "entre Asas Celestiais (Deslocamento de Voo igual ao deslocamento), "
                    "Consumo Radiante (dano Radiante extra uma vez por turno) ou "
                    "Sudário Necrótico (dano Necrótico extra e criaturas a até 3m "
                    "fazem salvaguarda de Carisma ou ficam Amedrontadas)."
                ),
            },
        ],
    },
    {
        "nome": "Anão 5.5",
        "descricao": (
            "Esculpidos em pedra e tradição, os anões unem resistência física, "
            "sentidos aguçados no subterrâneo e afinidade com a terra."
        ),
        "deslocamento_padrao": "7,5m",
        "tracos": [
            {
                "titulo": "Tipo de Criatura",
                "descricao": "Você é um Humanoide.",
            },
            {
                "titulo": "Tamanho",
                "descricao": "Seu tamanho é Médio (cerca de 1,20m a 1,50m).",
            },
            {
                "titulo": "Deslocamento",
                "descricao": "Seu deslocamento de caminhada é 7,5 metros.",
            },
            {
                "titulo": "Visão no Escuro",
                "descricao": "Você tem Visão no Escuro com alcance de 36 metros.",
            },
            {
                "titulo": "Resiliência Anã",
                "descricao": (
                    "Você tem Resistência a dano de Veneno e Vantagem em salvaguardas "
                    "para evitar ou encerrar a condição Envenenado."
                ),
            },
            {
                "titulo": "Tenacidade Anã",
                "descricao": (
                    "Seu máximo de Pontos de Vida aumenta em 1 e aumenta em mais 1 "
                    "sempre que você ganha um nível."
                ),
            },
            {
                "titulo": "Conhecimento da Pedra",
                "descricao": (
                    "Como uma ação Usar Magia, você ganha Sismiconsciência de 3 metros "
                    "por 10 minutos (em contato com pedra ou solo). Usa um número de "
                    "vezes igual ao Bônus de Proficiência por Descanso Longo."
                ),
            },
        ],
    },
    {
        "nome": "Draconato 5.5",
        "descricao": (
            "Descendentes dracônicos de presença marcante, dotados de linhagem "
            "elemental, arma de sopro e voo breve em níveis mais altos."
        ),
        "deslocamento_padrao": "9m",
        "tracos": [
            {
                "titulo": "Tipo de Criatura",
                "descricao": "Você é um Humanoide.",
            },
            {
                "titulo": "Tamanho",
                "descricao": "Seu tamanho é Médio.",
            },
            {
                "titulo": "Deslocamento",
                "descricao": "Seu deslocamento de caminhada é 9 metros.",
            },
            {
                "titulo": "Ancestralidade Dracônica",
                "descricao": (
                    "Sua linhagem define um tipo de dano (Ácido, Elétrico, Fogo, Frio "
                    "ou Veneno) usado na sua Arma de Sopro e no seu traço de "
                    "Resistência a Dano."
                ),
            },
            {
                "titulo": "Arma de Sopro",
                "descricao": (
                    "Ao executar a ação Atacar, você pode substituir um dos ataques "
                    "por uma exalação em Linha de 9m ou Cone de 4,5m (salvaguarda de "
                    "Destreza; CD = 8 + mod. Constituição + Bônus de Proficiência). "
                    "Causa 1d10 de dano do tipo da linhagem, aumentando para 2d10 no "
                    "5º nível, 3d10 no 11º e 4d10 no 17º. Usos iguais ao Bônus de "
                    "Proficiência por Descanso Longo."
                ),
            },
            {
                "titulo": "Visão no Escuro",
                "descricao": "Você tem Visão no Escuro com alcance de 18 metros.",
            },
            {
                "titulo": "Resistência a Dano",
                "descricao": (
                    "Você tem Resistência ao tipo de dano determinado pela sua "
                    "Ancestralidade Dracônica."
                ),
            },
            {
                "titulo": "Assas Dracônicas (Nível 5)",
                "descricao": (
                    "Ao atingir o 5º nível e uma vez por Descanso Longo, como uma Ação "
                    "Bônus, você pode manifestar asas espectrais por 10 minutos, "
                    "ganhando Deslocamento de Voo igual ao seu deslocamento."
                ),
            },
        ],
    },
    {
        "nome": "Elfo 5.5",
        "descricao": (
            "Criaturas longevas de ligação feérica, sentidos aguçados e linhagens "
            "mágicas que moldam suas magias e deslocamento."
        ),
        "deslocamento_padrao": "9m",
        "tracos": [
            {
                "titulo": "Tipo de Criatura",
                "descricao": "Você é um Humanoide.",
            },
            {
                "titulo": "Tamanho",
                "descricao": "Seu tamanho é Médio.",
            },
            {
                "titulo": "Deslocamento",
                "descricao": "Seu deslocamento de caminhada é 9 metros.",
            },
            {
                "titulo": "Linhagem Élfica",
                "descricao": (
                    "Escolha uma linhagem (Alto Elfo, Elfo da Floresta ou Drow), que "
                    "concede Visão no Escuro (18m ou 36m), magias conhecidas/preparadas "
                    "ao longo dos níveis e, no caso do Elfo da Floresta, aumento de "
                    "deslocamento para 10,5m. Inteligência, Sabedoria ou Carisma é o "
                    "atributo de conjuração das magias da linhagem."
                ),
            },
            {
                "titulo": "Linhagem Feérica",
                "descricao": (
                    "Você tem Vantagem em salvaguardas para evitar ou encerrar a "
                    "condição Enfeitiçado."
                ),
            },
            {
                "titulo": "Sentidos Aguçados",
                "descricao": (
                    "Você tem proficiência na perícia Intuição, Percepção ou "
                    "Sobrevivência."
                ),
            },
            {
                "titulo": "Transe",
                "descricao": (
                    "Você não precisa dormir e a magia não pode colocá-lo para dormir. "
                    "Pode concluir um Descanso Longo em 4 horas de meditação "
                    "semiconsciente."
                ),
            },
        ],
    },
    {
        "nome": "Gnomo 5.5",
        "descricao": (
            "Pequenos, inventivos e impregnados de magia feérica, os gnomos "
            "contam com defesa mental contra magias e linhagens gnômicas."
        ),
        "deslocamento_padrao": "7,5m",
        "tracos": [
            {
                "titulo": "Tipo de Criatura",
                "descricao": "Você é um Humanoide.",
            },
            {
                "titulo": "Tamanho",
                "descricao": "Seu tamanho é Pequeno.",
            },
            {
                "titulo": "Deslocamento",
                "descricao": "Seu deslocamento de caminhada é 7,5 metros.",
            },
            {
                "titulo": "Visão no Escuro",
                "descricao": "Você tem Visão no Escuro com alcance de 18 metros.",
            },
            {
                "titulo": "Astúcia Gnômica",
                "descricao": (
                    "Você tem Vantagem em salvaguardas de Inteligência, Sabedoria e "
                    "Carisma."
                ),
            },
            {
                "titulo": "Linhagem Gnômica",
                "descricao": (
                    "Escolha entre Gnomo das Florestas ou Gnomo das Rochas. Gnomo das "
                    "Florestas concede Prestidigitação Arcana e a possibilidade de "
                    "conjurar Falar com Animais; Gnomo das Rochas concede "
                    "Consertar e Prestidigitação Arcana. Inteligência, Sabedoria ou "
                    "Carisma é o atributo de conjuração."
                ),
            },
        ],
    },
    {
        "nome": "Golias 5.5",
        "descricao": (
            "Descendentes de gigantes com estatura imponente e dádivas ancestrais "
            "ligadas aos tipos de gigantes."
        ),
        "deslocamento_padrao": "10,5m",
        "tracos": [
            {
                "titulo": "Tipo de Criatura",
                "descricao": "Você é um Humanoide.",
            },
            {
                "titulo": "Tamanho",
                "descricao": "Seu tamanho é Médio (cerca de 2,10m a 2,40m).",
            },
            {
                "titulo": "Deslocamento",
                "descricao": "Seu deslocamento de caminhada é 10,5 metros.",
            },
            {
                "titulo": "Ancestralidade dos Gigantes",
                "descricao": (
                    "Escolha uma dádiva ancestral (Gigante das Colinas, das Nuvens, "
                    "do Fogo, do Gelo, da Pedra ou da Tempestade), cada uma com um "
                    "efeito especial utilizável um número de vezes igual ao seu Bônus "
                    "de Proficiência por Descanso Longo."
                ),
            },
            {
                "titulo": "Forma Grande (Nível 5)",
                "descricao": (
                    "Ao atingir o 5º nível e uma vez por Descanso Longo, como uma Ação "
                    "Bônus, você pode mudar seu tamanho para Grande por 10 minutos, "
                    "ganhando Vantagem em testes de Força e +3m de deslocamento."
                ),
            },
            {
                "titulo": "Força Poderosa",
                "descricao": (
                    "Você tem Vantagem em testes de atributo para evitar ou encerrar "
                    "a condição Agarrado e conta como um tamanho maior ao determinar sua "
                    "capacidade de carga."
                ),
            },
        ],
    },
    {
        "nome": "Humano 5.5",
        "descricao": (
            "Versáteis e adaptáveis, os humanos começam cada dia com Inspiração "
            "Heroica e recebem um talento de Origem adicional e perícia extra."
        ),
        "deslocamento_padrao": "9m",
        "tracos": [
            {
                "titulo": "Tipo de Criatura",
                "descricao": "Você é um Humanoide.",
            },
            {
                "titulo": "Tamanho",
                "descricao": "Seu tamanho é Médio (cerca de 1,50m a 1,80m).",
            },
            {
                "titulo": "Deslocamento",
                "descricao": "Seu deslocamento de caminhada é 9 metros.",
            },
            {
                "titulo": "Inspiração Heroica",
                "descricao": (
                    "Você ganha Inspiração Heroica sempre que conclui um Descanso "
                    "Longo."
                ),
            },
            {
                "titulo": "Engenhosidade",
                "descricao": (
                    "Você ganha proficiência em uma perícia à sua escolha e sempre "
                    "que fizer um teste de atributo usando uma perícia, pode rolar um "
                    "d20 adicional e escolher qual resultado usar (recupera ao "
                    "concluir um Descanso Longo)."
                ),
            },
            {
                "titulo": "Versátil",
                "descricao": (
                    "Você ganha um talento de Origem à sua escolha (além do talento "
                    "concedido pelo seu antecedente)."
                ),
            },
        ],
    },
    {
        "nome": "Orc 5.5",
        "descricao": (
            "Resistentes, determinados e rápidos para avançar em combate, os orcs "
            "combinam fôlego extra, determinação e visão no escuro."
        ),
        "deslocamento_padrao": "9m",
        "tracos": [
            {
                "titulo": "Tipo de Criatura",
                "descricao": "Você é um Humanoide.",
            },
            {
                "titulo": "Tamanho",
                "descricao": "Seu tamanho é Médio.",
            },
            {
                "titulo": "Deslocamento",
                "descricao": "Seu deslocamento de caminhada é 9 metros.",
            },
            {
                "titulo": "Adrenalina",
                "descricao": (
                    "Você pode executar a ação Correr como uma Ação Bônus e ganhar "
                    "Pontos de Vida Temporários iguais ao seu Bônus de Proficiência. "
                    "Usos iguais ao Bônus de Proficiência por Descanso Longo."
                ),
            },
            {
                "titulo": "Visão no Escuro",
                "descricao": "Você tem Visão no Escuro com alcance de 36 metros.",
            },
            {
                "titulo": "Determinação Implacável",
                "descricao": (
                    "Quando você é reduzido a 0 Pontos de Vida mas não morre "
                    "imediatamente, pode passar a ter 1 Ponto de Vida em vez disso. "
                    "Usa 1 vez por Descanso Longo."
                ),
            },
        ],
    },
    {
        "nome": "Pequenino 5.5",
        "descricao": (
            "Pequenos, corajosos e sortudos, os pequeninos se movem com facilidade "
            "entre criaturas maiores e reagem com sorte diante de falhas críticas."
        ),
        "deslocamento_padrao": "7,5m",
        "tracos": [
            {
                "titulo": "Tipo de Criatura",
                "descricao": "Você é um Humanoide.",
            },
            {
                "titulo": "Tamanho",
                "descricao": "Seu tamanho é Pequeno (cerca de 60cm a 90cm).",
            },
            {
                "titulo": "Deslocamento",
                "descricao": "Seu deslocamento de caminhada é 7,5 metros.",
            },
            {
                "titulo": "Corajoso",
                "descricao": (
                    "Você tem Vantagem em salvaguardas para evitar ou encerrar a "
                    "condição Amedrontado."
                ),
            },
            {
                "titulo": "Furtividade Natural",
                "descricao": (
                    "Você pode tentar se esconder mesmo quando estiver obscurecido "
                    "apenas por uma criatura que seja pelo menos um tamanho maior que "
                    "você."
                ),
            },
            {
                "titulo": "Sortudo",
                "descricao": (
                    "Quando você rolar um 1 no d20 de um Teste de D20, pode jogar o "
                    "dado novamente e deve usar o novo resultado."
                ),
            },
            {
                "titulo": "Agilidade dos Pequeninos",
                "descricao": (
                    "Você pode mover-se pelo espaço de qualquer criatura que seja de "
                    "um tamanho maior que o seu, mas não pode parar nesse espaço "
                    "voluntariamente."
                ),
            },
        ],
    },
    {
        "nome": "Tiferino 5.5",
        "descricao": (
            "Marcados por heranças planares inferiores, os tiferinos escolhem entre "
            "linhagens Abissal, Ctônica ou Infernal com truques e magias próprias."
        ),
        "deslocamento_padrao": "9m",
        "tracos": [
            {
                "titulo": "Tipo de Criatura",
                "descricao": "Você é um Humanoide.",
            },
            {
                "titulo": "Tamanho",
                "descricao": "Seu tamanho é Médio.",
            },
            {
                "titulo": "Deslocamento",
                "descricao": "Seu deslocamento de caminhada é 9 metros.",
            },
            {
                "titulo": "Visão no Escuro",
                "descricao": "Você tem Visão no Escuro com alcance de 18 metros.",
            },
            {
                "titulo": "Legado dos Planos Inferiores",
                "descricao": (
                    "Escolha uma linhagem (Abissal, Ctônica ou Infernal), que "
                    "concede Resistência a dano correspondente (Veneno, Necrótico ou "
                    "Fogo) e desbloqueia um truque e magias nos 3º e 5º níveis. "
                    "Carisma, Inteligência ou Sabedoria é o atributo de conjuração."
                ),
            },
            {
                "titulo": "Presença Sobrenatural",
                "descricao": (
                    "Você conhece o truque Taumaturgia (usando o mesmo atributo de "
                    "conjuração do seu Legado)."
                ),
            },
        ],
    },
]


class Command(BaseCommand):
    help = "Popula todas as 10 espécies do D&D 5.5 (2024) e seus traços no catálogo."

    def add_arguments(self, parser):
        parser.add_argument(
            "--usuario",
            type=str,
            default=None,
            help="Username para vincular em criado_por (opcional; usa o primeiro superusuário se omitido).",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        criador = None

        if options["usuario"]:
            criador = User.objects.filter(username=options["usuario"]).first()
        if criador is None:
            criador = User.objects.filter(is_superuser=True).first()

        total_tracos = 0

        for especie_data in ESPECIES_55:
            especie, _ = EspecieModelo.objects.update_or_create(
                nome=especie_data["nome"],
                defaults={
                    "descricao": especie_data["descricao"],
                    "deslocamento_padrao": especie_data["deslocamento_padrao"],
                    "criado_por": criador,
                },
            )
            especie.tracos.all().delete()
            for traco in especie_data["tracos"]:
                TracoEspecieModelo.objects.create(
                    especie=especie,
                    titulo=traco["titulo"],
                    descricao=traco["descricao"],
                )
                total_tracos += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"{len(ESPECIES_55)} espécies do D&D 5.5 populadas com {total_tracos} traços no total."
            )
        )