import json
from functools import wraps
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from .models import (
    PerfilUsuario, Campanha,
    EspecieModelo, TracoEspecieModelo,
    ClasseModelo, CaracteristicaClasseModelo,
    SubclasseModelo, CaracteristicaSubclasseModelo,
    Personagem, Pericia, AcaoCombate, Magia,
    Recurso, CaracteristicaClasse, CaracteristicaEspecie,
    Idioma, ItemEquipamento, MembroGrupo, RegistroLog
)
from .forms import PersonagemNovoForm, CadastroUsuarioForm, CampanhaForm

PERICIAS_PADRAO_DND = [
    ("Acrobacia", "DES"), ("Arcanismo", "INT"), ("Atletismo", "FOR"),
    ("Atuação", "CAR"), ("Enganação", "CAR"), ("Furtividade", "DES"),
    ("História", "INT"), ("Intimidação", "CAR"), ("Intuição", "SAB"),
    ("Investigação", "INT"), ("Lidar com Animais", "SAB"), ("Medicina", "SAB"),
    ("Natureza", "INT"), ("Percepção", "SAB"), ("Persuasão", "CAR"),
    ("Prestidigitação", "DES"), ("Religião", "INT"), ("Sobrevivência", "SAB"),
]


def _get_perfil(user):
    perfil, _ = PerfilUsuario.objects.get_or_create(
        user=user,
        defaults={'papel': PerfilUsuario.PAPEL_MESTRE if user.is_superuser else PerfilUsuario.PAPEL_JOGADOR}
    )
    return perfil


def _usuario_is_mestre(user):
    if not user.is_authenticated:
        return False
    return _get_perfil(user).is_mestre


def _pode_gerenciar_personagem(user, personagem):
    if not user.is_authenticated:
        return False
    if _usuario_is_mestre(user):
        return True
    return personagem.jogador_id == user.id


def _get_personagem_autorizado(user, pk):
    personagem = get_object_or_404(Personagem, pk=pk)
    if not _pode_gerenciar_personagem(user, personagem):
        raise PermissionDenied("Você não tem permissão para acessar ou editar esta ficha.")
    return personagem


def mestre_required(view_func):
    @wraps(view_func)
    @login_required
    def _wrapped(request, *args, **kwargs):
        if not _usuario_is_mestre(request.user):
            messages.error(request, "Acesso restrito a Mestres.")
            return redirect('lista_personagens')
        return view_func(request, *args, **kwargs)
    return _wrapped


# --- FUNÇÕES DE APLICAÇÃO AUTOMÁTICA DO CATÁLOGO NA FICHA ---

def aplicar_especie_na_ficha(personagem, especie, substituir_anteriores=True):
    """Insere os traços e deslocamento da espécie selecionada na ficha."""
    if not especie:
        return
    personagem.especie_modelo = especie
    personagem.raca = especie.nome
    if especie.deslocamento_padrao:
        personagem.deslocamento = especie.deslocamento_padrao
    personagem.save()

    if substituir_anteriores:
        personagem.caracteristicas_especie.filter(origem_catalogo='ESPECIE').delete()

    for traco in especie.tracos.all():
        CaracteristicaEspecie.objects.create(
            personagem=personagem,
            titulo=traco.titulo,
            descricao=traco.descricao,
            origem_catalogo='ESPECIE',
        )


def aplicar_classe_e_subclasse_na_ficha(personagem, classe=None, subclasse=None, substituir_anteriores=True):
    """Insere automaticamente características de classe e subclasse, salvaguardas e rótulo na ficha."""
    if subclasse and not classe:
        classe = subclasse.classe

    if classe:
        personagem.classe_modelo = classe
        # Aplica salvaguardas padrão configuradas pelo mestre na classe
        if classe.salvaguardas_padrao:
            siglas = {s.strip().upper() for s in classe.salvaguardas_padrao.split(',') if s.strip()}
            mapa_saves = {
                'FOR': 'save_for',
                'DES': 'save_des',
                'CON': 'save_con',
                'INT': 'save_int',
                'SAB': 'save_sab',
                'CAR': 'save_car',
            }
            for sigla, campo in mapa_saves.items():
                setattr(personagem, campo, sigla in siglas)

    if subclasse and classe and subclasse.classe_id == classe.id:
        personagem.subclasse_modelo = subclasse
    elif not subclasse:
        personagem.subclasse_modelo = None

    # Atualiza o texto formatado de Classe & Nível
    if personagem.classe_modelo:
        if personagem.subclasse_modelo:
            personagem.classe_nivel = f"{personagem.classe_modelo.nome} ({personagem.subclasse_modelo.nome}) {personagem.nivel}"
        else:
            personagem.classe_nivel = f"{personagem.classe_modelo.nome} {personagem.nivel}"

    personagem.save()

    if substituir_anteriores:
        personagem.caracteristicas_classe.filter(origem_catalogo__in=['CLASSE', 'SUBCLASSE']).delete()

    if personagem.classe_modelo:
        for car in personagem.classe_modelo.caracteristicas.all():
            CaracteristicaClasse.objects.create(
                personagem=personagem,
                titulo=car.titulo,
                nivel_obtido=car.nivel_obtido or f"{personagem.classe_modelo.nome} · Nível 1",
                descricao=car.descricao,
                origem_catalogo='CLASSE',
            )

    if personagem.subclasse_modelo:
        for sub_car in personagem.subclasse_modelo.caracteristicas.all():
            CaracteristicaClasse.objects.create(
                personagem=personagem,
                titulo=sub_car.titulo,
                nivel_obtido=sub_car.nivel_obtido or f"{personagem.subclasse_modelo.nome} · Nível 3",
                descricao=sub_car.descricao,
                origem_catalogo='SUBCLASSE',
            )


# --- AUTENTICAÇÃO ---

def login_view(request):
    if request.user.is_authenticated:
        return redirect('lista_personagens')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            _get_perfil(user)
            login(request, user)
            next_url = request.POST.get('next') or request.GET.get('next')
            if next_url:
                return redirect(next_url)
            return redirect('lista_personagens')
    else:
        form = AuthenticationForm()
    return render(request, 'fichas/login.html', {'form': form})


def cadastro_view(request):
    if request.user.is_authenticated:
        return redirect('lista_personagens')
    if request.method == 'POST':
        form = CadastroUsuarioForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Bem-vindo(a), {user.first_name or user.username}!")
            return redirect('lista_personagens')
    else:
        form = CadastroUsuarioForm()
    return render(request, 'fichas/cadastro.html', {'form': form})


@require_POST
def logout_view(request):
    logout(request)
    return redirect('login')


# --- FICHAS & PERSONAGENS ---

@login_required
def lista_personagens(request):
    is_mestre = _usuario_is_mestre(request.user)
    campanha_filtro = request.GET.get('campanha', '').strip()
    jogador_filtro = request.GET.get('jogador', '').strip()

    if is_mestre:
        personagens = Personagem.objects.select_related('jogador', 'campanha').all().order_by('-atualizado_em')
        if campanha_filtro == 'sem':
            personagens = personagens.filter(campanha__isnull=True)
        elif campanha_filtro.isdigit():
            personagens = personagens.filter(campanha_id=int(campanha_filtro))
        if jogador_filtro.isdigit():
            personagens = personagens.filter(jogador_id=int(jogador_filtro))
        campanhas_mestre = Campanha.objects.filter(mestre=request.user)
    else:
        personagens = Personagem.objects.select_related('jogador', 'campanha').filter(
            jogador=request.user
        ).order_by('-atualizado_em')
        campanhas_mestre = Campanha.objects.none()

    return render(request, 'fichas/lista_personagens.html', {
        'personagens': personagens,
        'is_mestre': is_mestre,
        'campanhas_mestre': campanhas_mestre,
        'campanha_filtro': campanha_filtro,
    })


@login_required
def criar_personagem(request):
    is_mestre = _usuario_is_mestre(request.user)
    if request.method == 'POST':
        form = PersonagemNovoForm(request.POST, request.FILES)
        if form.is_valid():
            personagem = form.save(commit=False)
            personagem.pv_atual = personagem.pv_max
            personagem.jogador = request.user
            campanha_id = request.POST.get('campanha')
            if is_mestre and campanha_id and campanha_id.isdigit():
                camp = Campanha.objects.filter(pk=int(campanha_id), mestre=request.user).first()
                if camp:
                    personagem.campanha = camp
                    personagem.titulo_campanha = camp.nome
                    personagem.ato_campanha = camp.ato_atual
            personagem.save()

            for nome, attr in PERICIAS_PADRAO_DND:
                Pericia.objects.create(personagem=personagem, nome=nome, atributo=attr)
            Idioma.objects.create(personagem=personagem, nome="Comum", alfabeto="Comum")

            # Aplica automaticamente traços da Espécie, Classe e Subclasse selecionadas
            if personagem.especie_modelo:
                aplicar_especie_na_ficha(personagem, personagem.especie_modelo, substituir_anteriores=True)
            if personagem.classe_modelo or personagem.subclasse_modelo:
                aplicar_classe_e_subclasse_na_ficha(
                    personagem,
                    classe=personagem.classe_modelo,
                    subclasse=personagem.subclasse_modelo,
                    substituir_anteriores=True
                )

            RegistroLog.objects.create(
                personagem=personagem,
                mensagem=f"Ficha criada no grimório por {request.user.username}."
            )
            return redirect('ficha_detalhe', pk=personagem.pk)
    else:
        form = PersonagemNovoForm()

    campanhas_mestre = Campanha.objects.filter(mestre=request.user) if is_mestre else Campanha.objects.none()
    especies_catalogo = EspecieModelo.objects.prefetch_related('tracos').all()
    classes_catalogo = ClasseModelo.objects.prefetch_related('caracteristicas', 'subclasses__caracteristicas').all()

    return render(request, 'fichas/criar_personagem.html', {
        'form': form,
        'is_mestre': is_mestre,
        'campanhas_mestre': campanhas_mestre,
        'especies_catalogo': especies_catalogo,
        'classes_catalogo': classes_catalogo,
    })


def _build_salvaguardas(personagem):
    return [
        ('Força', 'FOR', personagem.mod_for + (personagem.bonus_proficiencia if personagem.save_for else 0), personagem.save_for, 'save_for'),
        ('Destreza', 'DES', personagem.mod_des + (personagem.bonus_proficiencia if personagem.save_des else 0), personagem.save_des, 'save_des'),
        ('Constituição', 'CON', personagem.mod_con + (personagem.bonus_proficiencia if personagem.save_con else 0), personagem.save_con, 'save_con'),
        ('Inteligência', 'INT', personagem.mod_int + (personagem.bonus_proficiencia if personagem.save_int else 0), personagem.save_int, 'save_int'),
        ('Sabedoria', 'SAB', personagem.mod_sab + (personagem.bonus_proficiencia if personagem.save_sab else 0), personagem.save_sab, 'save_sab'),
        ('Carisma', 'CAR', personagem.mod_car + (personagem.bonus_proficiencia if personagem.save_car else 0), personagem.save_car, 'save_car'),
    ]


def _contexto_ficha(request, personagem, edit_mode):
    is_mestre = _usuario_is_mestre(request.user)
    campanhas_mestre = Campanha.objects.filter(mestre=request.user) if is_mestre else Campanha.objects.none()
    especies_catalogo = EspecieModelo.objects.prefetch_related('tracos').all()
    classes_catalogo = ClasseModelo.objects.prefetch_related('caracteristicas', 'subclasses__caracteristicas').all()
    subclasses_catalogo = SubclasseModelo.objects.select_related('classe').prefetch_related('caracteristicas').all()
    return {
        'p': personagem,
        'salvaguardas': _build_salvaguardas(personagem),
        'edit_mode': edit_mode,
        'is_mestre': is_mestre,
        'campanhas_mestre': campanhas_mestre,
        'especies_catalogo': especies_catalogo,
        'classes_catalogo': classes_catalogo,
        'subclasses_catalogo': subclasses_catalogo,
    }


@login_required
def ficha_detalhe(request, pk):
    personagem = _get_personagem_autorizado(request.user, pk)
    return render(request, 'fichas/ficha.html', _contexto_ficha(request, personagem, edit_mode=False))


@login_required
def editar_personagem(request, pk):
    personagem = _get_personagem_autorizado(request.user, pk)
    return render(request, 'fichas/ficha.html', _contexto_ficha(request, personagem, edit_mode=True))


@login_required
def excluir_personagem(request, pk):
    personagem = _get_personagem_autorizado(request.user, pk)
    if request.method == 'POST':
        personagem.delete()
        messages.success(request, f"Ficha de {personagem.nome} excluída.")
        return redirect('lista_personagens')
    return render(request, 'fichas/confirmar_exclusao.html', {'p': personagem})


@mestre_required
@require_POST
def vincular_campanha_personagem(request, pk):
    personagem = get_object_or_404(Personagem, pk=pk)
    campanha_id = request.POST.get('campanha_id', '').strip()
    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER') or ''

    if not campanha_id:
        personagem.campanha = None
        personagem.save()
        RegistroLog.objects.create(personagem=personagem, mensagem=f"Desvinculado de campanha pelo Mestre {request.user.username}.")
        messages.info(request, f"{personagem.nome} foi desvinculado de campanha.")
    else:
        campanha = get_object_or_404(Campanha, pk=campanha_id, mestre=request.user)
        personagem.campanha = campanha
        personagem.titulo_campanha = campanha.nome
        personagem.ato_campanha = campanha.ato_atual
        personagem.save()
        RegistroLog.objects.create(
            personagem=personagem,
            mensagem=f"Vinculado à campanha '{campanha.nome}' pelo Mestre {request.user.username}."
        )
        messages.success(request, f"{personagem.nome} vinculado à campanha '{campanha.nome}'.")

    if next_url:
        return redirect(next_url)
    return redirect('ficha_detalhe', pk=personagem.pk)


# --- CAMPANHAS (EXCLUSIVO MESTRE) ---

@mestre_required
def lista_campanhas(request):
    campanhas = Campanha.objects.filter(mestre=request.user).prefetch_related('personagens', 'personagens__jogador')
    return render(request, 'fichas/lista_campanhas.html', {
        'campanhas': campanhas,
        'is_mestre': True,
    })


@mestre_required
def criar_campanha(request):
    if request.method == 'POST':
        form = CampanhaForm(request.POST)
        if form.is_valid():
            campanha = form.save(commit=False)
            campanha.mestre = request.user
            campanha.save()
            messages.success(request, f"Campanha '{campanha.nome}' criada com sucesso!")
            return redirect('detalhe_campanha', pk=campanha.pk)
    else:
        form = CampanhaForm()
    return render(request, 'fichas/form_campanha.html', {
        'form': form,
        'titulo': 'Nova Campanha',
        'is_mestre': True,
    })


@mestre_required
def detalhe_campanha(request, pk):
    campanha = get_object_or_404(Campanha, pk=pk, mestre=request.user)
    fichas_vinculadas = campanha.personagens.select_related('jogador').all().order_by('nome')
    fichas_disponiveis = Personagem.objects.select_related('jogador', 'campanha').exclude(campanha=campanha).order_by('nome')
    return render(request, 'fichas/detalhe_campanha.html', {
        'campanha': campanha,
        'fichas_vinculadas': fichas_vinculadas,
        'fichas_disponiveis': fichas_disponiveis,
        'is_mestre': True,
    })


@mestre_required
def editar_campanha(request, pk):
    campanha = get_object_or_404(Campanha, pk=pk, mestre=request.user)
    if request.method == 'POST':
        form = CampanhaForm(request.POST, instance=campanha)
        if form.is_valid():
            form.save()
            messages.success(request, "Campanha atualizada.")
            return redirect('detalhe_campanha', pk=campanha.pk)
    else:
        form = CampanhaForm(instance=campanha)
    return render(request, 'fichas/form_campanha.html', {
        'form': form,
        'campanha': campanha,
        'titulo': f'Editar Campanha · {campanha.nome}',
        'is_mestre': True,
    })


@mestre_required
def excluir_campanha(request, pk):
    campanha = get_object_or_404(Campanha, pk=pk, mestre=request.user)
    if request.method == 'POST':
        nome = campanha.nome
        campanha.delete()
        messages.success(request, f"Campanha '{nome}' excluída. As fichas vinculadas foram mantidas.")
        return redirect('lista_campanhas')
    return render(request, 'fichas/confirmar_exclusao_campanha.html', {
        'campanha': campanha,
        'is_mestre': True,
    })


@mestre_required
@require_POST
def campanha_vincular_ficha(request, pk):
    campanha = get_object_or_404(Campanha, pk=pk, mestre=request.user)
    personagem_id = request.POST.get('personagem_id', '').strip()
    if personagem_id.isdigit():
        personagem = get_object_or_404(Personagem, pk=int(personagem_id))
        personagem.campanha = campanha
        personagem.titulo_campanha = campanha.nome
        personagem.ato_campanha = campanha.ato_atual
        personagem.save()
        RegistroLog.objects.create(
            personagem=personagem,
            mensagem=f"Vinculado à campanha '{campanha.nome}' pelo Mestre {request.user.username}."
        )
        messages.success(request, f"{personagem.nome} foi adicionado à campanha!")
    return redirect('detalhe_campanha', pk=campanha.pk)


@mestre_required
@require_POST
def campanha_desvincular_ficha(request, pk, personagem_pk):
    campanha = get_object_or_404(Campanha, pk=pk, mestre=request.user)
    personagem = get_object_or_404(Personagem, pk=personagem_pk, campanha=campanha)
    personagem.campanha = None
    personagem.save()
    RegistroLog.objects.create(
        personagem=personagem,
        mensagem=f"Removido da campanha '{campanha.nome}' pelo Mestre {request.user.username}."
    )
    messages.info(request, f"{personagem.nome} foi removido da campanha.")
    return redirect('detalhe_campanha', pk=campanha.pk)


# --- GERENCIAR DADOS DE FICHA (CATÁLOGO DO MESTRE: CLASSES, SUBCLASSES, ESPÉCIES) ---

@mestre_required
def gerenciar_dados_ficha(request):
    classes = ClasseModelo.objects.prefetch_related('caracteristicas', 'subclasses__caracteristicas').all()
    especies = EspecieModelo.objects.prefetch_related('tracos').all()
    return render(request, 'fichas/gerenciar_dados_ficha.html', {
        'classes': classes,
        'especies': especies,
        'is_mestre': True,
    })


@mestre_required
@require_POST
def api_catalogo_crud(request, tipo):
    data = json.loads(request.body)
    operacao = data.get('operacao')  # 'criar', 'editar', 'excluir'
    item_id = data.get('id')

    if tipo == 'classe':
        if operacao == 'excluir':
            get_object_or_404(ClasseModelo, pk=item_id).delete()
            return JsonResponse({'status': 'ok'})
        nome = data.get('nome', '').strip()
        if not nome:
            return JsonResponse({'error': 'Nome da classe é obrigatório.'}, status=400)
        obj = get_object_or_404(ClasseModelo, pk=item_id) if operacao == 'editar' else ClasseModelo(criado_por=request.user)
        obj.nome = nome
        obj.dado_vida = (data.get('dado_vida') or 'd8').strip()
        obj.salvaguardas_padrao = (data.get('salvaguardas_padrao') or '').strip().upper()
        obj.descricao = data.get('descricao', '').strip()
        obj.save()
        return JsonResponse({'status': 'ok', 'id': obj.id})

    elif tipo == 'car_classe_modelo':
        if operacao == 'excluir':
            get_object_or_404(CaracteristicaClasseModelo, pk=item_id).delete()
            return JsonResponse({'status': 'ok'})
        classe = get_object_or_404(ClasseModelo, pk=data.get('classe_id'))
        obj = get_object_or_404(CaracteristicaClasseModelo, pk=item_id) if operacao == 'editar' else CaracteristicaClasseModelo(classe=classe)
        obj.titulo = data.get('titulo', '').strip()
        obj.nivel_obtido = data.get('nivel_obtido', 'Nível 1').strip()
        obj.descricao = data.get('descricao', '').strip()
        obj.save()
        return JsonResponse({'status': 'ok', 'id': obj.id})

    elif tipo == 'subclasse':
        if operacao == 'excluir':
            get_object_or_404(SubclasseModelo, pk=item_id).delete()
            return JsonResponse({'status': 'ok'})
        classe = get_object_or_404(ClasseModelo, pk=data.get('classe_id'))
        nome = data.get('nome', '').strip()
        if not nome:
            return JsonResponse({'error': 'Nome da subclasse é obrigatório.'}, status=400)
        obj = get_object_or_404(SubclasseModelo, pk=item_id) if operacao == 'editar' else SubclasseModelo(criado_por=request.user)
        obj.classe = classe
        obj.nome = nome
        obj.descricao = data.get('descricao', '').strip()
        obj.save()
        return JsonResponse({'status': 'ok', 'id': obj.id})

    elif tipo == 'car_subclasse_modelo':
        if operacao == 'excluir':
            get_object_or_404(CaracteristicaSubclasseModelo, pk=item_id).delete()
            return JsonResponse({'status': 'ok'})
        subclasse = get_object_or_404(SubclasseModelo, pk=data.get('subclasse_id'))
        obj = get_object_or_404(CaracteristicaSubclasseModelo, pk=item_id) if operacao == 'editar' else CaracteristicaSubclasseModelo(subclasse=subclasse)
        obj.titulo = data.get('titulo', '').strip()
        obj.nivel_obtido = data.get('nivel_obtido', 'Nível 3').strip()
        obj.descricao = data.get('descricao', '').strip()
        obj.save()
        return JsonResponse({'status': 'ok', 'id': obj.id})

    elif tipo == 'especie':
        if operacao == 'excluir':
            get_object_or_404(EspecieModelo, pk=item_id).delete()
            return JsonResponse({'status': 'ok'})
        nome = data.get('nome', '').strip()
        if not nome:
            return JsonResponse({'error': 'Nome da espécie é obrigatório.'}, status=400)
        obj = get_object_or_404(EspecieModelo, pk=item_id) if operacao == 'editar' else EspecieModelo(criado_por=request.user)
        obj.nome = nome
        obj.deslocamento_padrao = (data.get('deslocamento_padrao') or '9m').strip()
        obj.descricao = data.get('descricao', '').strip()
        obj.save()
        return JsonResponse({'status': 'ok', 'id': obj.id})

    elif tipo == 'traco_especie_modelo':
        if operacao == 'excluir':
            get_object_or_404(TracoEspecieModelo, pk=item_id).delete()
            return JsonResponse({'status': 'ok'})
        especie = get_object_or_404(EspecieModelo, pk=data.get('especie_id'))
        obj = get_object_or_404(TracoEspecieModelo, pk=item_id) if operacao == 'editar' else TracoEspecieModelo(especie=especie)
        obj.titulo = data.get('titulo', '').strip()
        obj.descricao = data.get('descricao', '').strip()
        obj.save()
        return JsonResponse({'status': 'ok', 'id': obj.id})

    return JsonResponse({'error': 'Tipo inválido'}, status=400)


# --- APIs INLINE E MODAIS (CRUD EM TEMPO REAL DA FICHA) ---

@login_required
@require_POST
def api_aplicar_catalogo(request, pk):
    """Aplica automaticamente traços de espécie, classe e subclasse quando o jogador/mestre seleciona na ficha."""
    personagem = _get_personagem_autorizado(request.user, pk)
    data = json.loads(request.body)
    alvo = data.get('alvo')  # 'especie' ou 'classe_subclasse'

    if alvo == 'especie':
        especie_id = data.get('especie_id')
        if not especie_id:
            personagem.especie_modelo = None
            personagem.caracteristicas_especie.filter(origem_catalogo='ESPECIE').delete()
            personagem.save()
            return JsonResponse({'status': 'ok', 'mensagem': 'Vínculo de espécie removido.'})
        especie = get_object_or_404(EspecieModelo, pk=int(especie_id))
        aplicar_especie_na_ficha(personagem, especie, substituir_anteriores=True)
        RegistroLog.objects.create(
            personagem=personagem,
            mensagem=f"Espécie '{especie.nome}' aplicada com {especie.tracos.count()} traço(s)."
        )
        return JsonResponse({'status': 'ok', 'mensagem': f"Espécie '{especie.nome}' e seus traços aplicados!"})

    elif alvo == 'classe_subclasse':
        classe_id = data.get('classe_id')
        subclasse_id = data.get('subclasse_id')
        classe = get_object_or_404(ClasseModelo, pk=int(classe_id)) if classe_id else None
        subclasse = get_object_or_404(SubclasseModelo, pk=int(subclasse_id)) if subclasse_id else None

        if subclasse and classe and subclasse.classe_id != classe.id:
            subclasse = None

        aplicar_classe_e_subclasse_na_ficha(
            personagem,
            classe=classe,
            subclasse=subclasse,
            substituir_anteriores=True
        )
        nome_ap = classe.nome if classe else 'Nenhuma'
        if subclasse:
            nome_ap += f" ({subclasse.nome})"
        RegistroLog.objects.create(
            personagem=personagem,
            mensagem=f"Classe/Subclasse '{nome_ap}' e suas características aplicadas na ficha."
        )
        return JsonResponse({'status': 'ok', 'mensagem': f"Características de '{nome_ap}' inseridas na ficha!"})

    return JsonResponse({'error': 'Alvo inválido.'}, status=400)


@login_required
@require_POST
def api_salvar_geral(request, pk):
    personagem = _get_personagem_autorizado(request.user, pk)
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
    RegistroLog.objects.create(personagem=personagem, mensagem=f"Alterações da ficha salvas ({request.user.username}).")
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


@login_required
@require_POST
def api_foto_personagem(request, pk):
    personagem = _get_personagem_autorizado(request.user, pk)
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


@login_required
@require_POST
def api_atualizar_pv(request, pk):
    personagem = _get_personagem_autorizado(request.user, pk)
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


@login_required
@require_POST
def api_toggle_salvaguarda(request, pk):
    personagem = _get_personagem_autorizado(request.user, pk)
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


@login_required
@require_POST
def api_toggle_pericia(request, pk, pericia_id):
    personagem = _get_personagem_autorizado(request.user, pk)
    pericia = get_object_or_404(Pericia, pk=pericia_id, personagem=personagem)
    pericia.proficiente = not pericia.proficiente
    pericia.save()
    return JsonResponse({'proficiente': pericia.proficiente, 'bonus': pericia.bonus})


@login_required
@require_POST
def api_item_crud(request, pk, tipo):
    personagem = _get_personagem_autorizado(request.user, pk)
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


@login_required
@require_POST
def api_registrar_log(request, pk):
    personagem = _get_personagem_autorizado(request.user, pk)
    data = json.loads(request.body)
    msg = data.get('mensagem', '').strip()
    if msg:
        RegistroLog.objects.create(personagem=personagem, mensagem=msg)
    return JsonResponse({'status': 'ok'})


@login_required
@require_POST
def api_limpar_logs(request, pk):
    personagem = _get_personagem_autorizado(request.user, pk)
    personagem.logs.all().delete()
    return JsonResponse({'status': 'ok'})
