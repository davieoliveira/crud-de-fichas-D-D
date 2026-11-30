from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from fichas.models import (
    CaracteristicaClasseModelo,
    CaracteristicaSubclasseModelo,
    ClasseModelo,
    SubclasseModelo,
)


CLASSES_55 = [
    {
        "nome": "Bárbaro 5.5",
        "descricao": (
            "Combatente feroz impulsionado por forças primitivas do multiverso, "
            "que canaliza Fúria, Defesa sem Armadura, Maestria em Arma e Golpe Brutal."
        ),
        "dado_vida": "d12",
        "salvaguardas_padrao": "FOR,CON",
        "caracteristicas": [
            {
                "titulo": "Fúria",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Como Ação Bônus (sem armadura Pesada), entra em Fúria com "
                    "Resistência a dano Contundente, Cortante e Perfurante, bônus de "
                    "Dano da Fúria em ataques com Força e Vantagem em testes e "
                    "salvaguardas de Força. Não permite Concentração nem conjurar "
                    "magias. Dura até o fim do próximo turno (estendida por ataque, "
                    "salvaguarda ou Ação Bônus; até 10 min)."
                ),
            },
            {
                "titulo": "Defesa sem Armadura",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Sem armadura, a CA base é 10 + mod. Destreza + mod. Constituição "
                    "(compatível com Escudo)."
                ),
            },
            {
                "titulo": "Maestria em Arma",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Usa propriedades de maestria com 2 tipos de armas Corpo a Corpo "
                    "Simples ou Marciais (pode trocar 1 por Descanso Longo; aumenta "
                    "para 3 no 4º nível e 4 no 10º)."
                ),
            },
            {
                "titulo": "Ataque Imprudente",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "No primeiro ataque do turno, ganha Vantagem em ataques usando "
                    "Força até o início do próximo turno, mas ataques contra você "
                    "também têm Vantagem."
                ),
            },
            {
                "titulo": "Sentido de Perigo",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Vantagem em salvaguardas de Destreza, exceto se Incapacitado."
                ),
            },
            {
                "titulo": "Conhecimento Primordial",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Ganha proficiência em mais 1 perícia da lista do Bárbaro. "
                    "Enquanto em Fúria, pode fazer testes de Acrobacia, Furtividade, "
                    "Intimidação, Percepção ou Sobrevivência usando Força."
                ),
            },
            {
                "titulo": "Subclasse de Bárbaro",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Escolhe entre Trilha da Árvore do Mundo, Trilha do Berserker, "
                    "Trilha do Coração Selvagem ou Trilha do Fanático."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Adquire Aumento no Valor de Atributo ou outro talento elegível "
                    "(repete-se nos níveis 8, 12 e 16)."
                ),
            },
            {
                "titulo": "Ataque Extra",
                "nivel_obtido": "Nível 5",
                "descricao": "Ataca duas vezes ao executar a ação Atacar no seu turno.",
            },
            {
                "titulo": "Movimento Rápido",
                "nivel_obtido": "Nível 5",
                "descricao": (
                    "Deslocamento aumenta em 3m enquanto não usar Armadura Pesada."
                ),
            },
            {
                "titulo": "Bote Instintivo",
                "nivel_obtido": "Nível 7",
                "descricao": (
                    "Ao usar Ação Bônus para entrar em Fúria, pode mover-se até "
                    "metade do Deslocamento."
                ),
            },
            {
                "titulo": "Instintos Primitivos",
                "nivel_obtido": "Nível 7",
                "descricao": "Vantagem nas jogadas de Iniciativa.",
            },
            {
                "titulo": "Golpe Brutal",
                "nivel_obtido": "Nível 9",
                "descricao": (
                    "Ao usar Ataque Imprudente, pode abrir mão da Vantagem em um "
                    "ataque com Força para causar +1d10 de dano e aplicar Golpe "
                    "Debilitador ou Golpe Poderoso (ganha novas opções no 13º nível "
                    "e sobe para 2d10 + 2 efeitos no 17º)."
                ),
            },
            {
                "titulo": "Fúria Implacável",
                "nivel_obtido": "Nível 11",
                "descricao": (
                    "Se cair a 0 PV em Fúria sem morrer na hora, salvaguarda de "
                    "Constituição CD 10 mantém você com 2x seu nível de Bárbaro em "
                    "PV (CD sobe +5 a cada uso após o primeiro; reseta em Descanso "
                    "Curto ou Longo)."
                ),
            },
            {
                "titulo": "Fúria Persistente",
                "nivel_obtido": "Nível 15",
                "descricao": (
                    "Ao rolar Iniciativa, recupera todos os usos gastos de Fúria "
                    "(1x por Descanso Longo). Fúria dura 10 minutos sem precisar "
                    "estender por turno, encerrando apenas se Inconsciente ou com "
                    "Armadura Pesada."
                ),
            },
            {
                "titulo": "Força Indomável",
                "nivel_obtido": "Nível 18",
                "descricao": (
                    "Se o total de um teste ou salvaguarda de Força for menor que "
                    "seu valor de Força, usa o valor de Força no lugar."
                ),
            },
            {
                "titulo": "Dádiva Épica",
                "nivel_obtido": "Nível 19",
                "descricao": "Adquire um talento de Dádiva Épica ou outro elegível.",
            },
            {
                "titulo": "Campeão Primitivo",
                "nivel_obtido": "Nível 20",
                "descricao": (
                    "Força e Constituição aumentam em 4, até o máximo de 25."
                ),
            },
        ],
        "subclasses": [
            (
                "Trilha da Árvore do Mundo",
                "Conecta a Fúria à árvore cósmica Yggdrasil para vitalidade, teleporte e controle de alcance.",
                [
                    ("Vitalidade da Árvore", "Nível 3", "Concede PV Temporários ao ativar Fúria e a aliados próximos no início dos seus turnos."),
                    ("Ramos da Árvore", "Nível 6", "Usa Reação para puxar/teleportar criatura a até 9m para perto de você e reduzir seu deslocamento a 0."),
                    ("Raízes Devastadoras", "Nível 10", "+3m de alcance em armas Pesadas ou Versáteis no seu turno e aplica Derrubar ou Empurrar extra."),
                    ("Percorrer a Árvore", "Nível 14", "Teleporta até 18m com Ação Bônus em Fúria (ou até 45m levando até 6 aliados 1x por Fúria)."),
                ],
            ),
            (
                "Trilha do Berserker",
                "Canaliza a Fúria em frenesi ofensivo, imunidade mental e retaliação.",
                [
                    ("Frenesi", "Nível 3", "Com Ataque Imprudente em Fúria, adiciona dados d6 iguais ao Dano da Fúria no primeiro ataque de Força do turno."),
                    ("Fúria Irracional", "Nível 6", "Imune a Amedrontado e Enfeitiçado enquanto em Fúria."),
                    ("Retaliação", "Nível 10", "Com Reação, ataca corpo a corpo criatura a até 1,5m que causar dano a você."),
                    ("Presença Intimidante", "Nível 14", "Ação Bônus impõe salvaguarda de Sabedoria em 9m ou condição Amedrontado por 1 min."),
                ],
            ),
            (
                "Trilha do Coração Selvagem",
                "Une-se aos instintos animais com rituais da natureza e bençãos de fera.",
                [
                    ("Arauto da Fauna", "Nível 3", "Conjura Falar com Animais e Sentido Feral como Rituais (Sabedoria)."),
                    ("Fúria dos Selvagens", "Nível 3", "Ao ativar Fúria, escolhe Águia, Lobo ou Urso com efeitos táticos/defensivos."),
                    ("Aspecto dos Selvagens", "Nível 6", "Escolhe Coruja (Visão no Escuro), Pantera (Escalada) ou Salmão (Natação)."),
                    ("Arauto da Natureza", "Nível 10", "Conjura Comunhão com a Natureza como Ritual (Sabedoria)."),
                    ("Poder dos Selvagens", "Nível 14", "Ao ativar Fúria, escolhe Carneiro, Falcão ou Leão."),
                ],
            ),
            (
                "Trilha do Fanático",
                "Experimenta a Fúria como êxtase divino com cura, dano radiante/necrótico e ressurgimento.",
                [
                    ("Campeão dos Deuses", "Nível 3", "Reserva de d12s para curar com Ação Bônus (cresce nos níveis 6, 12 e 17)."),
                    ("Fúria Divina", "Nível 3", "Primeiro golpe do turno em Fúria causa +1d6 + metade do nível de Bárbaro (Necrótico ou Radiante)."),
                    ("Concentração Fanática", "Nível 6", "1x por Fúria, repete salvaguarda falha somando bônus de Dano da Fúria."),
                    ("Presença Zelosa", "Nível 10", "Ação Bônus concede Vantagem em ataques e salvaguardas a até 10 aliados em 18m."),
                    ("Fúria dos Deuses", "Nível 14", "Assume forma divina por 1 min (1x/Descanso Longo) com resistências, voo e revivificação."),
                ],
            ),
        ],
    },
    {
        "nome": "Bardo 5.5",
        "descricao": (
            "Conjurador versátil baseado em Carisma que tece magia através de música, "
            "dança e palavras, inspirando aliados e acumulando segredos mágicos."
        ),
        "dado_vida": "d8",
        "salvaguardas_padrao": "DES,CAR",
        "caracteristicas": [
            {
                "titulo": "Inspiração de Bardo",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Como Ação Bônus, concede um dado de Inspiração (d6 inicial; d8 "
                    "no 5º, d10 no 10º, d12 no 15º) a criatura a até 18m; em 1 hora, "
                    "pode ser somado a um Teste de D20 falho. Usos iguais ao mod. de "
                    "Carisma (mín. 1) por Descanso Longo."
                ),
            },
            {
                "titulo": "Conjuração",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Conjura magias de Bardo usando Carisma e Instrumento Musical "
                    "como Foco; prepara magias de 1º círculo ou superior conforme a "
                    "tabela da classe."
                ),
            },
            {
                "titulo": "Especialista",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Ganha Especialização em 2 perícias proficientes (e mais 2 no "
                    "9º nível)."
                ),
            },
            {
                "titulo": "Pau pra Toda Obra",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Adiciona metade do Bônus de Proficiência (arredondado para baixo) "
                    "a testes de atributo com perícias em que não seja proficiente."
                ),
            },
            {
                "titulo": "Subclasse de Bardo",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Escolhe entre Colégio da Bravura, Colégio da Dança, Colégio do "
                    "Conhecimento ou Colégio do Glamour."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Adquire Aumento no Valor de Atributo ou talento elegível "
                    "(repete-se nos níveis 8, 12 e 16)."
                ),
            },
            {
                "titulo": "Fonte de Inspiração",
                "nivel_obtido": "Nível 5",
                "descricao": (
                    "Recupera usos de Inspiração de Bardo em Descanso Curto ou Longo "
                    "e pode gastar espaço de magia (sem ação) para recuperar 1 uso."
                ),
            },
            {
                "titulo": "Contra-Encantamento",
                "nivel_obtido": "Nível 7",
                "descricao": (
                    "Com Reação, permite repetir com Vantagem salvaguarda contra "
                    "Amedrontado ou Encantado para si ou aliado a até 9m."
                ),
            },
            {
                "titulo": "Segredos Mágicos",
                "nivel_obtido": "Nível 10",
                "descricao": (
                    "Ao preparar/substituir magias de Bardo, pode escolher magias das "
                    "listas de Bardo, Clérigo, Druida ou Mago."
                ),
            },
            {
                "titulo": "Inspiração Superior",
                "nivel_obtido": "Nível 18",
                "descricao": (
                    "Ao rolar Iniciativa, recupera usos de Inspiração até ter pelo "
                    "menos 2."
                ),
            },
            {
                "titulo": "Dádiva Épica",
                "nivel_obtido": "Nível 19",
                "descricao": "Adquire um talento de Dádiva Épica ou outro elegível.",
            },
            {
                "titulo": "Palavras de Criação",
                "nivel_obtido": "Nível 20",
                "descricao": (
                    "Mantém Palavra de Poder: Matar e Palavra de Poder: Salvar "
                    "preparadas e pode atingir um segundo alvo a até 3m do primeiro."
                ),
            },
        ],
        "subclasses": [
            (
                "Colégio da Bravura",
                "Canta feitos heroicos aliando inspiração em combate, armas marciais e ataques mágicos.",
                [
                    ("Inspiração em Combate", "Nível 3", "Permite usar dado de Inspiração para somar à CA (Reação) ou ao dano de ataque."),
                    ("Treinamento Marcial", "Nível 3", "Proficiência com armas Marciais, armaduras Médias e Escudos; arma vira Foco."),
                    ("Ataque Extra", "Nível 6", "Dois ataques na ação Atacar, podendo trocar um por um truque de 1 ação."),
                    ("Magia de Batalha", "Nível 14", "Após conjurar magia de 1 ação, faz ataque com arma como Ação Bônus."),
                ],
            ),
            (
                "Colégio da Dança",
                "Busca harmonia cósmica por meio de agilidade, defesa sem armadura e artes marciais.",
                [
                    ("Ginga Fascinante", "Nível 3", "Sem armadura/escudo: CA 10 + Des + Car, ataques desarmados com Destreza/dado de Inspiração e golpes ágeis."),
                    ("Gingado Coordenado", "Nível 6", "Gasta Inspiração na Iniciativa para dar bônus a si e aliados em 9m."),
                    ("Movimento Inspirador", "Nível 6", "Reação move até metade do deslocamento e permite aliado em 9m mover-se também."),
                    ("Evasão Liderada", "Nível 14", "Efeito de Evasão extensível a aliados a até 1,5m."),
                ],
            ),
            (
                "Colégio do Conhecimento",
                "Coleciona saberes e segredos para interferir em testes, ampliar perícias e aprender magias.",
                [
                    ("Palavras de Interrupção", "Nível 3", "Reação subtrai dado de Inspiração de dano, teste ou ataque em até 18m."),
                    ("Proficiências Bônus", "Nível 3", "Proficiência em 3 perícias à escolha."),
                    ("Descobertas Mágicas", "Nível 6", "Aprende 2 magias de Clérigo, Druida ou Mago sempre preparadas."),
                    ("Perícia Inigualável", "Nível 14", "Soma dado de Inspiração a teste ou ataque falho (não gasta se falhar)."),
                ],
            ),
            (
                "Colégio do Glamour",
                "Entrelaça magia feérica de encanto, mobilidade e presença majestosa.",
                [
                    ("Magia Fascinante", "Nível 3", "Prepara Enfeitiçar Pessoa e Reflexos; após magia de Encantamento/Ilusão, pode impor Amedrontado/Enfeitiçado."),
                    ("Manto de Inspiração", "Nível 3", "Concede PV Temporários e movimento sem provocar Ataque de Oportunidade a aliados."),
                    ("Manto de Majestade", "Nível 6", "Prepara Comando e pode conjurá-lo com Ação Bônus sob aura majestosa."),
                    ("Majestade Inquebrável", "Nível 14", "Aura por 1 min exige salvaguarda de Carisma de quem tentar acertá-lo."),
                ],
            ),
        ],
    },
    {
        "nome": "Bruxo 5.5",
        "descricao": (
            "Ocultista fortalecido por pacto com patrono sobrenatural, combinando "
            "Magia de Pacto, Invocações Místicas e Arcana Mística."
        ),
        "dado_vida": "d8",
        "salvaguardas_padrao": "SAB,CAR",
        "caracteristicas": [
            {
                "titulo": "Invocações Místicas",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Recebe Invocações Místicas (1 no 1º nível, aumentando ao longo "
                    "dos níveis) que concedem poderes mágicos, pactos ou talentos de "
                    "Origem."
                ),
            },
            {
                "titulo": "Magia de Pacto",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Conjura magias de Bruxo (Carisma) usando espaços de magia de "
                    "mesmo círculo que recuperam em Descanso Curto ou Longo."
                ),
            },
            {
                "titulo": "Astúcia Mágica",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Em rito de 1 minuto (1x por Descanso Longo), recupera espaços de "
                    "Magia de Pacto iguais à metade do máximo (arredondado para cima)."
                ),
            },
            {
                "titulo": "Subclasse de Bruxo",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Escolhe entre Patrono Arquifada, Patrono Celestial, Patrono O "
                    "Grande Antigo ou Patrono Ínfero."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Adquire Aumento no Valor de Atributo ou talento elegível "
                    "(repete-se nos níveis 8, 12 e 16)."
                ),
            },
            {
                "titulo": "Contatar Patrono",
                "nivel_obtido": "Nível 9",
                "descricao": (
                    "Mantém Contato Extraplanar preparada e pode conjurá-la 1x por "
                    "Descanso Longo sem gastar espaço, com sucesso automático na "
                    "salvaguarda."
                ),
            },
            {
                "titulo": "Arcana Mística",
                "nivel_obtido": "Nível 11",
                "descricao": (
                    "Escolhe 1 magia de 6º círculo para conjurar 1x por Descanso "
                    "Longo sem espaço; ganha 7º no 13º nível, 8º no 15º e 9º no 17º."
                ),
            },
            {
                "titulo": "Dádiva Épica",
                "nivel_obtido": "Nível 19",
                "descricao": "Adquire um talento de Dádiva Épica ou outro elegível.",
            },
            {
                "titulo": "Mestre Místico",
                "nivel_obtido": "Nível 20",
                "descricao": (
                    "Ao usar Astúcia Mágica, restaura todos os espaços gastos de "
                    "Magia de Pacto."
                ),
            },
        ],
        "subclasses": [
            (
                "Patrono Arquifada",
                "Pacto com entidade de Faéria focado em teleporte, névoa e magia encantadora.",
                [
                    ("Magias de Pacto da Arquifada", "Nível 3", "Magias temáticas sempre preparadas nos níveis 3, 5, 7 e 9."),
                    ("Passos Feéricos", "Nível 3", "Conjura Passo Nebuloso sem espaço (mod. Carisma/Descanso Longo) com efeitos extras."),
                    ("Fuga em Névoa", "Nível 6", "Conjura Passo Nebuloso como Reação ao sofrer dano e ganha novas opções."),
                    ("Defesas Sedutoras", "Nível 10", "Imune a Enfeitiçado e pode usar Reação para reduzir dano e refletir dano Psíquico."),
                    ("Magia Sedutora", "Nível 14", "Após magia de Encantamento/Ilusão de 1 ação e espaço, conjura Passo Nebuloso sem espaço."),
                ],
            ),
            (
                "Patrono Celestial",
                "Pacto com ser dos Planos Superiores focado em cura, luz radiante e proteção.",
                [
                    ("Luz Medicinal", "Nível 3", "Reserva de d6s (1 + nível de Bruxo) para curar como Ação Bônus."),
                    ("Magia de Pacto do Celestial", "Nível 3", "Magias celestiais sempre preparadas nos níveis 3, 5, 7 e 9."),
                    ("Alma Radiante", "Nível 6", "Resistência a Radiante e soma mod. Carisma ao dano Ígneo ou Radiante 1x/turno."),
                    ("Resiliência Celestial", "Nível 10", "Ganha PV Temporários e concede a até 5 criaturas ao usar Astúcia Mágica ou descansar."),
                    ("Vingança Calcinante", "Nível 14", "Salva criatura prestes a fazer Salvaguarda Contra Morte e causa dano Radiante/Cegueira."),
                ],
            ),
            (
                "Patrono O Grande Antigo",
                "Conexão com entidade alienígena/do Reino Distante voltada a magia psíquica e telepatia.",
                [
                    ("Magias de Pacto do Grande Antigo", "Nível 3", "Magias psíquicas/mentais sempre preparadas nos níveis 3, 5, 7 e 9."),
                    ("Magias Psíquicas", "Nível 3", "Troca dano de magia de Bruxo para Psíquico e dispensa componentes V/S em Encantamento/Ilusão."),
                    ("Mente Desperta", "Nível 3", "Comunicação telepática de longo alcance com criatura escolhida."),
                    ("Combatente Clarividente", "Nível 6", "Impõe Desvantagem ao alvo telepático contra você e Vantagem para seus ataques."),
                    ("Danação Mística", "Nível 10", "Danação sempre preparada e impõe Desvantagem em salvaguardas do atributo escolhido."),
                    ("Escudo Mental", "Nível 10", "Proteção mental, Resistência a Psíquico e reflete dano Psíquico."),
                    ("Criar Servo", "Nível 14", "Aprimora Invocar Aberração sem Concentração e com sinergia com Danação."),
                ],
            ),
            (
                "Patrono Ínfero",
                "Pacto com lorde demoníaco, arquidiabo ou ser inferior com fogo, sorte sombria e banimento.",
                [
                    ("Bênção do Tenebroso", "Nível 3", "Ganha PV Temporários ao reduzir inimigo a 0 PV ou quando alguém o fizer a até 3m."),
                    ("Magias de Pacto do Ínfero", "Nível 3", "Magias infernais sempre preparadas nos níveis 3, 5, 7 e 9."),
                    ("A Sorte do Próprio Tenebroso", "Nível 6", "Adiciona 1d10 a teste ou salvaguarda (mod. Carisma/Descanso Longo)."),
                    ("Resistência Ínfera", "Nível 10", "Escolhe tipo de dano (exceto Energético) para Resistência após descanso."),
                    ("Lançar no Inferno", "Nível 14", "1x/turno ao acertar, tenta banir alvo para os Planos Inferiores com 8d10 de dano Psíquico."),
                ],
            ),
        ],
    },
    {
        "nome": "Clérigo 5.5",
        "descricao": (
            "Canalizador de magia divina baseado em Sabedoria, com Ordem Divina, "
            "Canalizar Divindade, Golpes Abençoados e Intervenção Divina."
        ),
        "dado_vida": "d8",
        "salvaguardas_padrao": "SAB,CAR",
        "caracteristicas": [
            {
                "titulo": "Conjuração",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Conjura magias de Clérigo usando Sabedoria e Símbolo Sagrado "
                    "como Foco; prepara magias de 1º círculo ou superior conforme a "
                    "tabela."
                ),
            },
            {
                "titulo": "Ordem Divina",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Escolhe entre Protetor (armas Marciais e Armadura Pesada) ou "
                    "Taumaturgo (+1 truque e bônus igual ao mod. Sabedoria, mín. +1, "
                    "em Arcanismo ou Religião)."
                ),
            },
            {
                "titulo": "Canalizar Divindade",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Usa energia divina para Centelha Divina ou Expulsar "
                    "Mortos-Vivos (2 usos; recupera 1 em Descanso Curto e todos em "
                    "Descanso Longo; aumenta em níveis superiores)."
                ),
            },
            {
                "titulo": "Subclasse de Clérigo",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Escolhe entre Domínio da Guerra, Domínio da Luz, Domínio da "
                    "Trapaça ou Domínio da Vida."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Adquire Aumento no Valor de Atributo ou talento elegível "
                    "(repete-se nos níveis 8, 12 e 16)."
                ),
            },
            {
                "titulo": "Fulminar Mortos-Vivos",
                "nivel_obtido": "Nível 5",
                "descricao": (
                    "Ao usar Expulsar Mortos-Vivos, causa dano Radiante igual a "
                    "dados d8 (quantidade igual ao mod. Sabedoria, mín. 1d8) nos "
                    "Mortos-Vivos que falharem."
                ),
            },
            {
                "titulo": "Golpes Abençoados",
                "nivel_obtido": "Nível 7",
                "descricao": (
                    "Escolhe entre Conjuração Poderosa (soma mod. Sabedoria ao dano "
                    "de truques de Clérigo) ou Golpe Divino (+1d8 Necrótico ou "
                    "Radiante 1x/turno com arma)."
                ),
            },
            {
                "titulo": "Intervenção Divina",
                "nivel_obtido": "Nível 10",
                "descricao": (
                    "Como ação Usar Magia (1x por Descanso Longo), conjura qualquer "
                    "magia de Clérigo de 5º círculo ou inferior (sem Reação) sem "
                    "gastar espaço ou componentes Materiais."
                ),
            },
            {
                "titulo": "Golpes Abençoados Aprimorados",
                "nivel_obtido": "Nível 14",
                "descricao": (
                    "Aprimora Conjuração Poderosa (concede PV Temporários iguais ao "
                    "dobro do mod. Sabedoria ao causar dano com truque) ou Golpe "
                    "Divino (aumenta para 2d8)."
                ),
            },
            {
                "titulo": "Dádiva Épica",
                "nivel_obtido": "Nível 19",
                "descricao": "Adquire um talento de Dádiva Épica ou outro elegível.",
            },
            {
                "titulo": "Intervenção Divina Maior",
                "nivel_obtido": "Nível 20",
                "descricao": (
                    "Na Intervenção Divina, pode escolher Desejo (exige 2d4 "
                    "Descansos Longos para usar Intervenção Divina novamente)."
                ),
            },
        ],
        "subclasses": [
            (
                "Domínio da Guerra",
                "Focado em batalha, ataques extras, bônus de acerto e proteção marcial.",
                [
                    ("Magias de Domínio da Guerra", "Nível 3", "Magias de guerra sempre preparadas nos níveis 3, 5, 7 e 9."),
                    ("Ataque Direcionado", "Nível 3", "Gasta Canalizar Divindade para dar +10 em ataque que errou (Reação para aliado em 9m)."),
                    ("Sacerdote da Guerra", "Nível 3", "Faz ataque com arma ou Desarmado como Ação Bônus (mod. Sabedoria/Descanso Curto ou Longo)."),
                    ("Bênção do Deus da Guerra", "Nível 6", "Conjura Arma Espiritual ou Escudo da Fé com Canalizar Divindade sem Concentração (1 min)."),
                    ("Avatar da Guerra", "Nível 17", "Resistência a dano Contundente, Cortante e Perfurante."),
                ],
            ),
            (
                "Domínio da Luz",
                "Canaliza luz ardente, dissipação de trevas e proteção solar.",
                [
                    ("Brilho do Amanhecer", "Nível 3", "Canalizar Divindade dissipa Escuridão mágica em 9m e causa dano Radiante."),
                    ("Labareda Protetora", "Nível 3", "Reação impõe Desvantagem em ataque contra criatura a até 9m."),
                    ("Magias de Domínio da Luz", "Nível 3", "Magias luminosas/ígeas sempre preparadas nos níveis 3, 5, 7 e 9."),
                    ("Labareda Protetora Aprimorada", "Nível 6", "Recupera usos em Descanso Curto/Longo e concede PV Temporários ao usar."),
                    ("Coroa de Luz", "Nível 17", "Emite aura solar por 1 min que impõe Desvantagem contra Brilho do Amanhecer e dano Ígneo/Radiante."),
                ],
            ),
            (
                "Domínio da Trapaça",
                "Usa ilusão, furtividade, duplicidade e transposição.",
                [
                    ("Magias de Domínio da Trapaça", "Nível 3", "Magias de trapaça/ilusão sempre preparadas nos níveis 3, 5, 7 e 9."),
                    ("Bênção do Trapaceiro", "Nível 3", "Concede Vantagem em Furtividade a si ou aliado voluntário em 9m."),
                    ("Invocar Duplicidade", "Nível 3", "Cria ilusão de si com Canalizar Divindade para conjurar magias e obter Vantagem."),
                    ("Transposição do Trapaceiro", "Nível 6", "Teleporta-se trocando de lugar com a ilusão ao criá-la ou movê-la."),
                    ("Duplicidade Aprimorada", "Nível 17", "Aliados ganham Vantagem perto da ilusão e cura ao encerrar."),
                ],
            ),
            (
                "Domínio da Vida",
                "Especializado em cura potente, restauração e preservação vital.",
                [
                    ("Magias de Domínio da Vida", "Nível 3", "Magias de cura/proteção sempre preparadas nos níveis 3, 5, 7 e 9."),
                    ("Discípulo da Vida", "Nível 3", "Magias de cura com espaço restauram +2 + círculo do espaço de magia."),
                    ("Preservar a Vida", "Nível 3", "Canalizar Divindade distribui cura igual a 5x o nível entre criaturas Sangrando em 9m (até metade dos PV)."),
                    ("Curandeiro Abençoado", "Nível 6", "Ao curar outro alvo com espaço de magia, você também recupera 2 + círculo do espaço."),
                    ("Cura Suprema", "Nível 17", "Maximiza o valor de dados de cura de magias e Canalizar Divindade."),
                ],
            ),
        ],
    },
    {
        "nome": "Druida 5.5",
        "descricao": (
            "Guardião primal baseado em Sabedoria que combina magias da natureza, "
            "Forma Selvagem, Companheiro Selvagem e Fúria Elemental."
        ),
        "dado_vida": "d8",
        "salvaguardas_padrao": "INT,SAB",
        "caracteristicas": [
            {
                "titulo": "Conjuração",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Conjura magias de Druida usando Sabedoria e Foco Druídico; "
                    "prepara magias de 1º círculo ou superior conforme a tabela."
                ),
            },
            {
                "titulo": "Idioma Druídico",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Domina Druídico, mantém Falar com Animais preparada e deixa "
                    "mensagens ocultas (detectáveis com Investigação CD 15)."
                ),
            },
            {
                "titulo": "Ordem Primal",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Escolhe entre Protetor (armas Marciais e armadura Média) ou "
                    "Xamã (+1 truque e bônus igual ao mod. Sabedoria, mín. +1, em "
                    "Arcanismo ou Natureza)."
                ),
            },
            {
                "titulo": "Companheiro Selvagem",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Como ação Usar Magia, gasta espaço de magia ou uso de Forma "
                    "Selvagem para conjurar Convocar Familiar sem componente "
                    "Material (familiar Feérico até Descanso Longo)."
                ),
            },
            {
                "titulo": "Forma Selvagem",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Como Ação Bônus, multimorfa para forma Animal conhecida "
                    "(dura metade do nível em horas; ganha PV Temporários iguais "
                    "ao nível de Druida). 2 usos (recupera 1 em Descanso Curto; "
                    "aumenta em níveis superiores)."
                ),
            },
            {
                "titulo": "Subclasse de Druida",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Escolhe entre Círculo da Lua, Círculo da Terra, Círculo das "
                    "Estrelas ou Círculo do Mar."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Adquire Aumento no Valor de Atributo ou talento elegível "
                    "(repete-se nos níveis 8, 12 e 16)."
                ),
            },
            {
                "titulo": "Ressurgimento Selvagem",
                "nivel_obtido": "Nível 5",
                "descricao": (
                    "1x/turno sem usos de Forma Selvagem, pode gastar espaço de "
                    "magia para recuperar 1 uso; ou gastar uso de Forma Selvagem "
                    "(1x/Descanso Longo) para recuperar espaço de 1º círculo."
                ),
            },
            {
                "titulo": "Fúria Elemental",
                "nivel_obtido": "Nível 7",
                "descricao": (
                    "Escolhe Ataque Primal (+1d8 Elétrico, Gélido, Ígneo ou "
                    "Trovejante 1x/turno) ou Conjuração Poderosa (soma mod. "
                    "Sabedoria ao dano de truques de Druida)."
                ),
            },
            {
                "titulo": "Fúria Elemental Aprimorada",
                "nivel_obtido": "Nível 15",
                "descricao": (
                    "Ataque Primal sobe para 2d8 ou Conjuração Poderosa aumenta "
                    "alcance de truques elegíveis para 90m."
                ),
            },
            {
                "titulo": "Magias Bestiais",
                "nivel_obtido": "Nível 18",
                "descricao": (
                    "Conjura magias na Forma Selvagem, exceto as com componente "
                    "Material com custo ou consumido."
                ),
            },
            {
                "titulo": "Dádiva Épica",
                "nivel_obtido": "Nível 19",
                "descricao": "Adquire um talento de Dádiva Épica ou outro elegível.",
            },
            {
                "titulo": "Arquidruida",
                "nivel_obtido": "Nível 20",
                "descricao": (
                    "Recupera 1 uso de Forma Selvagem ao rolar Iniciativa se sem "
                    "usos, pode converter usos em espaço de magia (1x/Descanso "
                    "Longo) e envelhece 1 ano a cada 10 anos."
                ),
            },
        ],
        "subclasses": [
            (
                "Círculo da Lua",
                "Canaliza magia lunar para formas animais de combate mais resistentes e ND maior.",
                [
                    ("Formas Animais dos Círculos Druídicos", "Nível 3", "ND máximo = nível/3 (arredondado para baixo), CA 13 + Sab e PV Temporários = 3x nível."),
                    ("Magias do Círculo da Lua", "Nível 3", "Magias preparadas nos níveis 3, 5, 7 e 9, conjuráveis na Forma Selvagem."),
                    ("Formas Animais dos Círculos Druídicos Aprimorada", "Nível 6", "Dano Radiante opcional nos ataques de Forma Selvagem e soma Sabedoria em salvaguardas de Constituição."),
                    ("Passo Lunar", "Nível 10", "Teleporta até 9m como Ação Bônus com Vantagem no próximo ataque do turno."),
                    ("Forma Lunar", "Nível 14", "+2d10 de dano Radiante extra 1x/turno e pode teleportar 1 aliado voluntário com Passo Lunar."),
                ],
            ),
            (
                "Círculo da Terra",
                "Liga-se a biomas (árido, polar, temperado, tropical) com magias de terreno e recuperação.",
                [
                    ("Auxílio da Terra", "Nível 3", "Gasta Forma Selvagem para criar esfera de 3m que causa dano Necrótico e cura aliados."),
                    ("Magias do Círculo da Terra", "Nível 3", "Escolhe terreno após Descanso Longo para preparar magias de círculo."),
                    ("Recuperação Natural", "Nível 6", "Conjura 1 magia de círculo sem espaço (1x/Descanso Longo) e recupera espaços em Descanso Curto."),
                    ("Proteção Natural", "Nível 10", "Imune a Envenenado e Resistência elemental conforme o terreno."),
                    ("Santuário Natural", "Nível 14", "Cria área de árvores/vinhas com Cobertura Parcial e Resistência aos aliados."),
                ],
            ),
            (
                "Círculo das Estrelas",
                "Estuda constelações, assumindo formas estreladas e usando um Mapa Estelar.",
                [
                    ("Forma Estrelada", "Nível 3", "Gasta Forma Selvagem para assumir forma luminosa com constelação Arqueiro, Dragão ou Taça."),
                    ("Mapa Estelar", "Nível 3", "Foco que prepara Orientação e Raio Guia e permite conjurar Raio Guia sem espaço."),
                    ("Presságio Cósmico", "Nível 6", "Rola dado após Descanso Longo para ganhar presságios de Bem-aventurança ou Desgraça."),
                    ("Constelações Aprimoradas", "Nível 10/14", "Aprimora os efeitos de Arqueiro, Dragão e Taça e amplia o uso de presságios."),
                ],
            ),
            (
                "Círculo do Mar",
                "Canaliza marés, névoas e tempestades aquáticas.",
                [
                    ("Ira do Mar", "Nível 3", "Gasta Forma Selvagem para emanar névoa/tempestade que causa dano e empurra/reduz deslocamento."),
                    ("Magias do Círculo do Mar", "Nível 3", "Magias marítimas/tempestuosas sempre preparadas nos níveis 3, 5, 7 e 9."),
                    ("Natação e Respiração Aquática", "Nível 6", "Deslocamento de Natação e resistência a frio/tempestades conforme o círculo."),
                    ("Névoa Protetora / Tempestade", "Nível 10/14", "Aprimora mobilidade, voo/natação e efeitos tempestuosos."),
                ],
            ),
        ],
    },
    {
        "nome": "Feiticeiro 5.5",
        "descricao": (
            "Conjurador de magia inata baseado em Carisma que molda feitiços com "
            "Fontes de Feitiçaria, Metamagia e Surto Encarnado."
        ),
        "dado_vida": "d6",
        "salvaguardas_padrao": "CON,CAR",
        "caracteristicas": [
            {
                "titulo": "Conjuração",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Conjura magias de Feiticeiro usando Carisma e Foco Arcano; "
                    "prepara magias de 1º círculo ou superior conforme a tabela."
                ),
            },
            {
                "titulo": "Feitiçaria Inata",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Como Ação Bônus (2 usos/Descanso Longo), aumenta em +1 a CD "
                    "das suas magias de Feiticeiro e concede Vantagem em jogadas "
                    "de ataque mágico por 1 minuto."
                ),
            },
            {
                "titulo": "Fontes de Feitiçaria",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Reserva de Pontos de Feitiçaria (igual ao nível de Feiticeiro) "
                    "usados para criar espaços de magia, converter espaços em "
                    "pontos e ativar Metamagia."
                ),
            },
            {
                "titulo": "Metamagia",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Aprende 2 opções de Metamagia (como Magia Acelerada, Magia "
                    "Cuidadosa, Magia Sutil ou Magia Duplicada), ganhando mais "
                    "opções nos níveis 10 e 17."
                ),
            },
            {
                "titulo": "Subclasse de Feiticeiro",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Escolhe entre Feitiçaria Aberrante, Feitiçaria Dracônica, "
                    "Feitiçaria Mecânica ou Feitiçaria Selvagem."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Adquire Aumento no Valor de Atributo ou talento elegível "
                    "(repete-se nos níveis 8, 12 e 16)."
                ),
            },
            {
                "titulo": "Surto Encarnado",
                "nivel_obtido": "Nível 5",
                "descricao": (
                    "Quando ficar sem Pontos de Feitiçaria e precisar usar uma "
                    "opção de Metamagia, pode ganhar PV Temporários iguais ao seu "
                    "nível de Feiticeiro para usar a Metamagia (1x/Descanso Longo)."
                ),
            },
            {
                "titulo": "Feitiçaria Inata Aprimorada",
                "nivel_obtido": "Nível 7",
                "descricao": (
                    "Ao usar Feitiçaria Inata, pode aplicar 1 opção de Metamagia "
                    "sem gastar Pontos de Feitiçaria no turno em que ativa."
                ),
            },
            {
                "titulo": "Dádiva Épica",
                "nivel_obtido": "Nível 19",
                "descricao": "Adquire um talento de Dádiva Épica ou outro elegível.",
            },
            {
                "titulo": "Apoteose Arcana",
                "nivel_obtido": "Nível 20",
                "descricao": (
                    "Recupera Pontos de Feitiçaria ao rolar Iniciativa quando "
                    "estiver com 0 pontos (1x/Descanso Longo)."
                ),
            },
        ],
        "subclasses": [
            (
                "Feitiçaria Aberrante",
                "Magia influenciada por forças psiônicas e pelo Reino Distante.",
                [
                    ("Magias Psiônicas", "Nível 3", "Magias temáticas sempre preparadas e conjuráveis com Pontos de Feitiçaria."),
                    ("Telepatia", "Nível 3", "Comunicação telepática e conjuração sem componentes Verbais/Somáticos com Pontos de Feitiçaria."),
                    ("Defesas Psiônicas", "Nível 6", "Resistência a dano Psíquico e Vantagem contra Enfeitiçado/Amedrontado."),
                    ("Revelação em Carne e Osso", "Nível 14", "Gasta Pontos de Feitiçaria para ganhar sentidos/mobilidade aberrantes."),
                    ("Implementação de Pensamento", "Nível 18", "Invoca aberação/efeito psiônico poderoso com custo em Pontos de Feitiçaria."),
                ],
            ),
            (
                "Feitiçaria Dracônica",
                "Linhagem dracônica que concede CA natural, PV extras e afinidade elemental.",
                [
                    ("Resiliência Dracônica", "Nível 3", "+1 PV por nível de Feiticeiro e CA base sem armadura = 10 + Des + Car."),
                    ("Magias Dracônicas", "Nível 3", "Magias dracônicas sempre preparadas nos níveis 3, 5, 7 e 9."),
                    ("Afinidade Elemental", "Nível 6", "Escolhe tipo de dano dracônico; soma mod. Carisma ao dano e ganha Resistência gastando ponto."),
                    ("Asas de Dragão", "Nível 14", "Manifesta asas dracônicas como Ação Bônus para ganhar Deslocamento de Voo."),
                    ("Companheiro Dracônico", "Nível 18", "Invoca/manifesta presença dracônica aprimorada com custo em Pontos de Feitiçaria."),
                ],
            ),
            (
                "Feitiçaria Mecânica",
                "Conexão com planos de ordem absoluta como Mechanus.",
                [
                    ("Magias Mecânicas", "Nível 3", "Magias de ordem/controle sempre preparadas nos níveis 3, 5, 7 e 9."),
                    ("Restaurar o Equilíbrio", "Nível 3", "Anula Vantagem ou Desvantagem em jogadas relacionadas ao turno."),
                    ("Bastião da Lei", "Nível 6", "Cria dado de proteção (d8s) para absorver dano de si ou aliado."),
                    ("Trance da Ordem", "Nível 14", "Trata resultados 9 ou menor em testes de ataque, atributo ou salvaguarda de D20 como 10."),
                    ("Cavalaria Mecânica", "Nível 18", "Invoca auxílio mecânico e restaura PV/efeitos em área."),
                ],
            ),
            (
                "Feitiçaria Selvagem",
                "Magia caótica e imprevisível marcada por Surtos de Magia Selvagem.",
                [
                    ("Magia Selvagem", "Nível 3", "Rola na tabela de Magia Selvagem após conjurar magia com espaço; Maré do Caos dá Vantagem."),
                    ("Bendizer a Sorte", "Nível 6", "Reação gasta Pontos de Feitiçaria para adicionar/subtrair 2d4 de teste, ataque ou salvaguarda."),
                    ("Caos Controlado", "Nível 14", "Joga duas vezes na tabela de Magia Selvagem e escolhe o resultado."),
                    ("Bombardeio Mágico", "Nível 18", "Rola dados extras de dano ao conjurar magia de dano com espaço."),
                ],
            ),
        ],
    },
    {
        "nome": "Guardião 5.5",
        "descricao": (
            "Explorador e combatente da natureza baseado em Destreza e Sabedoria, "
            "com Marcas do Caçador, Maestria em Arma e magias de Guardião."
        ),
        "dado_vida": "d10",
        "salvaguardas_padrao": "FOR,DES",
        "caracteristicas": [
            {
                "titulo": "Conjuração",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Conjura magias de Guardião usando Sabedoria; prepara magias de "
                    "1º círculo ou superior conforme a tabela."
                ),
            },
            {
                "titulo": "Inimigo Favorito",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Mantém Marca do Caçador sempre preparada e pode conjurá-la "
                    "um número de vezes por Descanso Longo sem gastar espaço "
                    "conforme a tabela da classe."
                ),
            },
            {
                "titulo": "Maestria em Arma",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Usa propriedades de maestria com 2 tipos de armas (pode trocar "
                    "1 por Descanso Longo)."
                ),
            },
            {
                "titulo": "Explorador",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Ganha Especialização em 1 perícia proficiente e aprende 2 "
                    "idiomas adicionais."
                ),
            },
            {
                "titulo": "Estilo de Luta",
                "nivel_obtido": "Nível 2",
                "descricao": "Adquire um talento de Estilo de Luta à sua escolha."
            },
            {
                "titulo": "Subclasse de Guardião",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Escolhe entre Andarilho Feérico, Caçador, Senhor das Feras ou "
                    "Vigilante das Sombras."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Adquire Aumento no Valor de Atributo ou talento elegível "
                    "(repete-se nos níveis 8, 12 e 16)."
                ),
            },
            {
                "titulo": "Ataque Extra",
                "nivel_obtido": "Nível 5",
                "descricao": "Ataca duas vezes ao executar a ação Atacar no seu turno.",
            },
            {
                "titulo": "Passos Ágeis",
                "nivel_obtido": "Nível 6",
                "descricao": (
                    "Deslocamento aumenta em 3m e ganha Deslocamentos de Escalada "
                    "e Natação iguais ao Deslocamento."
                ),
            },
            {
                "titulo": "Sentidos da Natureza",
                "nivel_obtido": "Nível 14",
                "descricao": (
                    "Ganha Visão às Cegas de 9m e pode usar Ação Bônus para "
                    "Esconder-se."
                ),
            },
            {
                "titulo": "Assassino de Inimigos",
                "nivel_obtido": "Nível 17",
                "descricao": (
                    "Dado de dano de Marca do Caçador torna-se 1d10 e pode trocar "
                    "o alvo da marca ao reduzi-lo a 0 PV."
                ),
            },
            {
                "titulo": "Dádiva Épica",
                "nivel_obtido": "Nível 19",
                "descricao": "Adquire um talento de Dádiva Épica ou outro elegível.",
            },
        ],
        "subclasses": [
            (
                "Andarilho Feérico",
                "Canaliza alegria e fúria feérica com magia encantadora e teleporte.",
                [
                    ("Magias do Andarilho Feérico", "Nível 3", "Magias feéricas sempre preparadas nos níveis 3, 5, 7 e 9."),
                    ("Dádiva Feérica", "Nível 3", "Dano extra psíquico/empurrão ou deslocamento ao acertar criatura."),
                    ("Viajante Feérico", "Nível 7", "Conjura Passo Nebuloso sem espaço e pode levar aliados em nível superior."),
                    ("Defensor Feérico", "Nível 15", "Imunidade ou proteção aprimorada contra Enfeitiçado/Amedrontado e teleporte ofensivo."),
                ],
            ),
            (
                "Caçador",
                "Adapta-se a presas e multidões com técnicas de caça versáteis.",
                [
                    ("Presa do Caçador", "Nível 3", "Escolhe entre Assassino de Colossos ou Assaltante de Hordas para dano/ataques extras."),
                    ("Defesa Superior do Caçador", "Nível 7", "Escolhe defesa contra ataques/salvaguardas de área ou corpo a corpo."),
                    ("Voleio / Ataque Multiplo", "Nível 11", "Aprimora ataques contra múltiplos alvos."),
                    ("Defesa Evasiva Superior", "Nível 15", "Reação concede Resistência a dano de ataque contra você."),
                ],
            ),
            (
                "Senhor das Feras",
                "Forma vínculo profundo com fera primal (Céu, Terra ou Mar) que age em combate.",
                [
                    ("Companheiro Primal", "Nível 3", "Invoca fera primal que obedece suas ordens e compartilha sua iniciativa/ações."),
                    ("Magias do Senhor das Feras", "Nível 3", "Magias de suporte/vínculo sempre preparadas."),
                    ("Ataques Bestiais", "Nível 7", "Ataques da fera contam como mágicos e ganham opções extras."),
                    ("Fúria Bestial", "Nível 11", "Fera realiza múltiplos ataques na ação Atacar e derruba/empurra."),
                    ("Compartilhar Feitiços", "Nível 15", "Magias que você conjurar em si também afetam a fera próxima."),
                ],
            ),
            (
                "Vigilante das Sombras",
                "Caça nas trevas com iniciativa aprimorada, ataques extras e visão no escuro.",
                [
                    ("Emboscador Temível", "Nível 3", "Soma mod. Sabedoria à Iniciativa, ganha ataque extra no 1º turno e dano extra."),
                    ("Visão no Escuro", "Nível 3", "Visão no Escuro aprimorada e invisibilidade na escuridão contra criaturas com Visão no Escuro."),
                    ("Mente de Ferro", "Nível 7", "Proficiência em salvaguardas de Sabedoria (ou outra se já proficiente)."),
                    ("Golpe do Vigilante", "Nível 11", "Reação ao errar ataque permite fazer outro ataque ou causar dano extra."),
                    ("Esquiva Nebulosa", "Nível 15", "Reação impõe Desvantagem em ataque e permite teleportar até 9m."),
                ],
            ),
        ],
    },
    {
        "nome": "Guerreiro 5.5",
        "descricao": (
            "Mestre das armas, armaduras e manobras táticas no D&D 5.5 (2024), "
            "com Maestria em Arma, Retomar o Fôlego, Surto de Ação e Ataques Extras."
        ),
        "dado_vida": "d10",
        "salvaguardas_padrao": "FOR,CON",
        "caracteristicas": [
            {
                "titulo": "Estilo de Luta",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Adquire um talento de Estilo de Luta à sua escolha (como "
                    "Arquearia, Combate com Armas Grandes, Combate com Duas Armas, "
                    "Defesa, Duelo ou Proteção)."
                ),
            },
            {
                "titulo": "Retomar o Fôlego",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Como Ação Bônus, recupera PV iguais a 1d10 + nível de Guerreiro "
                    "(2 usos no 1º nível; aumenta ao longo dos níveis; recupera 1 em "
                    "Descanso Curto e todos em Descanso Longo)."
                ),
            },
            {
                "titulo": "Maestria em Arma",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Usa propriedades de maestria com 3 tipos de armas Corpo a Corpo "
                    "ou à Distância (pode trocar 1 ao concluir Descanso Longo; "
                    "aumenta para 4 no 4º nível, 5 no 10º e 6 no 16º)."
                ),
            },
            {
                "titulo": "Surto de Ação",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Executa uma ação adicional no turno (1 uso por Descanso Curto "
                    "ou Longo; 2 usos a partir do 17º nível, máx. 1 por turno)."
                ),
            },
            {
                "titulo": "Mente Tática",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Se falhar em um teste de atributo, pode gastar uso de Retomar o "
                    "Fôlego para somar 1d10 ao teste (não gasta o uso se ainda "
                    "falhar)."
                ),
            },
            {
                "titulo": "Subclasse de Guerreiro",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Escolhe entre Campeão, Cavaleiro Místico, Combatente Psíquico "
                    "ou Mestre da Batalha."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Adquire Aumento no Valor de Atributo ou talento elegível "
                    "(repete-se nos níveis 6, 8, 12, 14 e 16)."
                ),
            },
            {
                "titulo": "Ataque Extra",
                "nivel_obtido": "Nível 5",
                "descricao": (
                    "Ataca duas vezes ao executar a ação Atacar no seu turno."
                ),
            },
            {
                "titulo": "Indomável",
                "nivel_obtido": "Nível 9",
                "descricao": (
                    "Pode repetir uma salvaguarda falha somando seu nível de "
                    "Guerreiro (1 uso/Descanso Longo; 2 no 13º nível e 3 no 17º)."
                ),
            },
            {
                "titulo": "Dois Ataques Extras",
                "nivel_obtido": "Nível 11",
                "descricao": (
                    "Ataca três vezes ao executar a ação Atacar no seu turno."
                ),
            },
            {
                "titulo": "Estudo de Combate",
                "nivel_obtido": "Nível 13",
                "descricao": (
                    "Ao analisar ou atacar criatura, ganha Vantagem em ataque "
                    "contra ela antes do início do próximo turno (1x/turno)."
                ),
            },
            {
                "titulo": "Dádiva Épica",
                "nivel_obtido": "Nível 19",
                "descricao": "Adquire um talento de Dádiva Épica ou outro elegível.",
            },
            {
                "titulo": "Três Ataques Extras",
                "nivel_obtido": "Nível 20",
                "descricao": (
                    "Ataca quatro vezes ao executar a ação Atacar no seu turno."
                ),
            },
        ],
        "subclasses": [
            (
                "Campeão",
                "Foca em proeza física, margem de crítico ampliada, atletismo e fôlego.",
                [
                    ("Crítico Aprimorado", "Nível 3", "Acerto crítico com 19 ou 20 no d20."),
                    ("Atleta Notável", "Nível 3", "Vantagem em Iniciativa e testes de Atletismo; salto aumenta com Força."),
                    ("Estilo de Luta Adicional", "Nível 10", "Ganha mais um talento de Estilo de Luta."),
                    ("Crítico Superior", "Nível 15", "Acerto crítico com 18, 19 ou 20 no d20."),
                    ("Sobrevivente", "Nível 18", "No início do turno, recupera 5 + mod. Constituição se tiver até metade dos PV (com > 0 PV)."),
                ],
            ),
            (
                "Cavaleiro Místico",
                "Une maestria marcial a conjuração arcana (Inteligência) e vínculo de arma.",
                [
                    ("Conjuração", "Nível 3", "Conjura magias do Mago usando Inteligência."),
                    ("Arma Vinculada", "Nível 3", "Vincula até duas armas para não ser desarmado e invocá-las como Ação Bônus."),
                    ("Magia de Guerra", "Nível 7", "Ao conjurar truque de 1 ação, pode fazer 1 ataque com arma como Ação Bônus."),
                    ("Investida Arcana", "Nível 10", "Teleporta até 9m ao usar Surto de Ação."),
                    ("Magia de Guerra Aprimorada", "Nível 15", "Ao conjurar magia de 1 ação, pode fazer 1 ataque com arma como Ação Bônus."),
                    ("Golpe Arcano", "Nível 18", "Acertar ataque com arma impõe Desvantagem na próxima salvaguarda contra sua magia."),
                ],
            ),
            (
                "Combatente Psíquico",
                "Canaliza energia psiônica em dados de energia para golpear, proteger e mover.",
                [
                    ("Energia Psiônica", "Nível 3", "Reserva de dados de energia psiônica (d6 inicial) para Golpe Psiônico, Proteção e Salto."),
                    ("Telecinese Psiônica", "Nível 7", "Move objetos/criaturas telecineticamente e ganha telecinese aprimorada."),
                    ("Guarda Mental", "Nível 10", "Resistência a dano Psíquico e Vantagem contra Amedrontado/Enfeitiçado."),
                    ("Mestre Psiônico", "Nível 15", "Recupera dado de energia psiônica e conjura Telecinese sem espaço 1x/Descanso Longo."),
                    ("Onda Psiônica", "Nível 18", "Acertar ataque pode derrubar/causar dano psiônico extra em área."),
                ],
            ),
            (
                "Mestre da Batalha",
                "Emprega manobras de combate alimentadas por dados de superioridade.",
                [
                    ("Superioridade em Combate", "Nível 3", "Aprende manobras e ganha dados de superioridade (d8 inicial; d10 no 10º, d12 no 18º)."),
                    ("Estudante da Guerra", "Nível 3", "Proficiência com ferramenta de artesão e perícia marcial/tática."),
                    ("Conheça o seu Inimigo", "Nível 7", "Observando criatura fora de combate, descobre informações comparativas."),
                    ("Implacável", "Nível 15", "Ao rolar Iniciativa sem dados de superioridade, recupera 1 dado."),
                ],
            ),
        ],
    },
    {
        "nome": "Ladino 5.5",
        "descricao": (
            "Especialista furtivo e preciso baseado em Destreza, com Ataque Furtivo, "
            "Especialista, Ação Ardilosa, Esquiva Sobrenatural e Golpes Astutos."
        ),
        "dado_vida": "d8",
        "salvaguardas_padrao": "DES,INT",
        "caracteristicas": [
            {
                "titulo": "Especialista",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Ganha Especialização em 2 perícias proficientes (e mais 2 no "
                    "6º nível)."
                ),
            },
            {
                "titulo": "Ataque Furtivo",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "1x/turno, causa dano extra (1d6 inicial; aumenta ao longo dos "
                    "níveis) ao acertar com arma de Acuidade ou à Distância tendo "
                    "Vantagem ou aliado adjacente ao alvo (sem Desvantagem)."
                ),
            },
            {
                "titulo": "Gíria dos Ladrões",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Conhece Gíria dos Ladrões e mais um idioma adicional."
                ),
            },
            {
                "titulo": "Maestria em Arma",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Usa propriedades de maestria com 2 tipos de armas (pode trocar "
                    "1 por Descanso Longo)."
                ),
            },
            {
                "titulo": "Ação Ardilosa",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "No seu turno, pode usar Correr, Desengajar ou Esconder-se como "
                    "Ação Bônus."
                ),
            },
            {
                "titulo": "Subclasse de Ladino",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Escolhe entre Adaga Espiritual, Assassino, Ladrão ou "
                    "Trapaceiro Arcano."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Adquire Aumento no Valor de Atributo ou talento elegível "
                    "(repete-se nos níveis 8, 10, 12 e 16)."
                ),
            },
            {
                "titulo": "Esquiva Sobrenatural",
                "nivel_obtido": "Nível 5",
                "descricao": (
                    "Quando atingido por ataque de criatura que você veja, pode "
                    "usar Reação para reduzir o dano pela metade."
                ),
            },
            {
                "titulo": "Golpes Astutos",
                "nivel_obtido": "Nível 5",
                "descricao": (
                    "Abre mão de dados de Ataque Furtivo para aplicar efeitos como "
                    "Envenenar, Derrubar ou Recuar (ganha mais opções no 14º "
                    "nível)."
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
                "titulo": "Talento Confiável",
                "nivel_obtido": "Nível 11",
                "descricao": (
                    "Em teste de atributo usando perícia ou ferramenta proficiente, "
                    "resultados 9 ou menor no d20 contam como 10."
                ),
            },
            {
                "titulo": "Sentido às Cegas",
                "nivel_obtido": "Nível 14",
                "descricao": (
                    "Detecta criaturas não ocultas a até 3m mesmo sem ver ou "
                    "ouvir."
                ),
            },
            {
                "titulo": "Mente Escorregadia",
                "nivel_obtido": "Nível 15",
                "descricao": (
                    "Ganha proficiência em salvaguardas de Sabedoria."
                ),
            },
            {
                "titulo": "Elusivo",
                "nivel_obtido": "Nível 18",
                "descricao": (
                    "Nenhuma jogada de ataque tem Vantagem contra você enquanto "
                    "não estiver Incapacitado."
                ),
            },
            {
                "titulo": "Dádiva Épica",
                "nivel_obtido": "Nível 19",
                "descricao": "Adquire um talento de Dádiva Épica ou outro elegível.",
            },
            {
                "titulo": "Golpe de Sorte",
                "nivel_obtido": "Nível 20",
                "descricao": (
                    "1x por Descanso Curto ou Longo, pode transformar ataque que "
                    "errou em acerto ou teste falho em 20 no d20."
                ),
            },
        ],
        "subclasses": [
            (
                "Adaga Espiritual",
                "Manifesta lâminas psíquicas e telepatia para golpes silenciosos e mobilidade.",
                [
                    ("Lâminas Psíquicas e Telepatia", "Nível 3", "Cria lâminas psíquicas de arremesso/corpo a corpo e comunica-se telepaticamente."),
                    ("Sussurros Psíquicos", "Nível 9", "Estende comunicação telepática a aliados e adiciona dado de energia em testes."),
                    ("Transferência de Alma", "Nível 13", "Teleporta-se usando dado de energia psíquica e assume forma/sentidos."),
                    ("Rasgar a Mente", "Nível 17", "Ataque Furtivo pode deixar alvo Atordoado."),
                ],
            ),
            (
                "Assassino",
                "Especialista em emboscadas, infiltração, disfarces e dano letal no primeiro turno.",
                [
                    ("Assassinar", "Nível 3", "Vantagem na Iniciativa e em ataques contra quem ainda não agiu; dano extra no 1º turno."),
                    ("Infiltração", "Nível 9", "Cria disfarces e identidades convincentes com facilidade."),
                    ("Morte Instantânea", "Nível 13", "Alvo atingido surpreso pode fazer salvaguarda de Constituição ou sofrer dano dobrado."),
                    ("Assassino Supremo", "Nível 17", "Aprimora letalidade e surpresa em combate."),
                ],
            ),
            (
                "Ladrão",
                "Ágil escalador, arrombador e mestre em usar itens mágicos e bugigangas.",
                [
                    ("Mãos Rápidas", "Nível 3", "Usa Ferramentas de Ladrão para desarmar/abrir ou ação Usar Objeto com Ação Ardilosa."),
                    ("Trabalho de Pernas", "Nível 3", "Escalada não custa movimento extra e salto considera Destreza."),
                    ("Reflexos Supremos", "Nível 9", "Ganhar segundo turno na 1ª rodada em níveis altos / mobilidade suprema."),
                    ("Usar Objeto Mágico", "Nível 13", "Usa qualquer item mágico (ignorando requisitos de classe/espécie) e mais cargas/pergaminhos."),
                ],
            ),
            (
                "Trapaceiro Arcano",
                "Combina furtividade e truques/magias de ilusão e encantamento (Inteligência).",
                [
                    ("Conjuração", "Nível 3", "Conjura magias do Mago usando Inteligência."),
                    ("Mão Mágica do Trapaceiro", "Nível 3", "Mão Mágica invisível pode guardar/recuperar itens e usar ferramentas à distância."),
                    ("Truque Mágico à Distância", "Nível 9", "Mão Mágica distrai inimigos para conceder Vantagem em ataques."),
                    ("Ladrão de Magias", "Nível 13", "Reação pode roubar/absorver magia conjurada por criatura próxima."),
                    ("Trapaceiro de Magia", "Nível 17", "Conjura magias com furtividade/vantagem tática."),
                ],
            ),
        ],
    },
    {
        "nome": "Mago 5.5",
        "descricao": (
            "Estudioso da magia arcana baseado em Inteligência, com grimório, "
            "Recuperação Arcana, Memorização e Escolas de Magia."
        ),
        "dado_vida": "d6",
        "salvaguardas_padrao": "INT,SAB",
        "caracteristicas": [
            {
                "titulo": "Conjuração",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Conjura magias de Mago usando Inteligência e grimório/Foco "
                    "Arcano; prepara magias do grimório conforme a tabela."
                ),
            },
            {
                "titulo": "Adepto de Rituais",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Pode conjurar magias com marcador Ritual do seu grimório como "
                    "Rituais sem precisar prepará-las."
                ),
            },
            {
                "titulo": "Recuperação Arcana",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "1x por dia ao concluir Descanso Curto, recupera espaços de "
                    "magia gastos cuja soma dos círculos seja até metade do nível "
                    "de Mago (arredondado para cima; nenhum de 6º círculo ou "
                    "superior)."
                ),
            },
            {
                "titulo": "Subclasse de Mago",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Escolhe entre Abjurador, Adivinhador, Evocador ou Ilusionista."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Adquire Aumento no Valor de Atributo ou talento elegível "
                    "(repete-se nos níveis 8, 12 e 16)."
                ),
            },
            {
                "titulo": "Memorização",
                "nivel_obtido": "Nível 5",
                "descricao": (
                    "Ao concluir Descanso Curto, pode trocar magias preparadas do "
                    "grimório."
                ),
            },
            {
                "titulo": "Maestria com Magias",
                "nivel_obtido": "Nível 18",
                "descricao": (
                    "Escolhe 1 magia de 1º círculo e 1 de 2º círculo do grimório "
                    "para conjurar à vontade sem gastar espaço."
                ),
            },
            {
                "titulo": "Dádiva Épica",
                "nivel_obtido": "Nível 19",
                "descricao": "Adquire um talento de Dádiva Épica ou outro elegível.",
            },
            {
                "titulo": "Magia Assinada",
                "nivel_obtido": "Nível 20",
                "descricao": (
                    "Escolhe 2 magias de 3º círculo do grimório sempre preparadas "
                    "que pode conjurar 1x cada sem espaço por Descanso Curto ou "
                    "Longo."
                ),
            },
        ],
        "subclasses": [
            (
                "Abjurador",
                "Mestre da magia protetora, banimento e dissipação com Enferrujamento/Escudo Arcano.",
                [
                    ("Proteção Arcana", "Nível 3", "Cria escudo de pontos de proteção que absorve dano ao conjurar Abjuração."),
                    ("Abjurador Experiente", "Nível 6", "Pode usar Proteção Arcana para proteger aliados próximos com Reação."),
                    ("Magia Resistente", "Nível 10", "Vantagem em salvaguardas contra magias e Resistência a dano de magias."),
                    ("Banimento Aprimorado", "Nível 14", "Aprimora dissipação, contra-magia ou banimento."),
                ],
            ),
            (
                "Adivinhador",
                "Perscruta o futuro e manipula o destino com dados de Presságio.",
                [
                    ("Presságio", "Nível 3", "Rola d20s após Descanso Longo para substituir jogadas de criaturas."),
                    ("Adivinho Experiente", "Nível 6", "Recupera espaço de magia ao conjurar magia de Adivinhação de 2º+ círculo."),
                    ("Terceiro Olho", "Nível 10", "Ganha sentido mágico especial (Visão no Escuro, Visão Verdadeira, etc.)."),
                    ("Presságio Maior", "Nível 14", "Rola 3 dados de Presságio em vez de 2."),
                ],
            ),
            (
                "Evocador",
                "Molde energia elemental e explosiva poupando aliados e maximizando dano.",
                [
                    ("Esculpir Magias", "Nível 3", "Protege aliados (1 + círculo da magia) de efeitos de área de Evocação."),
                    ("Truques Potentes", "Nível 6", "Alvos que passarem em salvaguarda contra truque de Evocação sofrem metade do dano."),
                    ("Evocação Empoderada", "Nível 10", "Soma mod. Inteligência a uma jogada de dano de magia de Evocação."),
                    ("Evocação Supremas / Overchannel", "Nível 14", "Maximiza dano de magia de 1º a 5º círculo."),
                ],
            ),
            (
                "Ilusionista",
                "Tece ilusões mais convincentes, maleáveis e tangíveis.",
                [
                    ("Ilusão Melhorada", "Nível 3", "Aprimora truques e magias de ilusão (sem componentes ou com efeitos extras)."),
                    ("Ilusão Maleável", "Nível 6", "Altera ilusão em andamento com ação."),
                    ("Ilusão Dupla", "Nível 10", "Estende efeito de ilusão a uma segunda criatura/área."),
                    ("Realidade Ilusória", "Nível 14", "Torna parte de uma ilusão real por 1 minuto."),
                ],
            ),
        ],
    },
    {
        "nome": "Monge 5.5",
        "descricao": (
            "Artista marcial disciplinado baseado em Destreza e Sabedoria, com "
            "Artes Marciais, Foco de Ki/Disciplina, Defesa sem Armadura e Defletir Ataques."
        ),
        "dado_vida": "d8",
        "salvaguardas_padrao": "FOR,DES",
        "caracteristicas": [
            {
                "titulo": "Artes Marciais",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Sem armadura ou escudo: pode usar Destreza em ataques/dano "
                    "desarmados e armas de Monge, usa dado de Artes Marciais (d6 "
                    "inicial; cresce nos níveis) e faz golpe desarmado como Ação "
                    "Bônus."
                ),
            },
            {
                "titulo": "Defesa sem Armadura",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Sem armadura ou escudo, CA base = 10 + mod. Destreza + mod. "
                    "Sabedoria."
                ),
            },
            {
                "titulo": "Foco",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Pontos de Foco (igual ao nível de Monge; recuperam em "
                    "Descanso Curto ou Longo) alimentam Rajada de Golpes, Defesa "
                    "Paciente e Passo do Vento."
                ),
            },
            {
                "titulo": "Movimento sem Armadura",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Deslocamento aumenta sem armadura/escudo (cresce ao longo dos "
                    "níveis; permite andar sobre líquidos/paredes no 9º nível)."
                ),
            },
            {
                "titulo": "Defletir Ataques",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Usa Reação para reduzir dano de ataque que o atinja e pode "
                    "gastar Foco para redirecionar/contra-atacar."
                ),
            },
            {
                "titulo": "Subclasse de Monge",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Escolhe entre Combatente dos Elementos, Combatente da Mão "
                    "Espalmada, Combatente da Misericórdia ou Combatente das "
                    "Sombras."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Adquire Aumento no Valor de Atributo ou talento elegível "
                    "(repete-se nos níveis 8, 12 e 16)."
                ),
            },
            {
                "titulo": "Ataque Extra",
                "nivel_obtido": "Nível 5",
                "descricao": "Ataca duas vezes ao executar a ação Atacar no seu turno.",
            },
            {
                "titulo": "Golpes Empoderados",
                "nivel_obtido": "Nível 6",
                "descricao": (
                    "Ataques desarmados podem causar dano Energético além do "
                    "Contundente normal."
                ),
            },
            {
                "titulo": "Evasão",
                "nivel_obtido": "Nível 7",
                "descricao": (
                    "Em salvaguarda de Destreza para metade do dano, sem dano em "
                    "sucesso e metade em falha."
                ),
            },
            {
                "titulo": "Mente Disciplinada",
                "nivel_obtido": "Nível 10",
                "descricao": (
                    "Proficiência em todas as salvaguardas e pode gastar Foco para "
                    "repetir salvaguarda falha."
                ),
            },
            {
                "titulo": "Autoaperfeiçoamento",
                "nivel_obtido": "Nível 13",
                "descricao": (
                    "Ao rolar Iniciativa sem Pontos de Foco, recupera 4 pontos."
                ),
            },
            {
                "titulo": "Corpo Vazio",
                "nivel_obtido": "Nível 18",
                "descricao": (
                    "Gasta Pontos de Foco para ganhar condição Invisível e "
                    "Resistência a quase todos os danos por 1 minuto."
                ),
            },
            {
                "titulo": "Dádiva Épica",
                "nivel_obtido": "Nível 19",
                "descricao": "Adquire um talento de Dádiva Épica ou outro elegível.",
            },
            {
                "titulo": "Eu Superior",
                "nivel_obtido": "Nível 20",
                "descricao": (
                    "Ao rolar Iniciativa, recupera Pontos de Foco até ter 4 se "
                    "tiver menos que isso."
                ),
            },
        ],
        "subclasses": [
            (
                "Combatente dos Elementos",
                "Canaliza poder elemental em golpes com alcance, empuxo e aura.",
                [
                    ("Manipulação Elemental", "Nível 3", "Golpes ganham alcance elemental, dano elemental e efeitos de empurrar/puxar."),
                    ("Surto Elemental", "Nível 6", "Aprimora mobilidade/voo e ataques elementais com Foco."),
                    ("Passos Elementais", "Nível 11", "Ganha Deslocamento de Voo e de Natação usando energia elemental."),
                    ("Forma Elemental", "Nível 17", "Assume forma elemental com Resistência e explosões elementais."),
                ],
            ),
            (
                "Combatente da Mão Espalmada",
                "Domina o combate desarmado com técnicas de derrubar, empurrar e golpes vitais.",
                [
                    ("Técnica da Mão Espalmada", "Nível 3", "Rajada de Golpes pode derrubar, empurrar ou impedir Reações do alvo."),
                    ("Integridade Corporal", "Nível 6", "Usa ação para recuperar PV iguais a 3x o nível de Monge (1x/Descanso Longo)."),
                    ("Golpe de Tranquilidade", "Nível 11", "Ganha efeito protetor semelhante a Santuário."),
                    ("Palma Vibratória", "Nível 17", "Gasta Foco para criar vibrações letais capazes de causar dano massivo."),
                ],
            ),
            (
                "Combatente da Misericórdia",
                "Usa máscara e toque marcial para curar aliados ou infligir dano necrótico/condições.",
                [
                    ("Mãos Curativas e Mãos Nocivas", "Nível 3", "Gasta Foco para curar ou causar dano Necrótico extra em ataque desarmado."),
                    ("Médico de Batalha", "Nível 6", "Aprimora cura e pode remover condições com Mãos Curativas."),
                    ("Toque do Médico", "Nível 11", "Mãos Nocivas podem impor condição Envenenado sem salvaguarda."),
                    ("Mão Suprema", "Nível 17", "Aprimora cura e dano/efeitos de toque em níveis altos."),
                ],
            ),
            (
                "Combatente das Sombras",
                "Usa escuridão, teleporte entre sombras e furtividade marcial.",
                [
                    ("Artes das Sombras", "Nível 3", "Conjura Escuridão com Foco e enxerga dentro dela."),
                    ("Passos das Sombras", "Nível 6", "Teleporta de sombra para sombra como Ação Bônus com Vantagem no ataque."),
                    ("Manto das Sombras", "Nível 11", "Envolve-se em sombras para ganhar Invisibilidade."),
                    ("Sombra do Assassino", "Nível 17", "Aprimora golpes furtivos e ataques de sombra."),
                ],
            ),
        ],
    },
    {
        "nome": "Paladino 5.5",
        "descricao": (
            "Guerreiro sagrado baseado em Força e Carisma, com Imposição das "
            "Mãos, Golpe Divino, Aura de Proteção e Juramentos Sagrados."
        ),
        "dado_vida": "d10",
        "salvaguardas_padrao": "SAB,CAR",
        "caracteristicas": [
            {
                "titulo": "Imposição das Mãos",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Reserva de cura igual a 5x o nível de Paladino (recupera em "
                    "Descanso Longo) usada como Ação Bônus para curar ou gastar "
                    "5 pontos para remover Envenenado."
                ),
            },
            {
                "titulo": "Conjuração",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Conjura magias de Paladino usando Carisma e Símbolo Sagrado "
                    "como Foco; prepara magias de 1º círculo ou superior conforme a "
                    "tabela."
                ),
            },
            {
                "titulo": "Maestria em Arma",
                "nivel_obtido": "Nível 1",
                "descricao": (
                    "Usa propriedades de maestria com 2 tipos de armas (pode trocar "
                    "1 por Descanso Longo)."
                ),
            },
            {
                "titulo": "Estilo de Luta",
                "nivel_obtido": "Nível 2",
                "descricao": "Adquire um talento de Estilo de Luta à sua escolha."
            },
            {
                "titulo": "Golpe Divino",
                "nivel_obtido": "Nível 2",
                "descricao": (
                    "Mantém Golpe Divino preparada e pode conjurá-la 1x/turno sem "
                    "gastar espaço de magia (1x/Descanso Longo) ao acertar ataque "
                    "com arma."
                ),
            },
            {
                "titulo": "Subclasse de Paladino",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Escolhe entre Juramento dos Anciões, Juramento da Devoção, "
                    "Juramento da Glória ou Juramento da Vingança."
                ),
            },
            {
                "titulo": "Canalizar Divindade",
                "nivel_obtido": "Nível 3",
                "descricao": (
                    "Usa energia divina para efeitos do Juramento e Divino Sentido "
                    "(2 usos; aumenta em níveis superiores)."
                ),
            },
            {
                "titulo": "Aumento no Valor de Atributo",
                "nivel_obtido": "Nível 4",
                "descricao": (
                    "Adquire Aumento no Valor de Atributo ou talento elegível "
                    "(repete-se nos níveis 8, 12 e 16)."
                ),
            },
            {
                "titulo": "Ataque Extra",
                "nivel_obtido": "Nível 5",
                "descricao": "Ataca duas vezes ao executar a ação Atacar no seu turno.",
            },
            {
                "titulo": "Corcel Fiel",
                "nivel_obtido": "Nível 5",
                "descricao": (
                    "Mantém Encontrar Corcel preparada e pode conjurá-la 1x por "
                    "Descanso Longo sem gastar espaço."
                ),
            },
            {
                "titulo": "Aura de Proteção",
                "nivel_obtido": "Nível 6",
                "descricao": (
                    "Você e aliados a até 3m (9m no 18º nível) somam seu "
                    "modificador de Carisma (mín. +1) às salvaguardas enquanto "
                    "você não estiver Incapacitado."
                ),
            },
            {
                "titulo": "Aura de Coragem",
                "nivel_obtido": "Nível 10",
                "descricao": (
                    "Você e aliados na Aura de Proteção têm Imunidade a "
                    "Amedrontado."
                ),
            },
            {
                "titulo": "Golpes Radiantes",
                "nivel_obtido": "Nível 11",
                "descricao": (
                    "Ataques com arma corpo a corpo ou desarmados causam +1d8 de "
                    "dano Radiante extra automaticamente."
                ),
            },
            {
                "titulo": "Toque Restaurador",
                "nivel_obtido": "Nível 14",
                "descricao": (
                    "Ao usar Imposição das Mãos, pode encerrar condições como "
                    "Cego, Surdo, Paralisado ou Atordoado."
                ),
            },
            {
                "titulo": "Dádiva Épica",
                "nivel_obtido": "Nível 19",
                "descricao": "Adquire um talento de Dádiva Épica ou outro elegível.",
            },
        ],
        "subclasses": [
            (
                "Juramento dos Anciões",
                "Preserva luz, vida e natureza com aura de resistência a magia e ira da natureza.",
                [
                    ("Magias do Juramento dos Anciões", "Nível 3", "Magias da natureza/proteção sempre preparadas."),
                    ("Ira da Natureza", "Nível 3", "Canalizar Divindade prende inimigos com vinhas espectrais."),
                    ("Aura de Proteção Contra Magia", "Nível 7", "Aliados próximos ganham Resistência a dano de magias."),
                    ("Sentinela Imortal", "Nível 15", "Ao cair a 0 PV, pode ficar com 1 PV (1x/Descanso Longo) e ganha benefícios."),
                    ("Ancião Supremo", "Nível 20", "Assume forma de guardião antigo com cura contínua e magias como Ação Bônus."),
                ],
            ),
            (
                "Juramento da Devoção",
                "Segue ideais de honra, justiça e luz sagrada.",
                [
                    ("Magias do Juramento da Devoção", "Nível 3", "Magias sagradas/protetoras sempre preparadas."),
                    ("Arma Sagrada", "Nível 3", "Canalizar Divindade imbuí arma com dano Radiante e bônus de ataque."),
                    ("Aura de Devoção", "Nível 7", "Aliados próximos são imunes à condição Enfeitiçado."),
                    ("Pureza do Espírito", "Nível 15", "Proteção contra magia/efeitos sobrenaturais."),
                    ("Avatar Sagrado", "Nível 20", "Emite luz solar e ganha vantagens sagradas por 10 minutos."),
                ],
            ),
            (
                "Juramento da Glória",
                "Busca feitos lendários, atletismo heróico e inspiração em combate.",
                [
                    ("Magias do Juramento da Glória", "Nível 3", "Magias de mobilidade/heroísmo sempre preparadas."),
                    ("Golpe Inspirador / Peerless Athlete", "Nível 3", "Concede PV Temporários a aliados ou Vantagem atlética."),
                    ("Aura de Alacridade", "Nível 7", "Aumenta deslocamento de você e aliados na aura."),
                    ("Defesa Gloriosa", "Nível 15", "Reação aumenta CA ou reduz dano contra aliado."),
                    ("Lenda Viva", "Nível 20", "Aprimora feitos heróicos e bônus em testes/ataques."),
                ],
            ),
            (
                "Juramento da Vingança",
                "Caça implacável contra grandes males e juramentos de retribuição.",
                [
                    ("Magias do Juramento da Vingança", "Nível 3", "Magias de perseguição/combate sempre preparadas."),
                    ("Voto de Inimizade", "Nível 3", "Canalizar Divindade concede Vantagem em ataques contra alvo escolhido."),
                    ("Vingador Implacável", "Nível 7", "Reação permite mover-se metade do deslocamento após ataque de oportunidade."),
                    ("Alma da Vingança", "Nível 15", "Reação permite contra-atacar criatura marcada quando ela ataca."),
                    ("Anjo da Vingança", "Nível 20", "Manifesta asas e aura amedrontadora por 10 minutos."),
                ],
            ),
        ],
    },
]


class Command(BaseCommand):
    help = "Popula todas as 12 classes do D&D 5.5 (2024) e suas subclasses no catálogo."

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

        for classe_data in CLASSES_55:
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
                f"{len(CLASSES_55)} classes do D&D 5.5 populadas com {total_feats} "
                f"características de classe e {total_subclasses} subclasses."
            )
        )