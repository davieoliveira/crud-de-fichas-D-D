import json
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from .models import (
    Personagem, Pericia, AcaoCombate, Magia,
    Recurso, CaracteristicaClasse, CaracteristicaEspecie,
    Idioma, ItemEquipamento, MembroGrupo, RegistroLog
)
from .forms import PersonagemNovoForm

PERICIAS_PADRAO_DND = [
    ("Acrobacia", "DES"), ("Arcanismo", "INT"), ("Atletismo", "FOR"),
    ("Atuação", "CAR"), ("Enganação", "CAR"), ("Furtividade", "DES"),
    ("História", "INT"), ("Intimidação", "CAR"), ("Intuição", "SAB"),
    ("Investigação", "INT"), ("Lidar com Animais", "SAB"), ("Medicina", "SAB"),
    ("Natureza", "INT"), ("Percepção", "SAB"), ("Persuasão", "CAR"),
    ("Prestidigitação", "DES"), ("Religião", "INT"), ("Sobrevivência", "SAB"),
]

def lista_personagens(request):
    personagens = Personagem.objects.all().order_by('-atualizado_em')
    return render(request, 'fichas/lista_personagens.html', {'personagens': personagens})

def criar_personagem(request):
    if request.method == 'POST':
        form = PersonagemNovoForm(request.POST, request.FILES)
        if form.is_valid():
            personagem = form.save(commit=False)
            personagem.pv_atual = personagem.pv_max
            personagem.save()
            for nome, attr in PERICIAS_PADRAO_DND:
                Pericia.objects.create(personagem=personagem, nome=nome, atributo=attr)
            Idioma.objects.create(personagem=personagem, nome="Comum", alfabeto="Comum")
            RegistroLog.objects.create(personagem=personagem, mensagem="Ficha criada no grimório.")
            return redirect('ficha_detalhe', pk=personagem.pk)
    else:
        form = PersonagemNovoForm()
    return render(request, 'fichas/criar_personagem.html', {'form': form})

def _build_salvaguardas(personagem):
    return [
        ('Força', 'FOR', personagem.mod_for + (personagem.bonus_proficiencia if personagem.save_for else 0), personagem.save_for, 'save_for'),
        ('Destreza', 'DES', personagem.mod_des + (personagem.bonus_proficiencia if personagem.save_des else 0), personagem.save_des, 'save_des'),
        ('Constituição', 'CON', personagem.mod_con + (personagem.bonus_proficiencia if personagem.save_con else 0), personagem.save_con, 'save_con'),
        ('Inteligência', 'INT', personagem.mod_int + (personagem.bonus_proficiencia if personagem.save_int else 0), personagem.save_int, 'save_int'),
        ('Sabedoria', 'SAB', personagem.mod_sab + (personagem.bonus_proficiencia if personagem.save_sab else 0), personagem.save_sab, 'save_sab'),
        ('Carisma', 'CAR', personagem.mod_car + (personagem.bonus_proficiencia if personagem.save_car else 0), personagem.save_car, 'save_car'),
    ]

def ficha_detalhe(request, pk):
    personagem = get_object_or_404(Personagem, pk=pk)
    return render(request, 'fichas/ficha.html', {
        'p': personagem,
        'salvaguardas': _build_salvaguardas(personagem),
        'edit_mode': False,
    })

def editar_personagem(request, pk):
    personagem = get_object_or_404(Personagem, pk=pk)
    return render(request, 'fichas/ficha.html', {
        'p': personagem,
        'salvaguardas': _build_salvaguardas(personagem),
        'edit_mode': True,
    })

def excluir_personagem(request, pk):
    personagem = get_object_or_404(Personagem, pk=pk)
    if request.method == 'POST':
        personagem.delete()
        return redirect('lista_personagens')
    return render(request, 'fichas/confirmar_exclusao.html', {'p': personagem})


# --- APIs INLINE E MODAIS (CRUD EM TEMPO REAL) ---

@require_POST
def api_salvar_geral(request, pk):
    personagem = get_object_or_404(Personagem, pk=pk)
    data = json.loads(request.body)

    campos_texto = [
        'titulo_campanha', 'ato_campanha', 'eyebrow', 'nome', 'subtitulo',
        'raca', 'classe_nivel', 'antecedente', 'alinhamento', 'deslocamento'
    ]
    campos_int = [
        'nivel', 'pv_atual', 'pv_max', 'pv_temp', 'ca', 'iniciativa_bonus',
        'forca', 'destreza', 'constituicao', 'inteligencia', 'sabedoria', 'carisma',
        'moeda_pc', 'moeda_pp', 'moeda_pe', 'moeda_po', 'moeda_pl'
    ]

    for c in campos_texto:
        if c in data:
            setattr(personagem, c, str(data[c]).strip())

    for c in campos_int:
        if c in data and data[c] != '':
            setattr(personagem, c, int(data[c]))

    personagem.save()
    RegistroLog.objects.create(personagem=personagem, mensagem="Alterações da ficha salvas.")
    return JsonResponse({
        'status': 'ok',
        'bonus_proficiencia': personagem.bonus_proficiencia,
        'mods': {
            'forca': personagem.mod_for,
            'destreza': personagem.mod_des,
            'constituicao': personagem.mod_con,
            'inteligencia': personagem.mod_int,
            'sabedoria': personagem.mod_sab,
            'carisma': personagem.mod_car,
        },
        'total_em_po': personagem.total_em_po,
        'percentual_pv': personagem.percentual_pv,
    })

@require_POST
def api_foto_personagem(request, pk):
    personagem = get_object_or_404(Personagem, pk=pk)
    acao = request.POST.get('acao', 'salvar')

    if acao == 'excluir':
        if personagem.retrato:
            personagem.retrato.delete(save=False)
        personagem.retrato = None
        personagem.retrato_url = ''
        personagem.save()
        return JsonResponse({'status': 'ok', 'imagem_url': ''})

    if 'retrato' in request.FILES:
        if personagem.retrato:
            personagem.retrato.delete(save=False)
        personagem.retrato = request.FILES['retrato']
        personagem.retrato_url = ''
    elif 'retrato_url' in request.POST:
        url = request.POST.get('retrato_url', '').strip()
        if url:
            if personagem.retrato:
                personagem.retrato.delete(save=False)
                personagem.retrato = None
            personagem.retrato_url = url

    personagem.save()
    return JsonResponse({'status': 'ok', 'imagem_url': personagem.imagem_ativa or ''})

@require_POST
def api_atualizar_pv(request, pk):
    personagem = get_object_or_404(Personagem, pk=pk)
    data = json.loads(request.body)
    delta = int(data.get('delta', 0))
    personagem.pv_atual = max(0, min(personagem.pv_max, personagem.pv_atual + delta))
    personagem.save()
    acao = f"Curado em +{delta} PV" if delta > 0 else f"Sofreu {abs(delta)} de dano"
    RegistroLog.objects.create(personagem=personagem, mensagem=f"{acao} ({personagem.pv_atual}/{personagem.pv_max} PV).")
    return JsonResponse({
        'pv_atual': personagem.pv_atual,
        'pv_max': personagem.pv_max,
        'percentual': personagem.percentual_pv
    })

@require_POST
def api_toggle_salvaguarda(request, pk):
    personagem = get_object_or_404(Personagem, pk=pk)
    data = json.loads(request.body)
    campo = data.get('campo')
    mapa = {
        'save_for': ('FOR', personagem.mod_for),
        'save_des': ('DES', personagem.mod_des),
        'save_con': ('CON', personagem.mod_con),
        'save_int': ('INT', personagem.mod_int),
        'save_sab': ('SAB', personagem.mod_sab),
        'save_car': ('CAR', personagem.mod_car),
    }
    if campo not in mapa:
        return JsonResponse({'error': 'Campo inválido'}, status=400)
    novo_valor = not getattr(personagem, campo)
    setattr(personagem, campo, novo_valor)
    personagem.save()
    _, mod = mapa[campo]
    bonus = mod + (personagem.bonus_proficiencia if novo_valor else 0)
    return JsonResponse({'proficiente': novo_valor, 'bonus': bonus})

@require_POST
def api_toggle_pericia(request, pk, pericia_id):
    pericia = get_object_or_404(Pericia, pk=pericia_id, personagem_id=pk)
    pericia.proficiente = not pericia.proficiente
    pericia.save()
    return JsonResponse({'proficiente': pericia.proficiente, 'bonus': pericia.bonus})

@require_POST
def api_item_crud(request, pk, tipo):
    personagem = get_object_or_404(Personagem, pk=pk)
    data = json.loads(request.body)
    operacao = data.get('operacao')  # 'criar', 'editar', 'excluir'
    item_id = data.get('id')

    if tipo == 'acao':
        if operacao == 'excluir':
            get_object_or_404(AcaoCombate, pk=item_id, personagem=personagem).delete()
            return JsonResponse({'status': 'ok'})
        obj = get_object_or_404(AcaoCombate, pk=item_id, personagem=personagem) if operacao == 'editar' else AcaoCombate(personagem=personagem)
        obj.simbolo = data.get('simbolo') or '⚔'
        obj.nome = data.get('nome', '')
        obj.descricao = data.get('descricao', '')
        obj.formula_dado = data.get('formula_dado') or '1d20'
        obj.save()

    elif tipo == 'magia':
        if operacao == 'excluir':
            get_object_or_404(Magia, pk=item_id, personagem=personagem).delete()
            return JsonResponse({'status': 'ok'})
        obj = get_object_or_404(Magia, pk=item_id, personagem=personagem) if operacao == 'editar' else Magia(personagem=personagem)
        obj.nome = data.get('nome', '')
        obj.nivel = int(data.get('nivel', 0))
        obj.escola = data.get('escola', 'Adivinhação')
        obj.tempo_conjuracao = data.get('tempo_conjuracao', '1 Ação')
        obj.alcance = data.get('alcance', '18m')
        obj.descricao = data.get('descricao', '')
        obj.save()

    elif tipo == 'car_classe':
        if operacao == 'excluir':
            get_object_or_404(CaracteristicaClasse, pk=item_id, personagem=personagem).delete()
            return JsonResponse({'status': 'ok'})
        obj = get_object_or_404(CaracteristicaClasse, pk=item_id, personagem=personagem) if operacao == 'editar' else CaracteristicaClasse(personagem=personagem)
        obj.titulo = data.get('titulo', '')
        obj.nivel_obtido = data.get('nivel_obtido', 'Nível 1')
        obj.descricao = data.get('descricao', '')
        obj.save()

    elif tipo == 'car_especie':
        if operacao == 'excluir':
            get_object_or_404(CaracteristicaEspecie, pk=item_id, personagem=personagem).delete()
            return JsonResponse({'status': 'ok'})
        obj = get_object_or_404(CaracteristicaEspecie, pk=item_id, personagem=personagem) if operacao == 'editar' else CaracteristicaEspecie(personagem=personagem)
        obj.titulo = data.get('titulo', '')
        obj.descricao = data.get('descricao', '')
        obj.save()

    elif tipo == 'idioma':
        if operacao == 'excluir':
            get_object_or_404(Idioma, pk=item_id, personagem=personagem).delete()
            return JsonResponse({'status': 'ok'})
        obj = get_object_or_404(Idioma, pk=item_id, personagem=personagem) if operacao == 'editar' else Idioma(personagem=personagem)
        obj.nome = data.get('nome', '')
        obj.alfabeto = data.get('alfabeto', 'Comum')
        obj.observacao = data.get('observacao', '')
        obj.save()

    elif tipo == 'item':
        if operacao == 'excluir':
            get_object_or_404(ItemEquipamento, pk=item_id, personagem=personagem).delete()
            return JsonResponse({'status': 'ok'})
        obj = get_object_or_404(ItemEquipamento, pk=item_id, personagem=personagem) if operacao == 'editar' else ItemEquipamento(personagem=personagem)
        obj.nome = data.get('nome', '')
        obj.quantidade = int(data.get('quantidade', 1))
        obj.peso = data.get('peso', '')
        obj.detalhes = data.get('detalhes', '')
        obj.save()

    elif tipo == 'recurso':
        if operacao == 'excluir':
            get_object_or_404(Recurso, pk=item_id, personagem=personagem).delete()
            return JsonResponse({'status': 'ok'})
        obj = get_object_or_404(Recurso, pk=item_id, personagem=personagem) if operacao == 'editar' else Recurso(personagem=personagem)
        obj.nome = data.get('nome', '')
        obj.atual = int(data.get('atual', 1))
        obj.maximo = int(data.get('maximo', 1))
        obj.descricao_extra = data.get('descricao_extra', '')
        obj.save()

    return JsonResponse({'status': 'ok', 'id': obj.id})

@require_POST
def api_registrar_log(request, pk):
    personagem = get_object_or_404(Personagem, pk=pk)
    data = json.loads(request.body)
    msg = data.get('mensagem', '').strip()
    if msg:
        RegistroLog.objects.create(personagem=personagem, mensagem=msg)
    return JsonResponse({'status': 'ok'})

@require_POST
def api_limpar_logs(request, pk):
    personagem = get_object_or_404(Personagem, pk=pk)
    personagem.logs.all().delete()
    return JsonResponse({'status': 'ok'})
