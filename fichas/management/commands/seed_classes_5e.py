from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from fichas.models import (
    CaracteristicaClasseModelo,
    CaracteristicaSubclasseModelo,
    ClasseModelo,
    SubclasseModelo,
)


CLASSES_5E_2014 = [
    {
        "nome": "Bárbaro",
        "descricao": (
            "Combatente feroz impulsionado por fúria primordial, alta resistência "
            "física e ataques brutais com armas corpo a corpo."
        ),
        "dado_vida": "d12",
        "salvaguardas_padrao": "FOR,CON",
        "caracteristicas": [
            {
                "titulo": "Fúria",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Como ação bônus (sem armadura pesada), entra em fúria com "
                    "vantagem em testes e salvaguardas de Força, bônus de dano "
                    "em ataques corpo a corpo com Força e resistência a dano "
                    "contundente, cortante e perfurante. Dura 1 minuto (encerra "
                    "antes se não atacar ou sofrer dano desde o último turno). "
                    "Não permite conjurar ou manter concentração em magias."
                ),
            },
            {
                "titulo": "Defesa sem Armadura",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Sem armadura, a CA é 10 + mod. Destreza + mod. Constituição "
                    "(pode usar escudo)."
                ),
            },
            {
                "titulo": "Ataque Descuidado",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Ao fazer o primeiro ataque no seu turno, pode obter vantagem "
                    "em jogadas de ataque corpo a corpo com Força durante o "
                    "turno, mas ataques contra você têm vantagem até o seu "
                    "próximo turno."
                ),
            },
            {
                "titulo": "Sentido de Perigo",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Vantagem em salvaguardas de Destreza contra efeitos visíveis "
                    "(como armadilhas e magias), exceto se estiver cego, surdo "
                    "ou incapacitado."
                ),
            },
            {
                "titulo": "Caminho Primitivo",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Escolhe um Caminho Primitivo que concede características nos "
                    "níveis 3, 6, 10 e 14 (ex.: Caminho do Berserker ou "
                    "Caminho do Guerreiro Totêmico)."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Aumenta um valor de atributo em 2 ou dois em 1 (máx. 20), "
                    "ou adquire um talento (repete-se nos níveis 8, 12, 16 e 19)."
                ),
            },
            {
                "titulo": "Ataque Extra",
                "nivel_obtido": "Nível 5",
                "descricao": (
                    "Pode atacar duas vezes, em vez de uma, sempre que realizar "
                    "a ação Atacar no seu turno."
                ),
            },
            {
                "titulo": "Movimento Rápido",
                "nivel_obtido": "Nível 5",
                "descricao": (
                    "Seu deslocamento aumenta em 3 metros enquanto você não "
                    "estiver vestindo armadura pesada."
                ),
            },
            {
                "titulo": "Instinto Selvagem",
                "nivel_obtido": "Nível 7",
                "descricao": (
                    "Vantagem em jogadas de iniciativa e pode agir normalmente no "
                    "primeiro turno se for surpreendido, desde que entre em fúria "
                    "como primeira ação."
                ),
            },
            {
                "titulo": "Crítico Brutal",
                "nivel_obtido": "Nível 9",
                "descricao": (
                    "Rola um dado de dano extra de arma ao determinar o dano de "
                    "um acerto crítico corpo a corpo (aumenta para 2 dados no "
                    "13º nível e 3 dados no 17º)."
                ),
            },
            {
                "titulo": "Fúria Implacável",
                "nivel_obtido": "Nível 11",
                "descricao": (
                    "Se cair a 0 PV em fúria sem morrer imediatamente, pode "
                    "fazer salvaguarda de Constituição CD 10 para ficar com 1 PV "
                    "(CD aumenta em 5 a cada uso após o primeiro; reseta em "
                    "descanso curto ou longo)."
                ),
            },
            {
                "titulo": "Fúria Persistente",
                "nivel_obtido": "Nível 15",
                "descricao": (
                    "Sua fúria só termina antes de 1 minuto se você cair "
                    "inconsciente ou decidir encerrá-la como ação bônus."
                ),
            },
            {
                "titulo": "Força Indomável",
                "nivel_obtido": "Nível 18",
                "descricao": (
                    "Se o total de um teste de Força for menor que seu valor de "
                    "Força, você pode usar o valor de Força no lugar do total."
                ),
            },
            {
                "titulo": "Campeão Primitivo",
                "nivel_obtido": "Nível 20",
                "descricao": (
                    "Seus valores de Força e Constituição aumentam em 4, e o "
                    "máximo para esses atributos passa a ser 24."
                ),
            },
        ],
        "subclasses": [
            (
                "Caminho do Berserker",
                "Canaliza a fúria em frenesi violento, resistência mental e retaliação.",
                [
                    ("Frenesi", "Nível 3", "Enquanto em fúria, pode fazer um ataque corpo a corpo com arma como ação bônus em cada turno; ganha 1 nível de exaustão ao fim da fúria."),
                    ("Mentalidade Inabalável", "Nível 6", "Não pode ser enfeitiçado ou amedrontado enquanto estiver em fúria."),
                    ("Presença Intimidante", "Nível 10", "Usa ação para assustar criatura a até 9m (salvaguarda de Sabedoria ou fica amedrontada por 1 minuto)."),
                    ("Retaliação", "Nível 14", "Quando sofre dano de criatura a até 1,5m, pode usar reação para fazer um ataque corpo a corpo com arma contra ela."),
                ],
            ),
            (
                "Caminho do Guerreiro Totêmico",
                "Aceita orientação espiritual de animais totêmicos como Urso, Águia e Lobo.",
                [
                    ("Espírito do Totem", "Nível 3", "Escolhe totem de Urso (resistência a quase todos os danos em fúria), Águia ou Lobo; pode conjurar Sentido de Besta e Falar com Animais como rituais."),
                    ("Aspecto da Besta", "Nível 6", "Ganhar benefício passivo permanente baseado em Urso, Águia ou Lobo."),
                    ("Andarilho Espiritual", "Nível 10", "Conjura Comunhão com a Natureza como ritual."),
                    ("Sintonia Totêmica", "Nível 14", "Ganhar efeito avançado em fúria baseado em Urso, Águia ou Lobo."),
                ],
            ),
        ],
    },
    {
        "nome": "Bardo",
        "descricao": (
            "Conjurador versátil baseado em Carisma que tece magia através de "
            "música, poesia e palavras, inspirando aliados e acumulando segredos."
        ),
        "dado_vida": "d8",
        "salvaguardas_padrao": "DES,CAR",
        "caracteristicas": [
            {
                "titulo": "Conjuração",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Conjura magias de Bardo usando Carisma e instrumento musical "
                    "como foco arcano; conhece um número definido de magias e "
                    "pode conjurar magias conhecidas com marcador ritual."
                ),
            },
            {
                "titulo": "Inspiração de Bardo",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Como ação bônus, concede dado de inspiração (d6 inicial; d8 "
                    "no 5º, d10 no 10º, d12 no 15º) a criatura a até 18m que possa "
                    "ouvi-lo; em 10 minutos, ela pode somá-lo a um teste de "
                    "atributo, ataque ou salvaguarda (após a rolagem)."
                ),
            },
            {
                "titulo": "Pau pra Toda Obra",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Adiciona metade do bônus de proficiência (arredondado para "
                    "baixo) a qualquer teste de atributo do qual não faça parte."
                ),
            },
            {
                "titulo": "Descanso Curto / Canção do Descanso",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Durante descanso curto, você e aliados que ouvirem sua "
                    "música/discurso recuperam PV extras (1d6 inicial; cresce nos "
                    "níveis 9, 13 e 17) ao gastarem Dados de Vida."
                ),
            },
            {
                "titulo": "Colégio de Bardo",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Escolhe um Colégio de Bardo que concede características nos "
                    "níveis 3, 6 e 14 (ex.: Colégio do Conhecimento ou Colégio "
                    "da Bravura)."
                ),
            },
            {
                "titulo": "Especialização",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Dobra o bônus de proficiência em 2 perícias ou ferramentas de "
                    "ladrão (e em mais 2 no 10º nível)."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Aumenta um valor de atributo em 2 ou dois em 1 (máx. 20), "
                    "ou adquire um talento (repete-se nos níveis 8, 12, 16 e 19)."
                ),
            },
            {
                "titulo": "Fonte de Inspiração",
                "nivel_obtido": "Nível 5",
                "descricao": (
                    "Recupera todos os usos gastos de Inspiração de Bardo ao "
                    "concluir um descanso curto ou longo."
                ),
            },
            {
                "titulo": "Contra-Encantamento",
                "nivel_obtido": "Nível 6",
                "descricao": (
                    "Como ação, inicia performance que dura até o fim do próximo "
                    "turno; criaturas amigáveis a até 9m que possam ouvi-lo têm "
                    "vantagem contra amedrontado ou enfeitiçado."
                ),
            },
            {
                "titulo": "Segredos Mágicos",
                "nivel_obtido": "Nível 10",
                "descricao": (
                    "Aprende 2 magias de qualquer classe (ganha mais 2 nos "
                    "níveis 14 e 18), que contam como magias de Bardo."
                ),
            },
            {
                "titulo": "Inspiração Superior",
                "nivel_obtido": "Nível 20",
                "descricao": (
                    "Quando rolar iniciativa sem usos restantes de Inspiração de "
                    "Bardo, recupera 1 uso."
                ),
            },
        ],
        "subclasses": [
            (
                "Colégio do Conhecimento",
                "Reúne sabedoria de diversas fontes para sabotar inimigos e ampliar perícias.",
                [
                    ("Proficiências Bônus", "Nível 3", "Ganhar proficiência em 3 perícias à escolha."),
                    ("Palavras de Interrupção", "Nível 3", "Usa reação para gastar dado de Inspiração de Bardo e subtrair do ataque, teste de dano ou teste de atributo de criatura a até 18m."),
                    ("Segredos Mágicos Adicionais", "Nível 6", "Aprende 2 magias de qualquer classe."),
                    ("Perícia Inigualável", "Nível 14", "Pode adicionar dado de Inspiração de Bardo a um teste de atributo próprio após rolar, mas antes de saber o resultado."),
                ],
            ),
            (
                "Colégio da Bravura",
                "Celebra feitos heroicos combinando inspiração tática, armas marciais e ataques extras.",
                [
                    ("Proficiências Bônus", "Nível 3", "Ganhar proficiência com armaduras médias, escudos e armas marciais."),
                    ("Inspiração em Combate", "Nível 3", "Aliado pode somar dado de Inspiração ao dano de arma ou usá-lo como reação para somar à CA contra um ataque."),
                    ("Ataque Extra", "Nível 6", "Pode atacar duas vezes na ação Atacar no seu turno."),
                    ("Magia de Batalha", "Nível 14", "Quando usar a ação para conjurar magia de Bardo, pode fazer um ataque com arma como ação bônus."),
                ],
            ),
        ],
    },
    {
        "nome": "Bruxo",
        "descricao": (
            "Conjurador de Carisma ligado a um patrono extraplanar, combinando "
            "Magia de Pacto, Invocações Místicas e Arcana Mística."
        ),
        "dado_vida": "d8",
        "salvaguardas_padrao": "SAB,CAR",
        "caracteristicas": [
            {
                "titulo": "Patrono Transcendental",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Estabelece pacto com uma entidade (A Arquifada, O Corruptor "
                    "ou O Grande Antigo), recebendo características nos níveis "
                    "1, 6, 10 e 14."
                ),
            },
            {
                "titulo": "Magia de Pacto",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Conjura magias conhecidas de Bruxo (Carisma) usando "
                    "espaços de magia de mesmo círculo que recuperam em "
                    "descanso curto ou longo."
                ),
            },
            {
                "titulo": "Invocações Místicas",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Aprende fragmentos de conhecimento proibido (2 no 2º nível; "
                    "aumenta ao longo dos níveis) que concedem habilidades ou "
                    "magias à vontade/especiais."
                ),
            },
            {
                "titulo": "Dádiva do Pacto",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Seu patrono concede dádiva: Pacto da Corrente, Pacto da "
                    "Lâmina ou Pacto do Tomo."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Aumenta um valor de atributo em 2 ou dois em 1 (máx. 20), "
                    "ou adquire um talento (repete-se nos níveis 8, 12, 16 e 19)."
                ),
            },
            {
                "titulo": "Arcana Mística",
                "nivel_obtido": "Nível 11",
                "descricao": (
                    "Escolhe 1 magia de 6º círculo como Arcana para conjurar 1x "
                    "por descanso longo sem gastar espaço; ganha 7º no 13º nível, "
                    "8º no 15º e 9º no 17º."
                ),
            },
            {
                "titulo": "Mestre Místico",
                "nivel_obtido": "Nível 20",
                "descricao": (
                    "Pode gastar 1 minuto suplicando ao patrono para recuperar "
                    "todos os espaços gastos de Magia de Pacto (1x por descanso "
                    "longo)."
                ),
            },
        ],
        "subclasses": [
            (
                "A Arquifada",
                "Pacto com senhor ou senhora das fadas focado em encanto, ilusão e teleporte.",
                [
                    ("Lista de Magias Expandida", "Nível 1", "Adiciona magias temáticas às opções de magia de Bruxo (ex.: Sono, Passo Nebuloso, Piscar)."),
                    ("Presença Feérica", "Nível 1", "Usa ação para emanar aura em cubo de 3m; criaturas na área fazem salvaguarda de Sabedoria ou ficam enfeitiçadas/amedrontadas (1x/descanso curto ou longo)."),
                    ("Escapada Nebulosa", "Nível 6", "Como reação ao sofrer dano, torna-se invisível e teleporta-se até 18m (1x/descanso curto ou longo)."),
                    ("Defesas Sedutoras", "Nível 10", "Imune a ser enfeitiçado e pode refletir dano psíquico de quem tentar enfeitiçá-lo."),
                    ("Delírio Sombrio", "Nível 14", "Usa ação para mergulhar criatura em ilusão por até 1 minuto (1x/descanso curto ou longo)."),
                ],
            ),
            (
                "O Corruptor",
                "Pacto com entidade maligna dos planos inferiores voltada a destruição, fogo e sorte sombria.",
                [
                    ("Lista de Magias Expandida", "Nível 1", "Adiciona magias infernais/ofensivas às opções de magia (ex.: Mãos Flamejantes, Bola de Fogo, Muralha de Fogo)."),
                    ("Bênção do Obscuro", "Nível 1", "Ao reduzir criatura hostil a 0 PV, ganha PV temporários iguais a mod. Carisma + nível de Bruxo (mín. 1)."),
                    ("Sorte do Próprio Obscuro", "Nível 6", "Adiciona 1d10 a teste de atributo ou salvaguarda após rolar (1x/descanso curto ou longo)."),
                    ("Resistência Infernal", "Nível 10", "Escolhe um tipo de dano após cada descanso longo para ganhar resistência contra ele."),
                    ("Lançar no Inferno", "Nível 14", "Ao acertar ataque, banir alvo temporariamente pelos planos inferiores causando 10d10 de dano psíquico (1x/descanso longo)."),
                ],
            ),
            (
                "O Grande Antigo",
                "Pacto com entidade misteriosa e alienígena focado em telepatia e magia mental.",
                [
                    ("Lista de Magias Expandida", "Nível 1", "Adiciona magias psíquicas/mentais às opções (ex.: Sussurros Dissonantes, Detectar Pensamentos, Dominar Monstro)."),
                    ("Despertar a Mente", "Nível 1", "Comunicação telepática bidirecional com qualquer criatura a até 9m que compreenda um idioma."),
                    ("Proteção Entrópica", "Nível 6", "Quando criatura faz ataque contra você, usa reação para impor desvantagem; se errar, você ganha vantagem contra ela no próximo turno."),
                    ("Escudo de Pensamentos", "Nível 10", "Pensamentos não podem ser lidos a menos que permita; resistência a dano psíquico e reflete metade do dano psíquico recebido."),
                    ("Criar Thrall", "Nível 14", "Usa ação para enfeitiçar humanoide incapacitado de forma contínua e manter vínculo telepático."),
                ],
            ),
        ],
    },
    {
        "nome": "Clérigo",
        "descricao": (
            "Conjurador divino baseado em Sabedoria que atua como suporte, "
            "curandeiro, controlador de mortos-vivos ou combatente sagrado."
        ),
        "dado_vida": "d8",
        "salvaguardas_padrao": "SAB,CAR",
        "caracteristicas": [
            {
                "titulo": "Conjuração",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Prepara magias de Clérigo (Sabedoria) diariamente usando "
                    "símbolo sagrado como foco; pode conjurar magias preparadas "
                    "com marcador ritual."
                ),
            },
            {
                "titulo": "Domínio Divino",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Escolhe um Domínio Divino que concede magias de domínio "
                    "sempre preparadas e características nos níveis 1, 2, 6, 8 "
                    "e 17."
                ),
            },
            {
                "titulo": "Canalizar Divindade",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Canaliza energia divina para Expulsar Mortos-Vivos ou efeito "
                    "do domínio (1 uso inicial; 2 no 6º nível e 3 no 18º; "
                    "recupera em descanso curto ou longo)."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Aumenta um valor de atributo em 2 ou dois em 1 (máx. 20), "
                    "ou adquire um talento (repete-se nos níveis 8, 12, 16 e 19)."
                ),
            },
            {
                "titulo": "Destruir Mortos-Vivos",
                "nivel_obtido": "Nível 5",
                "descricao": (
                    "Mortos-vivos que falharem na salvaguarda contra Expulsar "
                    "Mortos-Vivos são destruídos instantaneamente se seu ND for "
                    "igual ou inferior ao limite da tabela (começa em ND 1/2)."
                ),
            },
            {
                "titulo": "Intervenção Divina",
                "nivel_obtido": "Nível 10",
                "descricao": (
                    "Pode implorar à divindade por ajuda (rola d100; sucesso se "
                    "rolar igual ou menor ao nível de Clérigo; se bem-sucedido, "
                    "não pode usar novamente por 7 dias)."
                ),
            },
            {
                "titulo": "Intervenção Divina Aprimorada",
                "nivel_obtido": "Nível 20",
                "descricao": (
                    "Sua súplica por Intervenção Divina é atendida "
                    "automaticamente, sem necessidade de rolagem."
                ),
            },
        ],
        "subclasses": [
            (
                "Domínio da Vida",
                "Focado em cura potente, restauração e proteção vital.",
                [
                    ("Magias de Domínio", "Nível 1", "Mantém magias como Bênção, Curar Ferimentos, Restauração Menor e Curar Ferimentos em Massa sempre preparadas."),
                    ("Discípulo da Vida", "Nível 1", "Magias de cura de 1º círculo ou superior restauram PV adicionais iguais a 2 + círculo da magia."),
                    ("Canalizar Divindade: Preservar a Vida", "Nível 2", "Usa ação para restaurar até 5x o nível de Clérigo em PV divididos entre criaturas a até 9m (até metade do máximo de PV de cada)."),
                    ("Curandeiro Abençoado", "Nível 6", "Ao conjurar magia de cura em outra criatura com espaço de magia, você também recupera 2 + círculo da magia em PV."),
                    ("Golpe Divino", "Nível 8", "1x por turno ao acertar ataque com arma, causa +1d8 de dano radiante (sobe para 2d8 no 14º nível)."),
                    ("Cura Suprema", "Nível 17", "Ao usar dado para restaurar PV com magia, usa o valor máximo possível em cada dado."),
                ],
            ),
            (
                "Domínio da Luz",
                "Canaliza luz solar, dissipação de trevas e dano radiante/ígeneo.",
                [
                    ("Magias de Domínio", "Nível 1", "Mantém magias como Mãos Flamejantes, Raio Ardente, Bola de Fogo e Muralha de Fogo sempre preparadas."),
                    ("Truque Bônus", "Nível 1", "Aprende o truque Luz se ainda não o conhecer."),
                    ("Labareda Protetora", "Nível 1", "Como reação quando atacado a até 9m, impõe desvantagem no ataque (usos = mod. Sabedoria, mín. 1; recupera em descanso longo)."),
                    ("Canalizar Divindade: Radiação do Amanhecer", "Nível 2", "Dissipa escuridão mágica em 9m e impõe salvaguarda de Constituição em criaturas inimigas na área (dano radiante de 2d10 + nível de Clérigo)."),
                    ("Labareda Aprimorada", "Nível 6", "Pode usar Labareda Protetora quando criatura a até 9m atacar outra que não seja você."),
                    ("Potência dos Feitiços", "Nível 8", "Adiciona modificador de Sabedoria ao dano causado por qualquer truque de Clérigo."),
                    ("Coroa de Luz", "Nível 17", "Usa ação para irradiar luz brilhante em 18m por 1 minuto; inimigos têm desvantagem contra magias que causem dano ígneo ou radiante."),
                ],
            ),
            (
                "Domínio da Guerra",
                "Une fé e combate marcial com ataques extras, bônus de acerto e proteção.",
                [
                    ("Magias de Domínio", "Nível 1", "Mantém magias como Escudo da Fé, Poder Divino, Cruzada do Manto e Espírito Guardião sempre preparadas."),
                    ("Proficiências Bônus", "Nível 1", "Ganhar proficiência com armas marciais e armaduras pesadas."),
                    ("Sacerdote da Guerra", "Nível 1", "Ao usar ação Atacar, pode fazer 1 ataque com arma como ação bônus (usos = mod. Sabedoria, mín. 1; recupera em descanso longo)."),
                    ("Canalizar Divindade: Ataque Direcionado", "Nível 2", "Ganhar +10 em jogada de ataque após ver a rolagem mas antes de saber o resultado."),
                    ("Canalizar Divindade: Bênção do Deus da Guerra", "Nível 6", "Quando aliado a até 9m faz ataque, pode usar reação para conceder +10 na jogada de ataque."),
                    ("Golpe Divino", "Nível 8", "1x por turno ao acertar ataque com arma, causa +1d8 de dano de mesmo tipo da arma (sobe para 2d8 no 14º nível)."),
                    ("Avatar da Batalha", "Nível 17", "Ganhar resistência a dano contundente, cortante e perfurante de armas não mágicas."),
                ],
            ),
        ],
    },
    {
        "nome": "Druida",
        "descricao": (
            "Guardião da natureza baseado em Sabedoria que domina magia primal "
            "e a Forma Selvagem para assumir formas animais."
        ),
        "dado_vida": "d8",
        "salvaguardas_padrao": "INT,SAB",
        "caracteristicas": [
            {
                "titulo": "Druídico",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Conhece o idioma secreto Druídico e pode deixar mensagens "
                    "ocultas que outros não percebem sem percepção passiva/teste "
                    "adequado."
                ),
            },
            {
                "titulo": "Conjuração",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Prepara magias de Druida (Sabedoria) diariamente usando "
                    "foco druídico; pode conjurar magias preparadas com marcador "
                    "ritual."
                ),
            },
            {
                "titulo": "Forma Selvagem",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Usa ação para assumir forma de besta que já tenha visto "
                    "(2 usos; recupera em descanso curto ou longo; dura metade "
                    "do nível de Druida em horas, com limitações de ND e "
                    "deslocamento de natação/voo)."
                ),
            },
            {
                "titulo": "Círculo Druídico",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Escolhe um Círculo Druídico que concede características nos "
                    "níveis 2, 6, 10 e 14 (ex.: Círculo da Terra ou Círculo da "
                    "Lua)."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Aumenta um valor de atributo em 2 ou dois em 1 (máx. 20), "
                    "ou adquire um talento (repete-se nos níveis 8, 12, 16 e 19)."
                ),
            },
            {
                "titulo": "Corpo Atemporal",
                "nivel_obtido": "Nível 18",
                "descricao": (
                    "A cada 10 anos que passam, seu corpo envelhece apenas 1 ano."
                ),
            },
            {
                "titulo": "Magias Bestiais",
                "nivel_obtido": "Nível 18",
                "descricao": (
                    "Pode conjurar muitas de suas magias de Druida enquanto "
                    "estiver na Forma Selvagem (sem componentes materiais)."
                ),
            },
            {
                "titulo": "Arquidruida",
                "nivel_obtido": "Nível 20",
                "descricao": (
                    "Pode usar Forma Selvagem um número ilimitado de vezes."
                ),
            },
        ],
        "subclasses": [
            (
                "Círculo da Lua",
                "Especializa-se em formas animais mais poderosas para combate e transformação em ação bônus.",
                [
                    ("Forma Selvagem de Combate", "Nível 2", "Usa Forma Selvagem como ação bônus e pode gastar espaço de magia para recuperar 1d8 de PV por círculo do espaço enquanto transformado."),
                    ("Formas Circulares", "Nível 2", "Pode assumir formas de bestas com ND até 1 no 2º nível, e depois ND = nível de Druida / 3 (arredondado para baixo), ignorando restrições de natação/voo de níveis iniciais."),
                    ("Ataque Mágico", "Nível 6", "Ataques na forma de besta contam como mágicos para superar resistências e imunidades."),
                    ("Forma Selvagem Elemental", "Nível 10", "Gasta 2 usos de Forma Selvagem para se transformar em Elemental de Ar, Água, Fogo ou Terra."),
                    ("Mil Formas", "Nível 14", "Conjura Alterar Aparência à vontade."),
                ],
            ),
            (
                "Círculo da Terra",
                "Liga-se a biomas específicos para recuperar espaços de magia e acessar magias de círculo.",
                [
                    ("Truque Bônus", "Nível 2", "Aprende 1 truque adicional de Druida."),
                    ("Recuperação Natural", "Nível 2", "Em descanso curto, recupera espaços de magia gastos cuja soma dos círculos seja até metade do nível de Druida (arredondado para cima; máx. 5º círculo; 1x/descanso longo)."),
                    ("Círculo de Magias", "Nível 3", "Escolhe tipo de terreno (Ártico, Costa, Deserto, Floresta, Montanha, Pântano, Pradaria ou Subterrâneo) para ganhar magias de círculo sempre preparadas."),
                    ("Passos sem Rastro", "Nível 6", "Move-se por terreno difícil não mágico sem custo extra e não deixa rastros/pistas."),
                    ("Proteção da Natureza", "Nível 10", "Imune a doenças e às condições enfeitiçado ou amedrontado por elementais ou fadas."),
                    ("Santuário da Natureza", "Nível 14", "Criaturas de tipos como bestas, elementais, fadas, mortos-vivos ou plantas precisam fazer salvaguarda de Sabedoria para atacá-lo."),
                ],
            ),
        ],
    },
    {
        "nome": "Feiticeiro",
        "descricao": (
            "Conjurador de magia inata baseado em Carisma que manipula feitiços "
            "por meio de Pontos de Feitiçaria e Metamagia."
        ),
        "dado_vida": "d6",
        "salvaguardas_padrao": "CON,CAR",
        "caracteristicas": [
            {
                "titulo": "Conjuração",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Conjura magias conhecidas de Feiticeiro usando Carisma e "
                    "foco arcano."
                ),
            },
            {
                "titulo": "Origem de Feitiçaria",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Escolhe a fonte da magia inata (Linhagem Dracônica ou "
                    "Magia Selvagem), recebendo características nos níveis 1, 6, "
                    "14 e 18."
                ),
            },
            {
                "titulo": "Fonte de Magia",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Possui Pontos de Feitiçaria (igual ao nível de Feiticeiro) "
                    "para criar espaços de magia, converter espaços em pontos "
                    "ou alimentar Metamagia."
                ),
            },
            {
                "titulo": "Metamagia",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Aprende opções de Metamagia (como Magia Acelerada, Magia "
                    "Cuidadosa, Magia Duplicada ou Magia Sutil) no 3º nível, "
                    "ganhando mais nos níveis 10 e 17."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Aumenta um valor de atributo em 2 ou dois em 1 (máx. 20), "
                    "ou adquire um talento (repete-se nos níveis 8, 12, 16 e 19)."
                ),
            },
            {
                "titulo": "Restauração Mística",
                "nivel_obtido": "Nível 20",
                "descricao": (
                    "Recupera 4 Pontos de Feitiçaria gastos sempre que concluir "
                    "um descanso curto."
                ),
            },
        ],
        "subclasses": [
            (
                "Linhagem Dracônica",
                "Herança de dragão que concede PV extras, CA natural, afinidade elemental e asas.",
                [
                    ("Ancestral Dracônico", "Nível 1", "Escolhe tipo de dragão para afinidade elemental, fluência em Dracônico e dobro do bônus de proficiência em testes de Carisma com dragões."),
                    ("Resiliência Dracônica", "Nível 1", "+1 PV por nível de Feiticeiro e, sem armadura, CA = 13 + mod. Destreza."),
                    ("Afinidade Elemental", "Nível 6", "Adiciona modificador de Carisma a uma jogada de dano de magia do tipo do ancestral e pode gastar 1 ponto de feitiçaria para resistência ao tipo por 1 hora."),
                    ("Asas de Dragão", "Nível 14", "Como ação bônus, manifesta asas de dragão ganhando deslocamento de voo igual ao deslocamento atual."),
                    ("Presença Dracônica", "Nível 18", "Gasta 5 pontos de feitiçaria para emanar aura de medo ou admiração em 18m por até 1 minuto."),
                ],
            ),
            (
                "Magia Selvagem",
                "Magia inata caótica e imprevisível sujeita a surtos de magia selvagem.",
                [
                    ("Surto de Magia Selvagem", "Nível 1", "Após conjurar magia de Feiticeiro de 1º círculo ou superior, o Mestre pode pedir d20; em 1, rola na tabela de Magia Selvagem."),
                    ("Marés do Caos", "Nível 1", "Ganhar vantagem em uma jogada de ataque, teste de atributo ou salvaguarda (1x/descanso longo; reseta ao ativar Surto de Magia Selvagem)."),
                    ("Bendizer a Sorte", "Nível 6", "Como reação quando outra criatura rola d20, gasta 2 pontos de feitiçaria para rolar 1d4 e somar ou subtrair do resultado."),
                    ("Caos Controlado", "Nível 14", "Quando rolar na tabela de Magia Selvagem, pode rolar duas vezes e escolher qualquer um dos resultados."),
                    ("Bombardeio de Magia", "Nível 18", "Ao rolar dano de magia e tirar o valor máximo em um dado, rola o dado novamente e soma ao dano (1x/turno)."),
                ],
            ),
        ],
    },
    {
        "nome": "Guerreiro",
        "descricao": (
            "Mestre das armas e armaduras baseado em Força ou Destreza, com "
            "Estilo de Luta, Retomar o Fôlego, Surto de Ação e Ataques Extras."
        ),
        "dado_vida": "d10",
        "salvaguardas_padrao": "FOR,CON",
        "caracteristicas": [
            {
                "titulo": "Estilo de Luta",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Adota estilo especializado: Arquearia, Defesa, Duelismo, "
                    "Grande Arma, Proteção ou Combate com Duas Armas."
                ),
            },
            {
                "titulo": "Retomar o Fôlego",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Como ação bônus, recupera PV iguais a 1d10 + nível de "
                    "Guerreiro (1x por descanso curto ou longo)."
                ),
            },
            {
                "titulo": "Surto de Ação",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Realiza uma ação adicional além da ação normal e possível "
                    "ação bônus no seu turno (1x por descanso curto ou longo; 2 "
                    "usos no 17º nível)."
                ),
            },
            {
                "titulo": "Arquétipo Marcial",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Escolhe um Arquétipo Marcial que concede características nos "
                    "níveis 3, 7, 10, 15 e 18 (ex.: Campeão, Mestre de Batalha "
                    "ou Cavaleiro Arcano)."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Aumenta um valor de atributo em 2 ou dois em 1 (máx. 20), "
                    "ou adquire um talento (repete-se nos níveis 6, 8, 12, 14, "
                    "16 e 19)."
                ),
            },
            {
                "titulo": "Ataque Extra",
                "nivel_obtido": "Nível 5",
                "descricao": (
                    "Ataca duas vezes na ação Atacar (aumenta para três vezes no "
                    "11º nível e quatro vezes no 20º nível)."
                ),
            },
            {
                "titulo": "Indomável",
                "nivel_obtido": "Nível 9",
                "descricao": (
                    "Pode repetir uma salvaguarda que falhou, devendo usar o "
                    "novo resultado (1x por descanso longo; 2 no 13º nível e 3 "
                    "no 17º)."
                ),
            },
        ],
        "subclasses": [
            (
                "Campeão",
                "Foca no aperfeiçoamento físico, margem de crítico ampliada e atletismo.",
                [
                    ("Crítico Aprimorado", "Nível 3", "Jogadas de ataque com arma marcam acerto crítico com 19 ou 20 no d20."),
                    ("Atleta Notável", "Nível 3", "Adiciona metade do bônus de proficiência (arredondado para cima) a testes de Força, Destreza ou Constituição sem proficiência; distância de salto aumenta."),
                    ("Estilo de Luta Adicional", "Nível 10", "Escolhe um segundo estilo de luta da lista do Guerreiro."),
                    ("Crítico Superior", "Nível 15", "Jogadas de ataque com arma marcam acerto crítico com 18, 19 ou 20 no d20."),
                    ("Sobrevivente", "Nível 18", "No início de cada turno, recupera PV iguais a 5 + mod. Constituição se tiver no máximo metade dos PV e pelo menos 1 PV."),
                ],
            ),
            (
                "Mestre de Batalha",
                "Usa manobras táticas alimentadas por dados de superioridade.",
                [
                    ("Manobras", "Nível 3", "Aprende 3 manobras (ex.: Aparar, Ataque de Precisão, Ataque Tripé, Desarmar) e ganha 4 dados de superioridade d8 (crescem nos níveis 7, 10 e 15)."),
                    ("Estudante da Guerra", "Nível 3", "Ganhar proficiência com um tipo de ferramenta de artesão."),
                    ("Conheça o seu Inimigo", "Nível 7", "Observando criatura fora de combate por 1 minuto, aprende informações comparativas sobre suas capacidades."),
                    ("Implacável", "Nível 15", "Ao rolar iniciativa sem dados de superioridade restantes, recupera 1 dado de superioridade."),
                ],
            ),
            (
                "Cavaleiro Arcano",
                "Combina técnica marcial com magia arcana de abjuração e evocação (Inteligência).",
                [
                    ("Conjuração", "Nível 3", "Conjura magias da lista do Mago (predominantemente Abjuração e Evocação) usando Inteligência."),
                    ("Arma Vinculada", "Nível 3", "Cria vínculo com até duas armas para não poder ser desarmado e invocá-las para a mão como ação bônus."),
                    ("Magia de Guerra", "Nível 7", "Quando usar a ação para conjurar um truque, pode fazer 1 ataque com arma como ação bônus."),
                    ("Investida Arcana", "Nível 10", "Teleporta-se até 9m ao usar Surto de Ação."),
                    ("Magia de Guerra Aprimorada", "Nível 15", "Quando usar a ação para conjurar magia de Guerreiro, pode fazer 1 ataque com arma como ação bônus."),
                    ("Golpe Arcano", "Nível 18", "Ao usar ação para conjurar magia, pode fazer 1 ataque com arma; o alvo tem desvantagem na próxima salvaguarda contra sua magia até o fim do próximo turno."),
                ],
            ),
        ],
    },
    {
        "nome": "Ladino",
        "descricao": (
            "Especialista furtivo e preciso baseado em Destreza, com Ataque "
            "Furtivo, Especialização, Ação Ardilosa, Evasão e Esquiva Sobrenatural."
        ),
        "dado_vida": "d8",
        "salvaguardas_padrao": "DES,INT",
        "caracteristicas": [
            {
                "titulo": "Especialização",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Dobra o bônus de proficiência em 2 perícias ou ferramentas "
                    "de ladrão (e em mais 2 no 6º nível)."
                ),
            },
            {
                "titulo": "Ataque Furtivo",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "1x por turno, causa dano extra (1d6 inicial; sobe 1d6 a cada "
                    "2 níveis até 10d6 no 19º) ao acertar com arma de acuidade "
                    "ou à distância tendo vantagem ou aliado não incapacitado a "
                    "até 1,5m do alvo (sem desvantagem)."
                ),
            },
            {
                "titulo": "Gíria de Ladrão",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Conhece a linguagem secreta da Gíria de Ladrão, permitindo "
                    "deixar mensagens ocultas e entender sinais."
                ),
            },
            {
                "titulo": "Ação Ardilosa",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Pode usar Correr, Desengajar ou Esconder-se como ação bônus "
                    "em cada um dos seus turnos."
                ),
            },
            {
                "titulo": "Arquétipo de Ladino",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Escolhe um Arquétipo de Ladino que concede características "
                    "nos níveis 3, 9, 13 e 17 (ex.: Ladrão, Assassino ou "
                    "Trapaceiro Arcano)."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Aumenta um valor de atributo em 2 ou dois em 1 (máx. 20), "
                    "ou adquire um talento (repete-se nos níveis 8, 10, 12, 16 "
                    "e 19)."
                ),
            },
            {
                "titulo": "Esquiva Sobrenatural",
                "nivel_obtido": "Nível 5",
                "descricao": (
                    "Quando um atacante que você possa ver o atingir com ataque, "
                    "pode usar sua reação para reduzir à metade o dano do ataque "
                    "contra você."
                ),
            },
            {
                "titulo": "Evasão",
                "nivel_obtido": "Nível 7",
                "descricao": (
                    "Em salvaguarda de Destreza para reduzir dano à metade, não "
                    "sofre dano em sucesso e sofre apenas metade em falha."
                ),
            },
            {
                "titulo": "Talento Confiável",
                "nivel_obtido": "Nível 11",
                "descricao": (
                    "Sempre que fizer teste de atributo que permita adicionar seu "
                    "bônus de proficiência, qualquer resultado 9 ou menor no d20 "
                    "é tratado como 10."
                ),
            },
            {
                "titulo": "Sentido Cego",
                "nivel_obtido": "Nível 14",
                "descricao": (
                    "Se puder ouvir, está ciente da localização de qualquer "
                    "criatura oculta ou invisível a até 3 metros de você."
                ),
            },
            {
                "titulo": "Mente Escorregadia",
                "nivel_obtido": "Nível 15",
                "descricao": (
                    "Ganhar proficiência em salvaguardas de Sabedoria."
                ),
            },
            {
                "titulo": "Elusivo",
                "nivel_obtido": "Nível 18",
                "descricao": (
                    "Nenhuma jogada de ataque tem vantagem contra você enquanto "
                    "você não estiver incapacitado."
                ),
            },
            {
                "titulo": "Golpe de Sorte",
                "nivel_obtido": "Nível 20",
                "descricao": (
                    "1x por descanso curto ou longo, pode transformar um ataque "
                    "que errou em acerto, ou tratar um teste de atributo falho "
                    "como um 20 no d20."
                ),
            },
        ],
        "subclasses": [
            (
                "Ladrão",
                "Ágil escalador, arrombador e especialista em usar itens mágicos.",
                [
                    ("Mãos Rápidas", "Nível 3", "Usa Ação Ardilosa para fazer teste de Destreza com ferramentas de ladrão para abrir fechaduras/desarmar armadilhas, usar ação Usar Objeto ou Prestidigitação."),
                    ("Trabalho de Pernas", "Nível 3", "Escalar não custa movimento adicional e a distância de salto aumenta."),
                    ("Andarilho Supremo", "Nível 9", "Tem vantagem em testes de Destreza (Furtividade) se mover metade do deslocamento ou menos no turno."),
                    ("Usar Objeto Mágico", "Nível 13", "Ignora todos os requisitos de classe, raça e nível para usar ou sintonizar itens mágicos."),
                    ("Reflexos do Ladrão", "Nível 17", "Realiza dois turnos durante a primeira rodada de todo combate (segundo turno na iniciativa - 10)."),
                ],
            ),
            (
                "Assassino",
                "Especialista em emboscadas, infiltração, disfarces e dano crítico contra alvos surpresos.",
                [
                    ("Proficiências Bônus", "Nível 3", "Ganhar proficiência com kit de disfarce e kit de veneno."),
                    ("Assassinar", "Nível 3", "Vantagem em jogadas de ataque contra criaturas que ainda não tenham agido no combate; qualquer acerto contra criatura surpresa é crítico."),
                    ("Infiltração", "Nível 9", "Cria identidades falsas e disfarces convincentes de forma metódica."),
                    ("Impostor", "Nível 13", "Imita perfeitamente o discurso, escrita e comportamento de outra pessoa após estudá-la."),
                    ("Morte Instantânea", "Nível 17", "Criatura surpresa atingida por ataque deve fazer salvaguarda de Constituição ou sofre o dobro do dano do ataque."),
                ],
            ),
            (
                "Trapaceiro Arcano",
                "Combina furtividade com magia arcana de ilusão e encantamento (Inteligência).",
                [
                    ("Conjuração", "Nível 3", "Conjura magias da lista do Mago (predominantemente Ilusão e Encantamento) usando Inteligência."),
                    ("Mão Mágica do Trapaceiro", "Nível 3", "Mão Mágica conjurada é invisível e pode guardar/pegar itens ou usar ferramentas de ladrão à distância."),
                    ("Emboscada Mágica", "Nível 9", "Se estiver oculto quando conjurar magia, o alvo tem desvantagem na primeira salvaguarda contra ela no turno."),
                    ("Truque Versátil", "Nível 13", "Usa Ação Ardilosa para direcionar a Mão Mágica a distrair criatura, ganhando vantagem contra ela no turno."),
                    ("Ladrão de Magias", "Nível 17", "Usa reação para tentar roubar o conhecimento de magia de 1º a 4º círculo lançada por criatura adjacente."),
                ],
            ),
        ],
    },
    {
        "nome": "Mago",
        "descricao": (
            "Estudioso da magia arcana baseado em Inteligência, com grimório, "
            "Recuperação Arcana, rituais e Tradições Arcanas."
        ),
        "dado_vida": "d6",
        "salvaguardas_padrao": "INT,SAB",
        "caracteristicas": [
            {
                "titulo": "Conjuração",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Mantém grimório e prepara magias de Mago (Inteligência) "
                    "diariamente; pode conjurar magias de ritual do grimório "
                    "mesmo sem prepará-las."
                ),
            },
            {
                "titulo": "Recuperação Arcana",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "1x por dia ao concluir descanso curto, recupera espaços de "
                    "magia gastos cuja soma dos círculos seja até metade do nível "
                    "de Mago (arredondado para cima; nenhum de 6º círculo ou "
                    "superior)."
                ),
            },
            {
                "titulo": "Tradição Arcana",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Escolhe uma Tradição Arcana que concede características nos "
                    "níveis 2, 6, 10 e 14 (ex.: Escola de Abjuração, Escola de "
                    "Adivinhação ou Escola de Evocação)."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Aumenta um valor de atributo em 2 ou dois em 1 (máx. 20), "
                    "ou adquire um talento (repete-se nos níveis 8, 12, 16 e 19)."
                ),
            },
            {
                "titulo": "Maestria em Magias",
                "nivel_obtido": "Nível 18",
                "descricao": (
                    "Escolhe 1 magia de Mago de 1º círculo e 1 de 2º círculo que "
                    "conheça para conjurar à vontade no menor círculo sem gastar "
                    "espaços de magia."
                ),
            },
            {
                "titulo": "Assinatura de Magia",
                "nivel_obtido": "Nível 20",
                "descricao": (
                    "Escolhe 2 magias de Mago de 3º círculo sempre preparadas "
                    "que pode conjurar 1x cada sem gastar espaço por descanso "
                    "curto ou longo."
                ),
            },
        ],
        "subclasses": [
            (
                "Escola de Abjuração",
                "Especializa-se em magia protetora, banimento e dissipação.",
                [
                    ("Especialização em Abjuração", "Nível 2", "Custo em ouro e tempo para copiar magias de Abjuração no grimório é reduzido pela metade."),
                    ("Proteção Arcana", "Nível 2", "Cria escudo arcano com PV iguais a 2x nível de Mago + mod. Inteligência que absorve dano antes dos seus PV."),
                    ("Abjuração Projetada", "Nível 6", "Quando criatura a até 9m sofrer dano, usa reação para que sua Proteção Arcana absorva o dano."),
                    ("Magia Resistente", "Nível 10", "Vantagem em salvaguardas contra magias e resistência a dano de magias."),
                    ("Banimento Aprimorado", "Nível 14", "Ao conjurar magia de Abjuração que exija teste de conjuração (como Dissipar Magia ou Contra-Magia), soma bônus de proficiência."),
                ],
            ),
            (
                "Escola de Adivinhação",
                "Estuda presságios e manipula resultados de dados com Portento.",
                [
                    ("Especialização em Adivinhação", "Nível 2", "Custo em ouro e tempo para copiar magias de Adivinhação no grimório é reduzido pela metade."),
                    ("Presságio", "Nível 2", "Após descanso longo, rola 2 d20s (3 no 14º nível) e anota os resultados para substituir qualquer ataque, teste de atributo ou salvaguarda visível."),
                    ("Adivinho Experiente", "Nível 6", "Conjurar magia de Adivinhação de 2º círculo ou superior com espaço de magia recupera 1 espaço gasto de círculo inferior ao da magia (até 5º)."),
                    ("Terceiro Olho Maior", "Nível 10", "Usa ação para ganhar visão no escuro, visão às cegas, compreensão de idiomas ou visão verdadeira (1x/descanso curto ou longo)."),
                ],
            ),
            (
                "Escola de Evocação",
                "Domina energia elemental e explosiva poupando aliados e maximizando dano.",
                [
                    ("Especialização em Evocação", "Nível 2", "Custo em ouro e tempo para copiar magias de Evocação no grimório é reduzido pela metade."),
                    ("Esculpir Magias", "Nível 2", "Ao conjurar magia de Evocação que afete criaturas que você possa ver, escolhe um número de criaturas igual a 1 + círculo da magia para passarem automaticamente e não sofrerem dano."),
                    ("Truques Potentes", "Nível 6", "Alvos que passarem na salvaguarda contra seus truques sofrem metade do dano (sem outros efeitos)."),
                    ("Evocação Empoderada", "Nível 10", "Adiciona modificador de Inteligência a uma jogada de dano de magia de Evocação de Mago."),
                    ("Sobrecarregar", "Nível 14", "Ao conjurar magia de Mago de 1º a 5º círculo que cause dano, pode causar dano máximo em vez de rolar os dados (sofre dano psíquico crescente se repetir)."),
                ],
            ),
        ],
    },
    {
        "nome": "Monge",
        "descricao": (
            "Artista marcial disciplinado baseado em Destreza e Sabedoria que "
            "canaliza Ki para golpes rápidos, mobilidade e defesas."
        ),
        "dado_vida": "d8",
        "salvaguardas_padrao": "FOR,DES",
        "caracteristicas": [
            {
                "titulo": "Defesa sem Armadura",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Enquanto não vestir armadura e não empunhar escudo, sua CA "
                    "é 10 + mod. Destreza + mod. Sabedoria."
                ),
            },
            {
                "titulo": "Artes Marciais",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Com ataques desarmados e armas de monge (sem armadura ou "
                    "escudo): pode usar Destreza em vez de Força para ataque e "
                    "dano, usa dado de Artes Marciais (d4 inicial; d6 no 5º, d8 "
                    "no 11º, d10 no 17º) e faz 1 ataque desarmado como ação "
                    "bônus após usar ação Atacar."
                ),
            },
            {
                "titulo": "Ki",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Possui pontos de Ki iguais ao nível de Monge (recuperam em "
                    "descanso curto ou longo) para Rajada de Golpes, Defesa "
                    "Paciente e Passo do Vento."
                ),
            },
            {
                "titulo": "Movimento sem Armadura",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Deslocamento aumenta sem armadura/escudo (+3m no 2º nível; "
                    "cresce ao longo dos níveis; permite mover-se sobre "
                    "superfícies verticais e líquidos no 9º nível)."
                ),
            },
            {
                "titulo": "Tradição Monástica",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Escolhe uma Tradição Monástica que concede características "
                    "nos níveis 3, 6, 11 e 17 (ex.: Caminho da Mão Aberta, "
                    "Caminho das Sombras ou Caminho dos Quatro Elementos)."
                ),
            },
            {
                "titulo": "Defletir Projéteis",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Usa reação para reduzir dano de ataque à distância que o "
                    "atinja em 1d10 + mod. Destreza + nível de Monge; se "
                    "reduzir a 0, pode gastar 1 Ki para arremessar de volta."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Aumenta um valor de atributo em 2 ou dois em 1 (máx. 20), "
                    "ou adquire um talento (repete-se nos níveis 8, 12, 16 e 19)."
                ),
            },
            {
                "titulo": "Queda Lenta",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Usa reação quando cai para reduzir o dano de queda em 5x o "
                    "seu nível de Monge."
                ),
            },
            {
                "titulo": "Ataque Extra",
                "nivel_obtido": "Nível 5",
                "descricao": (
                    "Pode atacar duas vezes na ação Atacar no seu turno."
                ),
            },
            {
                "titulo": "Golpe Atordoante",
                "nivel_obtido": "Nível 5",
                "descricao": (
                    "Ao acertar ataque corpo a corpo com arma, pode gastar 1 Ki "
                    "para impor salvaguarda de Constituição ou deixar o alvo "
                    "atordoado até o fim do seu próximo turno."
                ),
            },
            {
                "titulo": "Golpes de Ki",
                "nivel_obtido": "Nível 6",
                "descricao": (
                    "Seus ataques desarmados contam como mágicos para superar "
                    "resistências e imunidades a dano não mágico."
                ),
            },
            {
                "titulo": "Evasão",
                "nivel_obtido": "Nível 7",
                "descricao": (
                    "Em salvaguarda de Destreza para metade do dano, não sofre dano "
                    "em sucesso e sofre apenas metade em falha."
                ),
            },
            {
                "titulo": "Quietude da Mente",
                "nivel_obtido": "Nível 7",
                "descricao": (
                    "Usa ação para encerrar um efeito sobre você que o deixe "
                    "encantado ou amedrontado."
                ),
            },
            {
                "titulo": "Pureza do Corpo",
                "nivel_obtido": "Nível 10",
                "descricao": (
                    "Imune a doenças e a venenos."
                ),
            },
            {
                "titulo": "Língua do Sol e da Lua",
                "nivel_obtido": "Nível 13",
                "descricao": (
                    "Compreende todos os idiomas falados, e qualquer criatura "
                    "com idioma entende o que você fala."
                ),
            },
            {
                "titulo": "Alma de Diamante",
                "nivel_obtido": "Nível 14",
                "descricao": (
                    "Proficiência em todas as salvaguardas e pode gastar 1 Ki "
                    "para repetir salvaguarda falha."
                ),
            },
            {
                "titulo": "Corpo Vazio",
                "nivel_obtido": "Nível 18",
                "descricao": (
                    "Gasta 4 Ki para ficar invisível e ganhar resistência a "
                    "todos os danos, exceto energético, por 1 minuto (ou "
                    "conjurar Projeção Astral por 8 Ki)."
                ),
            },
            {
                "titulo": "Corpo Perfeito",
                "nivel_obtido": "Nível 20",
                "descricao": (
                    "Ao rolar iniciativa sem pontos de Ki restantes, recupera "
                    "4 pontos de Ki."
                ),
            },
        ],
        "subclasses": [
            (
                "Caminho da Mão Aberta",
                "Mestre definitivo das técnicas de combate desarmado.",
                [
                    ("Técnica da Mão Aberta", "Nível 3", "Golpes de Rajada de Golpes podem derrubar (Força), empurrar até 4,5m (Força) ou impedir reações até o fim do próximo turno."),
                    ("Integridade Corporal", "Nível 6", "Usa ação para recuperar PV iguais a 3x o nível de Monge (1x/descanso longo)."),
                    ("Tranquilidade", "Nível 11", "Ao concluir descanso longo, ganha o efeito da magia Santuário até concluir outro descanso longo."),
                    ("Palma Vibratória", "Nível 17", "Gasta 3 Ki ao acertar ataque desarmado para impor vibrações letais; em ação posterior pode gastar 3 Ki para causar 10d10 de dano necrótico (ou metade em sucesso)."),
                ],
            ),
            (
                "Caminho das Sombras",
                "Usa sombras, furtividade, teleporte e escuridão.",
                [
                    ("Artes das Sombras", "Nível 3", "Gasta 2 Ki para conjurar Escuridão, Passos sem Rastro, Visão no Escuro ou Silêncio; aprende o truque Prestidigitação."),
                    ("Passo das Sombras", "Nível 6", "Quando em penumbra ou escuridão, usa ação bônus para teleportar-se até 18m para outro espaço com penumbra/escuridão, ganhando vantagem no primeiro ataque corpo a corpo até o fim do turno."),
                    ("Manto das Sombras", "Nível 11", "Em penumbra/escuridão, usa ação para se tornar invisível até atacar, conjurar magia ou entrar em luz plena/penumbra."),
                    ("Assassino das Sombras", "Nível 17", "Usa reação quando criatura a até 1,5m for atingida por ataque seu para fazer um ataque corpo a corpo extra contra ela."),
                ],
            ),
        ],
    },
    {
        "nome": "Paladino",
        "descricao": (
            "Guerreiro sagrado baseado em Força e Carisma, com Sentido Divino, "
            "Cura pelas Mãos, Destruição Divina, Aura de Proteção e Juramentos."
        ),
        "dado_vida": "d10",
        "salvaguardas_padrao": "SAB,CAR",
        "caracteristicas": [
            {
                "titulo": "Sentido Divino",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Usa ação para perceber a localização de celestiais, corruptores "
                    "e mortos-vivos a até 18m (1 + mod. Carisma usos por "
                    "descanso longo)."
                ),
            },
            {
                "titulo": "Cura pelas Mãos",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Reserva de cura igual a 5x o nível de Paladino (recupera em "
                    "descanso longo) usada com ação para restaurar PV ou gastar "
                    "5 PV da reserva para curar uma doença ou veneno."
                ),
            },
            {
                "titulo": "Estilo de Luta",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Adota estilo de combate: Defesa, Duelismo, Grande Arma ou "
                    "Proteção."
                ),
            },
            {
                "titulo": "Conjuração",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Prepara magias de Paladino (Carisma) diariamente usando "
                    "símbolo sagrado como foco."
                ),
            },
            {
                "titulo": "Destruição Divina",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Ao acertar ataque corpo a corpo com arma, pode gastar "
                    "espaço de magia para causar +2d8 de dano radiante (mais 1d8 "
                    "por círculo acima do 1º, e +1d8 contra mortos-vivos ou "
                    "corruptores; máx. 5d8)."
                ),
            },
            {
                "titulo": "Saúde Divina",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Você é imune a doenças."
                ),
            },
            {
                "titulo": "Juramento Sagrado",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Escolhe um Juramento Sagrado que concede magias de juramento "
                    "e características nos níveis 3, 7, 15 e 20 (ex.: Juramento "
                    "da Devoção, Juramento dos Anciões ou Juramento da Vingança)."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Aumenta um valor de atributo em 2 ou dois em 1 (máx. 20), "
                    "ou adquire um talento (repete-se nos níveis 8, 12, 16 e 19)."
                ),
            },
            {
                "titulo": "Ataque Extra",
                "nivel_obtido": "Nível 5",
                "descricao": (
                    "Pode atacar duas vezes na ação Atacar no seu turno."
                ),
            },
            {
                "titulo": "Aura de Proteção",
                "nivel_obtido": "Nível 6",
                "descricao": (
                    "Você e criaturas amigáveis a até 3m (9m no 18º nível) "
                    "somam seu modificador de Carisma (mín. +1) a todas as "
                    "salvaguardas enquanto você estiver consciente."
                ),
            },
            {
                "titulo": "Aura de Coragem",
                "nivel_obtido": "Nível 10",
                "descricao": (
                    "Você e criaturas amigáveis a até 3m (9m no 18º nível) não "
                    "podem ficar amedrontados enquanto você estiver consciente."
                ),
            },
            {
                "titulo": "Destruição Divina Aprimorada",
                "nivel_obtido": "Nível 11",
                "descricao": (
                    "Sempre que acertar uma criatura com ataque corpo a corpo com "
                    "arma, a arma causa +1d8 de dano radiante extra."
                ),
            },
            {
                "titulo": "Toque Purificador",
                "nivel_obtido": "Nível 14",
                "descricao": (
                    "Usa ação para encerrar uma magia sobre você ou criatura "
                    "voluntária tocada (usos = mod. Carisma, mín. 1; recupera em "
                    "descanso longo)."
                ),
            },
        ],
        "subclasses": [
            (
                "Juramento da Devoção",
                "Segue ideais de honestidade, coragem, compaixão e dever sagrado.",
                [
                    ("Magias de Juramento", "Nível 3", "Mantém magias como Proteção contra o Mal e o Bem, Zona da Verdade, Dissipar Magia e Guardião da Fé sempre preparadas."),
                    ("Canalizar Divindade: Arma Sagrada", "Nível 3", "Usa ação para imbuir arma empunhada com energia positiva por 1 minuto: soma mod. Carisma (mín. +1) às jogadas de ataque, emite luz brilhante em 6m e dano conta como mágico."),
                    ("Canalizar Divindade: Abjurar o Profano", "Nível 3", "Usa ação para apresentar símbolo sagrado e tentar afastar corruptores ou mortos-vivos a até 9m."),
                    ("Aura de Devoção", "Nível 7", "Você e criaturas amigáveis a até 3m (9m no 18º nível) não podem ser enfeitiçados enquanto você estiver consciente."),
                    ("Pureza do Espírito", "Nível 15", "Sempre tem o efeito da magia Proteção contra o Mal e o Bem ativo."),
                    ("Avatar Sagrado", "Nível 20", "Usa ação para assumir forma sagrada por 1 hora (1x/descanso longo): emite luz brilhante em 9m e penumbra mais 9m, e tem vantagem em salvaguardas contra magias de corruptores e mortos-vivos."),
                ],
            ),
            (
                "Juramento dos Anciões",
                "Preserva a luz, a vida e a natureza contra a escuridão e a corrupção.",
                [
                    ("Magias de Juramento", "Nível 3", "Mantém magias como Enfeitiçar Pessoa, Passo Nebuloso, Constrição e Muralha de Espinhos sempre preparadas."),
                    ("Canalizar Divindade: Ira da Natureza", "Nível 3", "Usa ação para invocar vinhas espectrais que prendem criatura a até 3m (salvaguarda de Força ou Destreza)."),
                    ("Canalizar Divindade: Afarar os Ímpios", "Nível 3", "Usa ação para afastar fadas ou corruptores a até 9m."),
                    ("Aura de Proteção contra Magia", "Nível 7", "Você e criaturas amigáveis a até 3m (9m no 18º nível) têm resistência a dano de magias."),
                    ("Sentinela Imortal", "Nível 15", "Quando cair a 0 PV sem morrer na hora, pode ficar com 1 PV (1x/descanso longo)."),
                    ("Ancião Supremo", "Nível 20", "Usa ação para assumir forma de guardião antigo por 1 minuto (1x/descanso longo): recupera 10 PV no início de cada turno, magias de Paladino de 1 ação custam ação bônus e inimigos na aura têm desvantagem contra elas."),
                ],
            ),
            (
                "Juramento da Vingança",
                "Juramento solene de punir grandes males e perseguir inimigos implacáveis.",
                [
                    ("Magias de Juramento", "Nível 3", "Mantém magias como Perdição, Imobilizar Pessoa, Passo Nebuloso e Banimento sempre preparadas."),
                    ("Canalizar Divindade: Voto de Inimizade", "Nível 3", "Usa ação bônus para ganhar vantagem em jogadas de ataque contra criatura a até 3m por 1 minuto ou até ela cair a 0 PV."),
                    ("Canalizar Divindade: Abjurar o Inimigo", "Nível 3", "Usa ação para assustar/afastar corruptor, morto-vivo ou criatura escolhida a até 18m."),
                    ("Vingador Implacável", "Nível 7", "Quando acertar criatura com ataque de oportunidade, pode mover-se até metade do deslocamento imediatamente após o ataque sem provocar ataques de oportunidade."),
                    ("Alma da Vingança", "Nível 15", "Quando alvo do seu Voto de Inimizade a até 3m fizer ataque, pode usar reação para fazer ataque corpo a corpo com arma contra ele."),
                    ("Anjo da Vingança", "Nível 20", "Usa ação para assumir forma angelical por 1 hora (1x/descanso longo): ganha asas e deslocamento de voo de 18m e emana aura ameaçadora em 9m."),
                ],
            ),
        ],
    },
    {
        "nome": "Patrulheiro",
        "descricao": (
            "Explorador e combatente das fronteiras selvagens baseado em Destreza "
            "e Sabedoria, com Inimigo Favorito, Explorador Natural e magias."
        ),
        "dado_vida": "d10",
        "salvaguardas_padrao": "FOR,DES",
        "caracteristicas": [
            {
                "titulo": "Inimigo Favorito",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Escolhe tipo de criatura (como feras, mortos-vivos, "
                    "monstruosidades ou humanoides) com vantagem em testes de "
                    "Sobrevivência para rastreá-la e de Inteligência para "
                    "recordar informações sobre ela (amplia-se nos níveis 6 e "
                    "14)."
                ),
            },
            {
                "titulo": "Explorador Natural",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Escolhe terreno favorito (floresta, montanha, pântano, "
                    "deserto, etc.) obtendo benefícios de viagem, navegação, "
                    "forrageamento e furtividade (amplia-se nos níveis 6 e 10)."
                ),
            },
            {
                "titulo": "Estilo de Luta",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Adota estilo de combate: Arquearia, Defesa, Duelismo ou "
                    "Combate com Duas Armas."
                ),
            },
            {
                "titulo": "Conjuração",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Conjura magias conhecidas de Patrulheiro usando Sabedoria."
                ),
            },
            {
                "titulo": "Arquétipo de Patrulheiro",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Escolhe um Arquétipo de Patrulheiro que concede "
                    "características nos níveis 3, 7, 11 e 15 (ex.: Caçador "
                    "ou Mestre das Bestas)."
                ),
            },
            {
                "titulo": "Consciência Primitiva",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Usa ação e gasta espaço de magia de Patrulheiro para "
                    "sentir a presença de aberrações, celestiais, dragões, "
                    "elementais, fadas e corruptores a até 1,5km (ou até 9km em "
                    "terreno favorito) por 1 minuto por círculo do espaço."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Aumenta um valor de atributo em 2 ou dois em 1 (máx. 20), "
                    "ou adquire um talento (repete-se nos níveis 8, 12, 16 e 19)."
                ),
            },
            {
                "titulo": "Ataque Extra",
                "nivel_obtido": "Nível 5",
                "descricao": (
                    "Pode atacar duas vezes na ação Atacar no seu turno."
                ),
            },
            {
                "titulo": "Passos sem Rastro",
                "nivel_obtido": "Nível 8",
                "descricao": (
                    "Mover-se por terreno difícil não mágico não custa "
                    "movimento adicional; pode passar por plantas não mágicas "
                    "sem sofrer dano ou impedimento e tem vantagem em "
                    "salvaguardas contra plantas mágicas."
                ),
            },
            {
                "titulo": "Esconder-se à Plena Vista",
                "nivel_obtido": "Nível 14",
                "descricao": (
                    "Usa ação para camuflar-se com lama, folhagem ou sombras, "
                    "ganhando +10 em testes de Destreza (Furtividade) enquanto "
                    "permanecer imóvel."
                ),
            },
            {
                "titulo": "Desaparecer",
                "nivel_obtido": "Nível 14",
                "descricao": (
                    "Pode usar a ação Esconder-se como ação bônus no seu turno "
                    "e não pode ser rastreado por meios não mágicos, exceto se "
                    "desejar."
                ),
            },
            {
                "titulo": "Sentidos Selvagens",
                "nivel_obtido": "Nível 18",
                "descricao": (
                    "Não sofre desvantagem em ataques contra criaturas invisíveis "
                    "que não estejam ocultas de você, e sabe sua localização se "
                    "não estiver cego/surdo."
                ),
            },
            {
                "titulo": "Matador de Inimigos",
                "nivel_obtido": "Nível 20",
                "descricao": (
                    "1x por turno, pode adicionar modificador de Sabedoria à "
                    "jogada de ataque ou de dano contra um de seus Inimigos "
                    "Favoritos."
                ),
            },
        ],
        "subclasses": [
            (
                "Caçador",
                "Adapta táticas de caça contra alvos únicos ou grandes grupos.",
                [
                    ("Presa do Caçador", "Nível 3", "Escolhe entre Assassino de Colossos (+1d8 de dano se alvo estiver abaixo do máximo de PV, 1x/turno), Assaltante de Hordas (ataque extra contra outra criatura a até 1,5m) ou Quebra-Colosso."),
                    ("Defesa Tática", "Nível 7", "Escolhe entre Escapar da Horda (desvantagem em ataques de oportunidade contra você), Multiataque Defensivo (+4 de CA contra ataques subsequentes da mesma criatura no turno) ou Vontade de Aço."),
                    ("Multiataque", "Nível 11", "Escolhe entre Saraivada (ataque à distância contra qualquer número de criaturas em área) ou Ataque Giratório (ataque corpo a corpo contra criaturas a até 1,5m)."),
                    ("Defesa Superior do Caçador", "Nível 15", "Escolhe entre Evasão Misteriosa, Esquiva Sobrenatural ou Vontade de Aço Aprimorada."),
                ],
            ),
            (
                "Mestre das Bestas",
                "Combate ao lado de uma besta companheira leal.",
                [
                    ("Companheiro do Patrulheiro", "Nível 3", "Ganhar companheiro besta de tamanho Médio ou menor, ND 1/4 ou inferior; age no seu turno seguindo seus comandos."),
                    ("Treinamento Excepcional", "Nível 7", "Em turnos em que não comandar ataque da besta, pode usar ação bônus para comandá-la a Disparar, Desengajar ou Ajudar; ataques da besta contam como mágicos."),
                    ("Fúria Bestial", "Nível 11", "Se você usar ação Atacar, sua besta pode fazer dois ataques (ou realizar uma ação)."),
                    ("Compartilhar Feitiços", "Nível 15", "Ao conjurar magia em si mesmo, também pode afetar sua besta companheira se ela estiver a até 9m de você."),
                ],
            ),
        ],
    },
]


class Command(BaseCommand):
    help = "Popula as 12 classes do D&D 5e (2014) e suas subclasses no catálogo."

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

        total_feats = 0
        total_subclasses = 0

        for classe_data in CLASSES_5E_2014:
            classe, _ = ClasseModelo.objects.update_or_create(
                nome=classe_data["nome"],
                defaults={
                    "descricao": classe_data["descricao"],
                    "dado_vida": classe_data["dado_vida"],
                    "salvaguardas_padrao": classe_data["salvaguardas_padrao"],
                    "criado_por": criador,
                },
            )

            classe.caracteristicas.all().delete()
            for feat in classe_data["caracteristicas"]:
                CaracteristicaClasseModelo.objects.create(
                    classe=classe,
                    titulo=feat["titulo"],
                    nivel_obtido=feat["nivel_obtido"],
                    descricao=feat["descricao"],
                )
                total_feats += 1

            for nome_sub, desc_sub, feats_sub in classe_data["subclasses"]:
                subclasse, _ = SubclasseModelo.objects.update_or_create(
                    classe=classe,
                    nome=nome_sub,
                    defaults={
                        "descricao": desc_sub,
                        "criado_por": criador,
                    },
                )
                subclasse.caracteristicas.all().delete()
                for titulo_s, nivel_s, desc_s in feats_sub:
                    CaracteristicaSubclasseModelo.objects.create(
                        subclasse=subclasse,
                        titulo=titulo_s,
                        nivel_obtido=nivel_s,
                        descricao=desc_s,
                    )
                total_subclasses += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"{len(CLASSES_5E_2014)} classes do D&D 5e (2014) populadas com "
                f"{total_feats} características de classe e {total_subclasses} subclasses."
            )
        )