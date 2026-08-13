"""Regras de dias da semana e filtros da listagem de disparos.

Fica fora do app.py de proposito: sao funcoes puras (entra dado, sai dado),
o que deixa a regra facil de testar sem subir o Flask.

Os dias seguem a numeracao do Python e do APScheduler: segunda = 0 ... domingo = 6.
"""
from datetime import datetime

DIAS_CURTOS = ("seg", "ter", "qua", "qui", "sex", "sáb", "dom")
SEMANA_TODA = frozenset(range(7))
SEG_A_SEX = frozenset(range(5))

# Cada opcao do filtro de status agrupa os status que o banco guarda.
# 'Agendado' junta pending (envio unico esperando a hora) e active
# (recorrente que ja enviou e esta esperando a proxima ocorrencia).
STATUS_FILTROS = {
    "agendado": ("pending", "active"),
    "enviado": ("sent",),
    "cancelado": ("canceled",),
    "erro": ("error",),
}


def parse_dias(raw):
    """Converte '0,1,2' (ou uma lista pronta) numa lista de dias validos.

    Descarta o que nao for um dia de 0 a 6, ordena e remove repetidos, para o
    valor que vem do formulario ou do banco nunca chegar torto no agendador.
    """
    if not raw:
        return []
    partes = raw.split(",") if isinstance(raw, str) else raw
    dias = set()
    for parte in partes:
        try:
            dia = int(str(parte).strip())
        except (TypeError, ValueError):
            continue
        if 0 <= dia <= 6:
            dias.add(dia)
    return sorted(dias)


def formatar_dias(raw):
    """Texto curto dos dias para mostrar na tabela ('seg a sex', 'seg, qua')."""
    dias = parse_dias(raw)
    if not dias:
        return ""
    if set(dias) == SEMANA_TODA:
        return "todos os dias"
    if set(dias) == SEG_A_SEX:
        return "seg a sex"
    return ", ".join(DIAS_CURTOS[d] for d in dias)


def _dia_da_data(scheduled_at):
    """Dia da semana da data marcada, ou None se a data estiver ilegivel."""
    try:
        return datetime.fromisoformat(scheduled_at).weekday()
    except (TypeError, ValueError):
        return None


def dias_do_disparo(d):
    """Em quais dias da semana este disparo cai.

        once / weekly -> o dia da data marcada
        daily         -> todos
        weekdays      -> os dias escolhidos no formulario
    """
    if d.get("repeat") == "daily":
        return set(SEMANA_TODA)

    if d.get("repeat") == "weekdays":
        dias = parse_dias(d.get("weekdays"))
        if dias:
            return set(dias)
        # Disparo antigo (ou com a coluna vazia) nao pode sumir da listagem:
        # cai de volta no dia da data marcada.

    dia = _dia_da_data(d.get("scheduled_at"))
    return {dia} if dia is not None else set()


def filtrar(dispatches, status=None, dias=None):
    """Aplica os filtros da tela e devolve uma lista nova.

    status: chave de STATUS_FILTROS ('agendado', 'enviado', ...). Valor vazio
            ou desconhecido nao filtra nada — a URL pode vir editada na mao.
    dias:   lista de dias; o disparo entra se cair em pelo menos um deles.
    """
    resultado = list(dispatches)

    permitidos = STATUS_FILTROS.get(status)
    if permitidos:
        resultado = [d for d in resultado if d.get("status") in permitidos]

    dias = set(parse_dias(dias))
    if dias:
        resultado = [d for d in resultado if dias_do_disparo(d) & dias]

    return resultado
