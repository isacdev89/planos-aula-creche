from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import HttpResponse
from .models import PlanoSemanal, Atividade, Escola, Educadora, CAMPO_CHOICES, ASPECTO_CHOICES, DIA_SEMANA_CHOICES, FASE_CHOICES, FASE_CRECHE_CHOICES
import json


def dashboard(request):
    planos = PlanoSemanal.objects.select_related('escola').prefetch_related('educadoras', 'atividades').all()
    escolas = Escola.objects.all()
    total_planos = planos.count()
    total_atividades = Atividade.objects.count()
    context = {
        'planos': planos,
        'escolas': escolas,
        'total_planos': total_planos,
        'total_atividades': total_atividades,
    }
    return render(request, 'planejamento/dashboard.html', context)


def plano_novo(request):
    escolas = Escola.objects.all()
    educadoras = Educadora.objects.select_related('escola').all()
    context = {
        'escolas': escolas,
        'educadoras': educadoras,
        'fase_choices': FASE_CHOICES,
        'fase_creche_choices': FASE_CRECHE_CHOICES,
        'action': 'novo',
    }
    if request.method == 'POST':
        try:
            escola = get_object_or_404(Escola, pk=request.POST['escola'])
            plano = PlanoSemanal.objects.create(
                escola=escola,
                fase=request.POST['fase'],
                fase_creche=request.POST.get('fase_creche', ''),
                periodo=request.POST['periodo'],
                data_inicio=request.POST['data_inicio'],
                data_fim=request.POST['data_fim'],
                ano=request.POST.get('ano', 2025),
                projeto_desenvolvido=request.POST.get('projeto_desenvolvido', ''),
                eixos_norteadores=request.POST.get('eixos_norteadores', 'As Interações e as Brincadeiras'),
                direitos_aprendizagem=request.POST.get('direitos_aprendizagem', ''),
                gestor=request.POST.get('gestor', ''),
                pedagoga=request.POST.get('pedagoga', ''),
                apoio_pedagogico=request.POST.get('apoio_pedagogico', ''),
            )
            educ_ids = request.POST.getlist('educadoras')
            if educ_ids:
                plano.educadoras.set(Educadora.objects.filter(pk__in=educ_ids))
            messages.success(request, '🎉 Plano criado com sucesso!')
            return redirect('plano_detalhe', pk=plano.pk)
        except Exception as e:
            messages.error(request, f'Erro ao criar plano: {e}')
    return render(request, 'planejamento/plano_form.html', context)


def plano_detalhe(request, pk):
    plano = get_object_or_404(PlanoSemanal, pk=pk)
    atividades = plano.atividades.all()
    dias = {}
    for at in atividades:
        key = (at.data, at.dia_semana)
        if key not in dias:
            dias[key] = []
        dias[key].append(at)
    dias_ordenados = sorted(
        [(data, dia, ativs) for (data, dia), ativs in dias.items()],
        key=lambda x: x[0]
    )
    context = {
        'plano': plano,
        'dias_ordenados': dias_ordenados,
    }
    return render(request, 'planejamento/plano_detalhe.html', context)


def plano_editar(request, pk):
    plano = get_object_or_404(PlanoSemanal, pk=pk)
    escolas = Escola.objects.all()
    educadoras = Educadora.objects.select_related('escola').all()
    context = {
        'plano': plano,
        'escolas': escolas,
        'educadoras': educadoras,
        'fase_choices': FASE_CHOICES,
        'fase_creche_choices': FASE_CRECHE_CHOICES,
        'action': 'editar',
    }
    if request.method == 'POST':
        try:
            escola = get_object_or_404(Escola, pk=request.POST['escola'])
            plano.escola = escola
            plano.fase = request.POST['fase']
            plano.fase_creche = request.POST.get('fase_creche', '')
            plano.periodo = request.POST['periodo']
            plano.data_inicio = request.POST['data_inicio']
            plano.data_fim = request.POST['data_fim']
            plano.ano = request.POST.get('ano', 2025)
            plano.projeto_desenvolvido = request.POST.get('projeto_desenvolvido', '')
            plano.eixos_norteadores = request.POST.get('eixos_norteadores', '')
            plano.direitos_aprendizagem = request.POST.get('direitos_aprendizagem', '')
            plano.gestor = request.POST.get('gestor', '')
            plano.pedagoga = request.POST.get('pedagoga', '')
            plano.apoio_pedagogico = request.POST.get('apoio_pedagogico', '')
            plano.save()
            educ_ids = request.POST.getlist('educadoras')
            plano.educadoras.set(Educadora.objects.filter(pk__in=educ_ids))
            messages.success(request, '✏️ Plano atualizado!')
            return redirect('plano_detalhe', pk=plano.pk)
        except Exception as e:
            messages.error(request, f'Erro: {e}')
    return render(request, 'planejamento/plano_form.html', context)


def plano_excluir(request, pk):
    plano = get_object_or_404(PlanoSemanal, pk=pk)
    if request.method == 'POST':
        plano.delete()
        messages.success(request, '🗑️ Plano excluído.')
        return redirect('dashboard')
    return render(request, 'planejamento/confirmar_exclusao.html', {'plano': plano})


def atividade_nova(request, plano_pk):
    plano = get_object_or_404(PlanoSemanal, pk=plano_pk)
    context = {
        'plano': plano,
        'campo_choices': CAMPO_CHOICES,
        'aspecto_choices': ASPECTO_CHOICES,
        'dia_choices': DIA_SEMANA_CHOICES,
        'action': 'nova',
    }
    if request.method == 'POST':
        try:
            Atividade.objects.create(
                plano=plano,
                dia_semana=request.POST['dia_semana'],
                data=request.POST['data'],
                codigo_alfanumerico=request.POST.get('codigo_alfanumerico', ''),
                objetivos=request.POST['objetivos'],
                campo_experiencias=request.POST['campo_experiencias'],
                aspectos_experienciais=request.POST['aspectos_experienciais'],
                experiencias_pensadas=request.POST['experiencias_pensadas'],
                recursos=request.POST.get('recursos', ''),
                ordem=request.POST.get('ordem', 0),
            )
            messages.success(request, '🌟 Atividade adicionada!')
            return redirect('plano_detalhe', pk=plano.pk)
        except Exception as e:
            messages.error(request, f'Erro: {e}')
    return render(request, 'planejamento/atividade_form.html', context)


def atividade_editar(request, pk):
    atividade = get_object_or_404(Atividade, pk=pk)
    plano = atividade.plano
    context = {
        'atividade': atividade,
        'plano': plano,
        'campo_choices': CAMPO_CHOICES,
        'aspecto_choices': ASPECTO_CHOICES,
        'dia_choices': DIA_SEMANA_CHOICES,
        'action': 'editar',
    }
    if request.method == 'POST':
        try:
            atividade.dia_semana = request.POST['dia_semana']
            atividade.data = request.POST['data']
            atividade.codigo_alfanumerico = request.POST.get('codigo_alfanumerico', '')
            atividade.objetivos = request.POST['objetivos']
            atividade.campo_experiencias = request.POST['campo_experiencias']
            atividade.aspectos_experienciais = request.POST['aspectos_experienciais']
            atividade.experiencias_pensadas = request.POST['experiencias_pensadas']
            atividade.recursos = request.POST.get('recursos', '')
            atividade.ordem = request.POST.get('ordem', 0)
            atividade.save()
            messages.success(request, '✏️ Atividade atualizada!')
            return redirect('plano_detalhe', pk=plano.pk)
        except Exception as e:
            messages.error(request, f'Erro: {e}')
    return render(request, 'planejamento/atividade_form.html', context)


def atividade_excluir(request, pk):
    atividade = get_object_or_404(Atividade, pk=pk)
    plano_pk = atividade.plano.pk
    if request.method == 'POST':
        atividade.delete()
        messages.success(request, '🗑️ Atividade excluída.')
        return redirect('plano_detalhe', pk=plano_pk)
    return render(request, 'planejamento/confirmar_exclusao_atividade.html', {'atividade': atividade})


def escola_nova(request):
    if request.method == 'POST':
        nome = request.POST.get('nome', '').strip()
        if nome:
            escola = Escola.objects.create(nome=nome)
            messages.success(request, f'🏫 Escola "{escola.nome}" criada!')
        return redirect('dashboard')
    return render(request, 'planejamento/escola_form.html')


def educadora_nova(request):
    escolas = Escola.objects.all()
    if request.method == 'POST':
        nome = request.POST.get('nome', '').strip()
        escola_pk = request.POST.get('escola')
        if nome and escola_pk:
            escola = get_object_or_404(Escola, pk=escola_pk)
            Educadora.objects.create(nome=nome, escola=escola)
            messages.success(request, f'👩‍🏫 Educadora "{nome}" cadastrada!')
        return redirect('dashboard')
    return render(request, 'planejamento/educadora_form.html', {'escolas': escolas})


import subprocess, json, os, tempfile
from django.http import FileResponse, Http404

GERAR_DOCX_JS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'gerar_docx.js')

DIA_LABEL = {
    'segunda': 'Segunda', 'terca': 'Terça', 'quarta': 'Quarta',
    'quinta': 'Quinta', 'sexta': 'Sexta', 'sabado': 'Sábado',
}
CAMPO_LABEL = dict(CAMPO_CHOICES)
ASPECTO_LABEL = dict(ASPECTO_CHOICES)


def plano_exportar_docx(request, pk):
    plano = get_object_or_404(PlanoSemanal, pk=pk)
    atividades = plano.atividades.order_by('data', 'ordem')

    maternal_map = {
        'maternal_i': 'Maternal I (X)   Maternal II (   )   Maternal III (   )',
        'maternal_ii': 'Maternal I (   )   Maternal II (X)   Maternal III (   )',
        'maternal_iii': 'Maternal I (   )   Maternal II (   )   Maternal III (X)',
    }
    periodo_map = {'1': '1º Período (X)   2º Período (   )', '2': '1º Período (   )   2º Período (X)'}

    fase_label_map = {
        'bebes': 'Bebês e Crianças bem pequenas',
        'criancas_pequenas': 'Crianças Pequenas',
        'criancas_pre': 'Crianças pequenas',
    }

    dados = {
        'ano': plano.ano,
        'escola': plano.escola.nome,
        'fase_creche': fase_label_map.get(plano.fase, plano.get_fase_display()),
        'maternal_opcoes': maternal_map.get(plano.fase_creche, ''),
        'periodo_label': periodo_map.get(plano.periodo, ''),
        'data_inicio': plano.data_inicio.strftime('%d/%m/%Y'),
        'data_fim': plano.data_fim.strftime('%d/%m/%Y'),
        'educadoras': ', '.join(e.nome for e in plano.educadoras.all()),
        'projeto': plano.projeto_desenvolvido,
        'eixos': plano.eixos_norteadores,
        'direitos': plano.direitos_aprendizagem,
        'gestor': plano.gestor,
        'pedagoga': plano.pedagoga,
        'apoio': plano.apoio_pedagogico,
        'atividades': [
            {
                'dia_semana': at.dia_semana,
                'data_display': at.data.strftime('%d/%m/%Y'),
                'codigo': at.codigo_alfanumerico,
                'objetivos': at.objetivos,
                'campo_experiencias': CAMPO_LABEL.get(at.campo_experiencias, at.campo_experiencias),
                'aspectos_experienciais': ASPECTO_LABEL.get(at.aspectos_experienciais, at.aspectos_experienciais),
                'experiencias_pensadas': at.experiencias_pensadas,
                'recursos': at.recursos,
            }
            for at in atividades
        ]
    }

    with tempfile.NamedTemporaryFile(suffix='.json', delete=False, mode='w', encoding='utf-8') as f:
        json.dump(dados, f, ensure_ascii=False)
        json_path = f.name

    docx_path = json_path.replace('.json', '.docx')

    try:
        result = subprocess.run(
            ['node', GERAR_DOCX_JS, json_path, docx_path],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode != 0 or not os.path.exists(docx_path):
            raise Exception(f'Erro node: {result.stderr}')

        filename = f'plano_{plano.data_inicio.strftime("%d-%m-%Y")}_a_{plano.data_fim.strftime("%d-%m-%Y")}.docx'
        response = FileResponse(
            open(docx_path, 'rb'),
            content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            as_attachment=True,
            filename=filename,
        )
        return response
    except Exception as e:
        messages.error(request, f'Erro ao gerar DOCX: {e}')
        return redirect('plano_detalhe', pk=pk)
    finally:
        try:
            os.unlink(json_path)
        except Exception:
            pass
