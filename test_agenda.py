"""Testes das regras de dias da semana e dos filtros da listagem.

Rode com:  python test_agenda.py
"""
from agenda import dias_do_disparo, filtrar, formatar_dias, parse_dias

# 2026-08-10 = segunda (0) | 2026-08-13 = quinta (3)
# 2026-08-15 = sabado (5)  | 2026-08-16 = domingo (6)


def disp(**campos):
    """Monta um disparo de mentira com os campos que o teste precisa."""
    base = {"id": 1, "status": "pending", "repeat": "once",
            "scheduled_at": "2026-08-13T09:00:00", "weekdays": None}
    base.update(campos)
    return base


CASOS = [
    # ------------------------------------------------------- parse_dias ------
    ("parse: lista simples", lambda: parse_dias("0,1,2"), [0, 1, 2]),
    ("parse: ordena e tira repetido", lambda: parse_dias("5,0,5,3"), [0, 3, 5]),
    ("parse: descarta dia fora de 0-6", lambda: parse_dias("0,9,-1,6"), [0, 6]),
    ("parse: descarta lixo", lambda: parse_dias("0,abc, ,2"), [0, 2]),
    ("parse: vazio", lambda: parse_dias(""), []),
    ("parse: None", lambda: parse_dias(None), []),
    ("parse: aceita lista pronta", lambda: parse_dias(["1", 3]), [1, 3]),

    # ---------------------------------------------------- formatar_dias ------
    ("formata: dias avulsos", lambda: formatar_dias("0,2,4"), "seg, qua, sex"),
    ("formata: seg a sex vira atalho", lambda: formatar_dias("0,1,2,3,4"), "seg a sex"),
    ("formata: semana toda", lambda: formatar_dias("0,1,2,3,4,5,6"), "todos os dias"),
    ("formata: fim de semana", lambda: formatar_dias("5,6"), "sáb, dom"),
    ("formata: vazio", lambda: formatar_dias(""), ""),

    # -------------------------------------------------- dias_do_disparo ------
    # Envio unico: o dia e o da data marcada (quinta).
    ("dias: once usa a data marcada",
     lambda: dias_do_disparo(disp(repeat="once")), {3}),
    ("dias: once no sabado",
     lambda: dias_do_disparo(disp(repeat="once", scheduled_at="2026-08-15T09:00:00")), {5}),

    # Diario cai em qualquer dia da semana.
    ("dias: daily cai todo dia",
     lambda: dias_do_disparo(disp(repeat="daily")), {0, 1, 2, 3, 4, 5, 6}),

    # Semanal repete no mesmo dia da semana da data marcada.
    ("dias: weekly usa o dia da data marcada",
     lambda: dias_do_disparo(disp(repeat="weekly", scheduled_at="2026-08-10T09:00:00")), {0}),

    # Dias escolhidos a mao.
    ("dias: weekdays usa os dias marcados",
     lambda: dias_do_disparo(disp(repeat="weekdays", weekdays="0,1,2,3,4")), {0, 1, 2, 3, 4}),

    # Disparo antigo/corrompido sem dias gravados nao pode sumir da lista:
    # cai de volta no dia da data marcada.
    ("dias: weekdays sem dias volta pra data marcada",
     lambda: dias_do_disparo(disp(repeat="weekdays", weekdays="")), {3}),

    ("dias: data invalida nao explode",
     lambda: dias_do_disparo(disp(scheduled_at="abacaxi")), set()),

    # --------------------------------------------------- filtro de status ----
    # 'Agendado' junta pending (uma vez) e active (recorrente esperando o proximo).
    ("filtro: agendado pega pending e active",
     lambda: [d["id"] for d in filtrar(
         [disp(id=1, status="pending"), disp(id=2, status="active"),
          disp(id=3, status="sent"), disp(id=4, status="canceled"),
          disp(id=5, status="error")], status="agendado")],
     [1, 2]),

    ("filtro: enviado",
     lambda: [d["id"] for d in filtrar(
         [disp(id=1, status="pending"), disp(id=3, status="sent")], status="enviado")],
     [3]),

    ("filtro: cancelado",
     lambda: [d["id"] for d in filtrar(
         [disp(id=1, status="pending"), disp(id=4, status="canceled")], status="cancelado")],
     [4]),

    ("filtro: erro",
     lambda: [d["id"] for d in filtrar(
         [disp(id=1, status="pending"), disp(id=5, status="error")], status="erro")],
     [5]),

    ("filtro: status desconhecido nao filtra nada",
     lambda: len(filtrar([disp(id=1), disp(id=2, status="sent")], status="xpto")), 2),

    ("filtro: sem status devolve tudo",
     lambda: len(filtrar([disp(id=1), disp(id=2, status="sent")])), 2),

    # ----------------------------------------------------- filtro de dias ----
    ("filtro: segunda a sexta esconde o de sabado",
     lambda: [d["id"] for d in filtrar(
         [disp(id=1, scheduled_at="2026-08-13T09:00:00"),   # quinta
          disp(id=2, scheduled_at="2026-08-15T09:00:00")],  # sabado
         dias=[0, 1, 2, 3, 4])],
     [1]),

    ("filtro: diario aparece em qualquer dia pedido",
     lambda: [d["id"] for d in filtrar([disp(id=1, repeat="daily")], dias=[6])],
     [1]),

    ("filtro: weekdays casa se um dos dias bater",
     lambda: [d["id"] for d in filtrar(
         [disp(id=1, repeat="weekdays", weekdays="0,2"),
          disp(id=2, repeat="weekdays", weekdays="5,6")], dias=[2])],
     [1]),

    ("filtro: dias vazio devolve tudo",
     lambda: len(filtrar([disp(id=1), disp(id=2, scheduled_at="2026-08-16T09:00:00")], dias=[])),
     2),

    # Os dois filtros ao mesmo tempo: precisa passar nos dois.
    ("filtro: status e dias combinados",
     lambda: [d["id"] for d in filtrar(
         [disp(id=1, status="sent", scheduled_at="2026-08-13T09:00:00"),   # quinta, enviado
          disp(id=2, status="sent", scheduled_at="2026-08-16T09:00:00"),   # domingo, enviado
          disp(id=3, status="pending", scheduled_at="2026-08-13T09:00:00")],  # quinta, agendado
         status="enviado", dias=[3])],
     [1]),

    # O filtro nao pode alterar a lista original que veio do banco.
    ("filtro: nao mexe na lista original",
     lambda: len((lambda orig: (filtrar(orig, status="enviado"), orig)[1])(
         [disp(id=1), disp(id=2, status="sent")])),
     2),
]


def main():
    falhas = 0
    for nome, executar, esperado in CASOS:
        try:
            obtido = executar()
        except Exception as exc:                      # noqa: BLE001 - teste
            obtido = f"EXCECAO: {type(exc).__name__}: {exc}"
        if obtido == esperado:
            print(f"  ok   {nome}")
        else:
            falhas += 1
            print(f"  FALHA {nome}")
            print(f"        esperado : {esperado!r}")
            print(f"        obtido   : {obtido!r}")
    print(f"\n{len(CASOS) - falhas}/{len(CASOS)} passaram")
    return 1 if falhas else 0


if __name__ == "__main__":
    raise SystemExit(main())
