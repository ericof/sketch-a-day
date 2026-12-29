"""Datas, caminhos e informações do sketch de um dia."""

from datetime import date
from datetime import timedelta
from pathlib import Path
from sketches import DAILY_DIR
from sketches.info import info_do_arquivo
from sketches.info import SketchInfo


def process_day(day: str) -> str:
    """Converte datas relativas (today, yesterday, tomorrow) para formato ISO.

    :param day: Data em formato ISO (YYYY-MM-DD) ou relativa
        ('today', 'yesterday', 'tomorrow').
    :returns: Data em formato ISO (YYYY-MM-DD).
    """
    day = day.lower()
    today = date.today()
    if day == "today":
        day = f"{today}"
    elif day == "yesterday":
        day = f"{today + timedelta(days=-1)}"
    elif day == "tomorrow":
        day = f"{today + timedelta(days=1)}"
    return day


def format_year_month(day: str) -> str:
    """Formata a data para o padrão de diretório ano/mês (ex: 'y2027_m03').

    :param day: Data em formato ISO ou relativa.
    :returns: String no formato 'yAAAA_mMM'.
    """
    day = process_day(day)
    return f"y{day[:4]}_m{day[5:7]}"


def format_day(day: str) -> str:
    """Formata o dia para o padrão de diretório (ex: 'd31').

    :param day: Data em formato ISO ou relativa.
    :returns: String no formato 'dDD'.
    """
    day = process_day(day)
    return f"d{day[8:10]}"


def sketch_path_for_day(day: str) -> Path:
    """Retorna o caminho do diretório de um sketch para um dia específico.

    :param day: Data em formato ISO ou relativa.
    :returns: Caminho do diretório do sketch.
    """
    formatted_year_month = format_year_month(day)
    formatted_day = format_day(day)
    dst = DAILY_DIR / formatted_year_month / formatted_day
    return dst


def sketch_info_for_day(day: str) -> SketchInfo:
    """Retorna as informações do sketch de um dia específico.

    :param day: Data em formato ISO ou relativa.
    :returns: Informações do sketch.
    """
    return info_do_arquivo(sketch_path_for_day(day) / "__main__.py")
