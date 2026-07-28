from django.db import models


FASE_CHOICES = [
    ('bebes', 'Bebês'),
    ('criancas_pequenas', 'Crianças Pequenas'),
    ('criancas_pre', 'Pré-Escola'),
]

FASE_CRECHE_CHOICES = [
    ('maternal_i', 'Maternal I'),
    ('maternal_ii', 'Maternal II'),
    ('maternal_iii', 'Maternal III'),
]

PERIODO_CHOICES = [
    ('1', '1º Período'),
    ('2', '2º Período'),
]

CAMPO_CHOICES = [
    ('corpo_gestos', 'Corpo, Gestos e Movimentos'),
    ('escuta_fala', 'Escuta, Fala, Pensamento e Imaginação'),
    ('tracos_sons', 'Traços, Sons, Cores e Formas'),
    ('espacos_tempos', 'Espaços, Tempos, Quantidades, Relações e Transformações'),
    ('o_eu_outro', 'O Eu, o Outro e o Nós'),
]

ASPECTO_CHOICES = [
    ('combinacao_linguagens', 'Combinação de linguagens visual/falada/escrita'),
    ('experiencia_corporal', 'Experiência Corporal'),
    ('experiencias_expressivas', 'Experiências expressivas'),
    ('expressao_falada', 'Expressão falada'),
    ('expressao_musical', 'Expressão musical'),
    ('expressao_plastica', 'Expressão plástica'),
    ('expressao_visual_escrita', 'Expressão visual e escrita'),
    ('exploracao_conhecimento', 'Exploração e conhecimento de mundo'),
    ('medir_quantificar', 'Medir e quantificar'),
]

DIA_SEMANA_CHOICES = [
    ('segunda', 'Segunda-feira'),
    ('terca', 'Terça-feira'),
    ('quarta', 'Quarta-feira'),
    ('quinta', 'Quinta-feira'),
    ('sexta', 'Sexta-feira'),
    ('sabado', 'Sábado'),
]


class Escola(models.Model):
    nome = models.CharField(max_length=200)
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nome

    class Meta:
        verbose_name = 'Escola'
        verbose_name_plural = 'Escolas'


class Educadora(models.Model):
    nome = models.CharField(max_length=100)
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='educadoras')

    def __str__(self):
        return self.nome

    class Meta:
        verbose_name = 'Educadora'
        verbose_name_plural = 'Educadoras'


class PlanoSemanal(models.Model):
    escola = models.ForeignKey(Escola, on_delete=models.CASCADE, related_name='planos')
    educadoras = models.ManyToManyField(Educadora, related_name='planos', blank=True)

    fase = models.CharField(max_length=30, choices=FASE_CHOICES)
    fase_creche = models.CharField(max_length=30, choices=FASE_CRECHE_CHOICES, blank=True)
    periodo = models.CharField(max_length=2, choices=PERIODO_CHOICES)

    data_inicio = models.DateField()
    data_fim = models.DateField()
    ano = models.IntegerField(default=2025)

    projeto_desenvolvido = models.CharField(max_length=200, blank=True)
    eixos_norteadores = models.CharField(max_length=100, default='As Interações e as Brincadeiras')
    direitos_aprendizagem = models.CharField(max_length=500, blank=True, help_text='Ex: Conviver, Brincar, Participar')

    gestor = models.CharField(max_length=100, blank=True)
    pedagoga = models.CharField(max_length=100, blank=True)
    apoio_pedagogico = models.CharField(max_length=200, blank=True)

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Plano {self.data_inicio} a {self.data_fim} — {self.escola}"

    class Meta:
        verbose_name = 'Plano Semanal'
        verbose_name_plural = 'Planos Semanais'
        ordering = ['-data_inicio']


class Atividade(models.Model):
    plano = models.ForeignKey(PlanoSemanal, on_delete=models.CASCADE, related_name='atividades')
    dia_semana = models.CharField(max_length=10, choices=DIA_SEMANA_CHOICES)
    data = models.DateField()

    codigo_alfanumerico = models.CharField(max_length=20, blank=True)
    objetivos = models.TextField()
    campo_experiencias = models.CharField(max_length=50, choices=CAMPO_CHOICES)
    aspectos_experienciais = models.CharField(max_length=50, choices=ASPECTO_CHOICES)
    experiencias_pensadas = models.TextField()
    recursos = models.TextField(blank=True)

    ordem = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.get_dia_semana_display()} — {self.codigo_alfanumerico}"

    class Meta:
        verbose_name = 'Atividade'
        verbose_name_plural = 'Atividades'
        ordering = ['data', 'ordem']
