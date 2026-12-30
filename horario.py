"""O banco guarda as datas em UTC. Aqui elas são convertidas para o horário de Brasília."""
from datetime import datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

FUSO = ZoneInfo('America/Sao_Paulo')


def hoje():
    return datetime.now(FUSO).date()


def limites_do_dia(dia):
    """Devolve o começo e o fim do dia de Brasília, em UTC e sem fuso, como no banco."""
    inicio = datetime.combine(dia, time.min, tzinfo=FUSO)
    fim = datetime.combine(dia + timedelta(days=1), time.min, tzinfo=FUSO)
    return (
        inicio.astimezone(timezone.utc).replace(tzinfo=None),
        fim.astimezone(timezone.utc).replace(tzinfo=None),
    )


def para_horario_local(data_utc):
    if data_utc is None:
        return None
    return data_utc.replace(tzinfo=timezone.utc).astimezone(FUSO)
