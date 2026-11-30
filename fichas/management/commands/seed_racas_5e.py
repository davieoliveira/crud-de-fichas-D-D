from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from fichas.models import EspecieModelo, TracoEspecieModelo


RACAS_5E = [
    {
        "nome": "Anão",
        "descricao": (
            "Baixos, robustos e resistentes, os anões são mestres da mineração, da "
            "forja e da pedra, guiados por honra, tradição e tenacidade."
        ),
        "deslocamento_padrao": "7,5m",
        "tracos": [
            {
                "titulo": "Incremento no Valor de Habilidade",
                "descricao": "Seu valor de Constituição aumenta em 2.",
            },
            {
                "titulo": "Idade",
                "descricao": (
                    "Os anões tornam-se maduros na mesma proporção que os humanos, mas "
                    "são considerados jovens até atingirem a idade de 50 anos. Em média, "
                    "eles vivem por 350 anos."
                ),
            },
            {
                "titulo": "Tendência",
                "descricao": (
                    "A maioria dos anões é leal, acreditando firmemente nos benefícios "
                    "de uma sociedade bem ordenada. Eles tendem a ser bons também."
                ),
            },
            {
                "titulo": "Tamanho",
                "descricao": (
                    "Os anões têm entre 1,20 metro e 1,50 metro de altura e pesam cerca "
                    "de 75 kg. Seu tamanho é Médio."
                ),
            },
            {
                "titulo": "Deslocamento",
                "descricao": (
                    "Seu deslocamento base de caminhada é de 7,5 metros. Seu deslocamento "
                    "não é reduzido pelo uso de armadura pesada."
                ),
            },
            {
                "titulo": "Visão no Escuro",
                "descricao": (
                    "Acostumado a vidas subterrâneas, você tem visão superior no escuro e "
                    "na penumbra (18 metros)."
                ),
            },
            {
                "titulo": "Resiliência Anã",
                "descricao": (
                    "Você tem vantagem em testes de resistência contra venenos e "
                    "resistência contra dano de veneno."
                ),
            },
            {
                "titulo": "Treinamento Anão em Combate",
                "descricao": (
                    "Você tem proficiência com machados de batalha, machadinhas, "
                    "martelos leves e martelos de guerra."
                ),
            },
            {
                "titulo": "Proficiência com Ferramentas",
                "descricao": (
                    "Você ganha proficiência em uma ferramenta de artesão à sua escolha "
                    "entre: ferramentas de ferreiro, suprimentos de cervejeiro ou "
                    "ferramentas de pedreiro."
                ),
            },
            {
                "titulo": "Especialização em Rochas",
                "descricao": (
                    "Sempre que você realizar um teste de Inteligência (História) "
                    "relacionado à origem de um trabalho em pedra, você é considerado "
                    "proficiente na perícia História e adiciona o dobro do seu bônus de "
                    "proficiência ao teste, em vez do seu bônus de proficiência normal."
                ),
            },
            {
                "titulo": "Idiomas",
                "descricao": (
                    "Você pode falar, ler e escrever Comum e Anão. O idioma anão é "
                    "repleto de consoantes duras e sons guturais."
                ),
            },
            {
                "titulo": "Anão da Colina (Sub-raça)",
                "descricao": (
                    "Aumenta Sabedoria em 1; 'Tenacidade Anã': seu máximo de pontos de "
                    "vida aumenta em 1 e aumenta em mais 1 sempre que você sobe um nível."
                ),
            },
            {
                "titulo": "Anão da Montanha (Sub-raça)",
                "descricao": (
                    "Aumenta Força em 2; 'Treinamento Anão com Armaduras': proficiência "
                    "com armaduras leves e médias."
                ),
            },
        ],
    },
    {
        "nome": "Elfo",
        "descricao": (
            "Povo de magia sobrenatural do mundo, não inteiramente apegado às coisas "
            "que os cercam, com sentidos aguçados, longevidade e ligação ancestral "
            "com as fadas."
        ),
        "deslocamento_padrao": "9m",
        "tracos": [
            {
                "titulo": "Incremento no Valor de Habilidade",
                "descricao": "O seu valor de Destreza aumenta em 2.",
            },
            {
                "titulo": "Idade",
                "descricao": (
                    "Um elfo tipicamente reclama a idade adulta e um nome adulto por "
                    "volta dos 100 anos e pode viver até os 750 anos."
                ),
            },
            {
                "titulo": "Tendência",
                "descricao": (
                    "Os elfos amam a liberdade, a variedade e a autoexpressão, tendendo "
                    "fortemente a aspectos mais caóticos e, mais frequentemente, bons."
                ),
            },
            {
                "titulo": "Tamanho",
                "descricao": (
                    "Os elfos variam de menos de 1,50 metro a pouco mais de 1,80 metro "
                    "de altura e têm constituição esguia. O seu tamanho é Médio."
                ),
            },
            {
                "titulo": "Deslocamento",
                "descricao": "O seu deslocamento base de caminhada é de 9 metros.",
            },
            {
                "titulo": "Visão no Escuro",
                "descricao": (
                    "Você pode enxergar na penumbra a até 18 metros como se fosse luz "
                    "plena e no escuro como se fosse na penumbra (em tons de cinza)."
                ),
            },
            {
                "titulo": "Sentidos Aguçados",
                "descricao": "Você tem proficiência na perícia Percepção.",
            },
            {
                "titulo": "Ancestralidade Feérica",
                "descricao": (
                    "Você tem vantagem nos testes de resistência contra ser enfeitiçado "
                    "e magia não pode dormir."
                ),
            },
            {
                "titulo": "Transe",
                "descricao": (
                    "Os elfos não precisam dormir; meditam profundamente por 4 horas por "
                    "dia, obtendo o mesmo benefício que 8 horas de sono."
                ),
            },
            {
                "titulo": "Idiomas",
                "descricao": "Você pode falar, ler e escrever Comum e Élfico.",
            },
            {
                "titulo": "Alto Elfo (Sub-raça)",
                "descricao": (
                    "Aumenta Inteligência em 1; proficiência com espada longa, espada "
                    "curta, arco longo e arco curto; conhece 1 truque de mago "
                    "(Inteligência) e 1 idioma adicional."
                ),
            },
            {
                "titulo": "Elfo da Floresta (Sub-raça)",
                "descricao": (
                    "Aumenta Sabedoria em 1; proficiência com espada longa, espada "
                    "curta, arco longo e arco curto; deslocamento base 10,5m; 'Máscara "
                    "da Natureza' para se esconder em fenômenos naturais leves."
                ),
            },
            {
                "titulo": "Elfo Negro / Drow (Sub-raça)",
                "descricao": (
                    "Aumenta Carisma em 1; Visão no Escuro de 36m; 'Sensibilidade à Luz "
                    "Solar'; 'Magia Drow' (luzes dançantes; fogo das fadas no 3º nível; "
                    "escuridão no 5º nível, usando Carisma); proficiência com rapieira, "
                    "espada curta e besta de mão."
                ),
            },
        ],
    },
    {
        "nome": "Halfling",
        "descricao": (
            "Pequenos, ágeis, alegres e surpreendentemente sortudos, os halflings "
            "valorizam o lar, a amizade e o conforto, mas enfrentam grandes perigos "
            "quando o momento exige."
        ),
        "deslocamento_padrao": "7,5m",
        "tracos": [
            {
                "titulo": "Incremento no Valor de Habilidade",
                "descricao": "Seu valor de Destreza aumenta em 2.",
            },
            {
                "titulo": "Idade",
                "descricao": (
                    "Um halfling atinge a idade adulta aos 20 anos e geralmente vive "
                    "cerca de 150 anos."
                ),
            },
            {
                "titulo": "Tendência",
                "descricao": (
                    "A maioria dos halflings é leal e boa. Por natureza e hábito, eles "
                    "são cordiais, amáveis e avessos a ferir os outros ou violar a lei."
                ),
            },
            {
                "titulo": "Tamanho",
                "descricao": (
                    "Os halflings têm cerca de 90 centímetros de altura e pesam em "
                    "média 20 kg. Seu tamanho é Pequeno."
                ),
            },
            {
                "titulo": "Deslocamento",
                "descricao": "Seu deslocamento base de caminhada é de 7,5 metros.",
            },
            {
                "titulo": "Sortudo",
                "descricao": (
                    "Quando você rolar um 1 natural em uma jogada de ataque, teste de "
                    "habilidade ou teste de resistência, você pode jogar o dado "
                    "novamente e deve usar a nova rolagem."
                ),
            },
            {
                "titulo": "Bravura",
                "descricao": (
                    "Você tem vantagem em testes de resistência contra ficar "
                    "amedrontado."
                ),
            },
            {
                "titulo": "Agilidade Halfling",
                "descricao": (
                    "Você pode mover-se através do espaço de qualquer criatura que "
                    "seja de um tamanho maior que o seu."
                ),
            },
            {
                "titulo": "Idiomas",
                "descricao": "Você pode falar, ler e escrever Comum e Halfling.",
            },
            {
                "titulo": "Pés Leves (Sub-raça)",
                "descricao": (
                    "Aumenta Carisma em 1; 'Furtividade Natural': pode tentar se esconder "
                    "mesmo quando estiver obscurecido apenas por uma criatura que seja "
                    "pelo menos um tamanho maior que você."
                ),
            },
            {
                "titulo": "Robusto (Sub-raça)",
                "descricao": (
                    "Aumenta Constituição em 1; 'Resiliência dos Robustos': vantagem "
                    "em testes de resistência contra veneno e resistência contra dano "
                    "de veneno."
                ),
            },
        ],
    },
    {
        "nome": "Humano",
        "descricao": (
            "Povo ambicioso, adaptável e diverso, presente em praticamente todos os "
            "cantos dos mundos de aventura, com grande capacidade de moldar o "
            "próprio destino."
        ),
        "deslocamento_padrao": "9m",
        "tracos": [
            {
                "titulo": "Incremento no Valor de Habilidade",
                "descricao": (
                    "Cada um dos seus valores de habilidade aumenta em 1 (Força, "
                    "Destreza, Constituição, Inteligência, Sabedoria e Carisma)."
                ),
            },
            {
                "titulo": "Idade",
                "descricao": (
                    "Os humanos alcançam a maioridade por volta do final da "
                    "adolescência e vivem menos de um século, chegando a cerca de 80 anos."
                ),
            },
            {
                "titulo": "Tendência",
                "descricao": (
                    "Os humanos não tendem a nenhuma tendência específica; o melhor e "
                    "o pior da humanidade são encontrados em qualquer alinhamento."
                ),
            },
            {
                "titulo": "Tamanho",
                "descricao": (
                    "Os humanos variam de pouco mais de 1,50 metro a mais de 1,80 metro. "
                    "Seu tamanho é Médio."
                ),
            },
            {
                "titulo": "Deslocamento",
                "descricao": "Seu deslocamento base de caminhada é de 9 metros.",
            },
            {
                "titulo": "Idiomas",
                "descricao": (
                    "Você pode falar, ler e escrever Comum e um idioma adicional à "
                    "sua escolha."
                ),
            },
            {
                "titulo": "Humano Variante (Opcional)",
                "descricao": (
                    "Em vez de aumentar todos os valores de habilidade em 1: dois "
                    "valores de habilidade diferentes à sua escolha aumentam em 1; você "
                    "ganha proficiência em uma perícia à sua escolha; e ganha um "
                    "talento à sua escolha."
                ),
            },
        ],
    },
    {
        "nome": "Draconato",
        "descricao": (
            "Descendentes de dragões, moldados por magia ou divindades dracônicas, "
            "os draconatos unem porte imponente, ancestralidade elemental e sopro "
            "devastador."
        ),
        "deslocamento_padrao": "9m",
        "tracos": [
            {
                "titulo": "Incremento no Valor de Habilidade",
                "descricao": (
                    "Seu valor de Força aumenta em 2 e seu valor de Carisma aumenta em 1."
                ),
            },
            {
                "titulo": "Idade",
                "descricao": (
                    "Os draconatos jovens crescem rápido, andando horas após "
                    "nascerem, atingem a maturidade aos 15 anos e vivem cerca de 80 anos."
                ),
            },
            {
                "titulo": "Tendência",
                "descricao": (
                    "Os draconatos tendem a extremos, fazendo escolhas conscientes entre "
                    "o bem ou o mal; a maioria é boa, mas há os que servem a forças "
                    "sombrias."
                ),
            },
            {
                "titulo": "Tamanho",
                "descricao": (
                    "Os draconatos são mais altos e mais pesados que os humanos, "
                    "frequentemente ultrapassando 1,80 metro e pesando mais de 110 kg. "
                    "Seu tamanho é Médio."
                ),
            },
            {
                "titulo": "Deslocamento",
                "descricao": "Seu deslocamento base de caminhada é de 9 metros.",
            },
            {
                "titulo": "Ancestralidade Dracônica",
                "descricao": (
                    "Você tem ancestralidade dracônica, escolhendo um tipo de dragão na "
                    "tabela (Azul/Relâmpago, Branco/Frio, Bronze/Relâmpago, Cobre/Ácido, "
                    "Latão/Fogo, Negro/Ácido, Ouro/Fogo, Prata/Frio, Verde/Veneno, "
                    "Vermelho/Fogo). Isso determina seu tipo de dano para a Arma de "
                    "Sopro e sua resistência a dano."
                ),
            },
            {
                "titulo": "Arma de Sopro",
                "descricao": (
                    "Você pode usar sua ação para exalar energia destrutiva conforme sua "
                    "ancestralidade dracônica (CD de resistência de Constituição = 8 + "
                    "bônus de proficiência + mod. de Constituição). Causa 2d6 de dano "
                    "(3d6 no 6º nível, 4d6 no 11º, 5d6 no 16º; metade em sucesso). "
                    "Recupera em descanso curto ou longo."
                ),
            },
            {
                "titulo": "Resistência a Dano",
                "descricao": (
                    "Você tem resistência ao tipo de dano associado à sua ancestralidade "
                    "dracônica."
                ),
            },
            {
                "titulo": "Idiomas",
                "descricao": "Você pode falar, ler e escrever Comum e Dracônico.",
            },
        ],
    },
    {
        "nome": "Gnomo",
        "descricao": (
            "Pequenos, curiosos e cheios de energia, os gnomos encontram maravilhas "
            "na invenção, na alquimia, na magia e nas histórias do mundo."
        ),
        "deslocamento_padrao": "7,5m",
        "tracos": [
            {
                "titulo": "Incremento no Valor de Habilidade",
                "descricao": "Seu valor de Inteligência aumenta em 2.",
            },
            {
                "titulo": "Idade",
                "descricao": (
                    "Os gnomos têm a mesma taxa de maturidade que os humanos, atingindo "
                    "a idade adulta por volta dos 40 anos e podendo viver entre 350 e "
                    "500 anos."
                ),
            },
            {
                "titulo": "Tendência",
                "descricao": (
                    "Os gnomos são mais frequentemente bons; aqueles que tendem à lei "
                    "são sábios, inventores e pesquisadores, enquanto os caóticos são "
                    "brincalhões, trapaceiros e aventureiros."
                ),
            },
            {
                "titulo": "Tamanho",
                "descricao": (
                    "Os gnomos têm entre 90 centímetros e 1,20 metro de altura e pesam "
                    "cerca de 20 kg. Seu tamanho é Pequeno."
                ),
            },
            {
                "titulo": "Deslocamento",
                "descricao": "Seu deslocamento base de caminhada é de 7,5 metros.",
            },
            {
                "titulo": "Visão no Escuro",
                "descricao": (
                    "Acostumado à vida subterrânea, você tem visão no escuro de 18 metros."
                ),
            },
            {
                "titulo": "Esperteza Gnômica",
                "descricao": (
                    "Você tem vantagem em todos os testes de resistência de Inteligência, "
                    "Sabedoria e Carisma contra magia."
                ),
            },
            {
                "titulo": "Idiomas",
                "descricao": "Você pode falar, ler e escrever Comum e Gnômico.",
            },
            {
                "titulo": "Gnomo das Florestas (Sub-raça)",
                "descricao": (
                    "Aumenta Destreza em 1; conhece o truque ilusão menor (Inteligência); "
                    "'Falar com Bestas Pequenas': por meio de sons e gestos, pode "
                    "comunicar ideias simples para bestas de tamanho Pequeno ou menor."
                ),
            },
            {
                "titulo": "Gnomo das Rochas (Sub-raça)",
                "descricao": (
                    "Aumenta Constituição em 1; 'Conhecimento de Artífice': adiciona o "
                    "dobro do bônus de proficiência em testes de História ligados a "
                    "objetos mágicos, alquímicos ou tecnológicos; 'Engenhoqueiro': "
                    "proficiência com ferramentas de engenhoqueiro e pode criar "
                    "dispositivos mecânicos simples (CA 5, 1 PV)."
                ),
            },
        ],
    },
    {
        "nome": "Meio-Elfo",
        "descricao": (
            "Caminhando entre dois mundos, os meio-elfos reúnem a versatilidade e "
            "ambição humanas com os sentidos aguçados e a herança feérica dos elfos."
        ),
        "deslocamento_padrao": "9m",
        "tracos": [
            {
                "titulo": "Incremento no Valor de Habilidade",
                "descricao": (
                    "Seu valor de Carisma aumenta em 2 e outros dois valores de "
                    "habilidade à sua escolha aumentam em 1 cada."
                ),
            },
            {
                "titulo": "Idade",
                "descricao": (
                    "Os meio-elfos amadurecem no mesmo ritmo que os humanos e atingem "
                    "a maioridade por volta dos 20 anos, vivendo frequentemente mais de "
                    "180 anos."
                ),
            },
            {
                "titulo": "Tendência",
                "descricao": (
                    "Os meio-elfos compartilham da inclinação caótica da sua herança "
                    "élfica e valorizam a liberdade pessoal e a expressão criativa, "
                    "tendendo mais frequentemente ao bem."
                ),
            },
            {
                "titulo": "Tamanho",
                "descricao": (
                    "Os meio-elfos têm aproximadamente a mesma altura dos humanos, "
                    "variando de 1,50 metro a 1,80 metro. Seu tamanho é Médio."
                ),
            },
            {
                "titulo": "Deslocamento",
                "descricao": "Seu deslocamento base de caminhada é de 9 metros.",
            },
            {
                "titulo": "Visão no Escuro",
                "descricao": (
                    "Graças ao seu sangue élfico, você tem visão no escuro de 18 metros."
                ),
            },
            {
                "titulo": "Ancestralidade Feérica",
                "descricao": (
                    "Você tem vantagem em testes de resistência contra ser enfeitiçado "
                    "e magia não pode dormir."
                ),
            },
            {
                "titulo": "Versatilidade em Perícia",
                "descricao": (
                    "Você ganha proficiência em duas perícias à sua escolha."
                ),
            },
            {
                "titulo": "Idiomas",
                "descricao": (
                    "Você pode falar, ler e escrever Comum, Élfico e um idioma "
                    "adicional à sua escolha."
                ),
            },
        ],
    },
    {
        "nome": "Meio-Orc",
        "descricao": (
            "Imponentes e obstinados, os meio-orcs combinam a força bruta e a "
            "resistência da herança orc com a determinação de forjar o próprio rumo."
        ),
        "deslocamento_padrao": "9m",
        "tracos": [
            {
                "titulo": "Incremento no Valor de Habilidade",
                "descricao": (
                    "Seu valor de Força aumenta em 2 e seu valor de Constituição "
                    "aumenta em 1."
                ),
            },
            {
                "titulo": "Idade",
                "descricao": (
                    "Os meio-orcs amadurecem um pouco mais rápido que os humanos, "
                    "atingindo a idade adulta aos 14 anos, envelhecem mais depressa e "
                    "raramente vivem mais de 75 anos."
                ),
            },
            {
                "titulo": "Tendência",
                "descricao": (
                    "Os meio-orcs herdam a tendência para o caos de seus pais orcs e "
                    "não são fortemente inclinados ao bem; meio-orcs criados entre "
                    "humanos mostram potencial para o bem."
                ),
            },
            {
                "titulo": "Tamanho",
                "descricao": (
                    "Os meio-orcs são um pouco maiores e mais encorpados que os humanos, "
                    "variando de 1,50 metro a pouco mais de 2,10 metros. Seu tamanho é Médio."
                ),
            },
            {
                "titulo": "Deslocamento",
                "descricao": "Seu deslocamento base de caminhada é de 9 metros.",
            },
            {
                "titulo": "Visão no Escuro",
                "descricao": (
                    "Você tem visão no escuro de 18 metros (em tons de cinza)."
                ),
            },
            {
                "titulo": "Ameaçador",
                "descricao": "Você ganha proficiência na perícia Intimidação.",
            },
            {
                "titulo": "Determinação Implacável",
                "descricao": (
                    "Quando você é reduzido a 0 pontos de vida mas não é morto "
                    "imediatamente, você pode cair para 1 ponto de vida em vez disso. "
                    "Você não pode usar essa característica novamente até terminar um "
                    "descanso longo."
                ),
            },
            {
                "titulo": "Ataques Selvagens",
                "descricao": (
                    "Quando você conseguir um acerto crítico com um ataque de arma "
                    "corpo a corpo, você pode rolar um dos dados de dano da arma uma "
                    "vez mais e adicioná-lo ao dano extra do acerto crítico."
                ),
            },
            {
                "titulo": "Idiomas",
                "descricao": "Você pode falar, ler e escrever Comum e Orc.",
            },
        ],
    },
    {
        "nome": "Tiefling",
        "descricao": (
            "Marcados por uma herança infernal antiga, os tieflings carregam chifres, "
            "cauda e magia sombria, enfrentando olhares desconfiados com astúcia e "
            "presença marcante."
        ),
        "deslocamento_padrao": "9m",
        "tracos": [
            {
                "titulo": "Incremento no Valor de Habilidade",
                "descricao": (
                    "Seu valor de Inteligência aumenta em 1 e seu valor de Carisma "
                    "aumenta em 2."
                ),
            },
            {
                "titulo": "Idade",
                "descricao": (
                    "Os tieflings amadurecem no mesmo ritmo que os humanos, mas vivem "
                    "alguns anos a mais, chegando a cerca de 100 anos."
                ),
            },
            {
                "titulo": "Tendência",
                "descricao": (
                    "Os tieflings não possuem uma tendência inata; muitos seguem "
                    "caminhos caóticos ou neutros, mas qualquer alinhamento é possível."
                ),
            },
            {
                "titulo": "Tamanho",
                "descricao": (
                    "Os tieflings têm aproximadamente o mesmo tamanho e compleição dos "
                    "humanos. Seu tamanho é Médio."
                ),
            },
            {
                "titulo": "Deslocamento",
                "descricao": "Seu deslocamento base de caminhada é de 9 metros.",
            },
            {
                "titulo": "Visão no Escuro",
                "descricao": (
                    "Você tem visão no escuro de 18 metros (em tons de cinza)."
                ),
            },
            {
                "titulo": "Resistência Infernal",
                "descricao": "Você tem resistência a dano de fogo.",
            },
            {
                "titulo": "Legado Infernal",
                "descricao": (
                    "Você conhece o truque taumaturgia. Quando alcança o 3º nível, "
                    "pode conjurar a magia repreensão infernal como uma magia de 2º "
                    "nível uma vez por descanso longo. Quando alcança o 5º nível, pode "
                    "conjurar a magia escuridão uma vez por descanso longo. Carisma é a "
                    "sua habilidade de conjuração para essas magias."
                ),
            },
            {
                "titulo": "Idiomas",
                "descricao": "Você pode falar, ler e escrever Comum e Infernal.",
            },
        ],
    },
]


class Command(BaseCommand):
    help = "Popula todas as 9 raças básicas do D&D 5e e seus traços no catálogo."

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

        for raca_data in RACAS_5E:
            especie, _ = EspecieModelo.objects.update_or_create(
                nome=raca_data["nome"],
                defaults={
                    "descricao": raca_data["descricao"],
                    "deslocamento_padrao": raca_data["deslocamento_padrao"],
                    "criado_por": criador,
                },
            )
            especie.tracos.all().delete()
            for traco in raca_data["tracos"]:
                TracoEspecieModelo.objects.create(
                    especie=especie,
                    titulo=traco["titulo"],
                    descricao=traco["descricao"],
                )
                total_tracos += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"{len(RACAS_5E)} raças do D&D 5e populadas com {total_tracos} traços no total."
            )
        )