"""Criação do sketch do dia a partir do template."""

from pathlib import Path
from sketches import TEMPLATES_DIR
from sketches.gestao.datas import sketch_path_for_day

import shutil


def create_new_sketch(day: str) -> Path:
    """Cria o sketch de um dia, sem tocar em um que já exista.

    :param day: Data em formato ISO.
    :returns: Caminho do ``__main__.py`` criado.
    :raises FileExistsError: Se o dia já tiver um sketch.
    """
    dst = sketch_path_for_day(day)
    sketch_file = dst / "__main__.py"
    if sketch_file.exists():
        raise FileExistsError(f"Sketch already exists: {sketch_file}")
    shutil.copytree(
        TEMPLATES_DIR,
        dst,
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    code = sketch_file.read_text()
    sketch_file.write_text(code.replace("##DAY##", day))
    return sketch_file
