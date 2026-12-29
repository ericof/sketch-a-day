"""Commits dos sketches no repositório git."""

from dataclasses import dataclass
from datetime import date
from datetime import datetime
from git import Actor
from git import Commit
from git import Repo
from pathlib import Path
from random import choice
from sketches import ROOT_DIR
from sketches.gestao.datas import format_day
from sketches.gestao.datas import format_year_month
from sketches.gestao.datas import sketch_info_for_day
from sketches.info import SketchInfo
from zoneinfo import ZoneInfo

import subprocess


@dataclass
class Sketch:
    """Sketch data."""

    info: SketchInfo
    commit_hash: str | None = None
    commit_date: datetime | None = None
    url: str = ""

    def code(self):
        """Sketch code data."""
        info = self.info
        code_file = info.path / "__main__.py"
        return code_file.read_text()


def _author() -> Actor:
    """Return the author of the commit."""
    return Actor("Érico Andrei", "ericof@gmail.com")


def _commit_date_for_sketch(info: SketchInfo) -> datetime:
    day = info.day.day
    month = info.day.month
    year = info.day.year
    tz = ZoneInfo("America/Sao_Paulo")
    if date.today() == info.day:
        commit_date = datetime.now(tz=tz)
    else:
        hours = range(0, 23)
        minutes = range(0, 59)
        seconds = range(0, 59)
        commit_date = datetime(
            year,
            month,
            day,
            choice(hours),  # noQA: S311
            choice(minutes),  # noQA: S311
            choice(seconds),  # noQA: S311
            tzinfo=tz,
        )
    return commit_date


def _add_files_to_index(repo: Repo, files: list[Path]) -> None:
    """Add files to the git index."""
    for file in files:
        if file.exists():
            repo.git.add([str(file)])  # Add file to staging area
        else:
            print(f"Warning: {file} does not exist and will not be added.")


def _run_linter() -> bool:
    """Run the linter on the codebase."""
    try:
        subprocess.run("make lint", shell=True, check=True)  # noQA: S602,S607
    except subprocess.CalledProcessError:
        return False  # Linter failed
    else:
        return True


def commit_changes(info: SketchInfo) -> Commit:
    """Commit code into repository, return the commit object."""
    repo = get_repo()
    index = repo.index

    readme = Path("README.md").resolve()
    sketch_path = info.path.resolve()
    files = [readme, sketch_path]
    _add_files_to_index(repo, files)  # Add files to staging area
    if not _run_linter():
        # Pre-commit linter probably fixed some issues, let's run it again
        _add_files_to_index(repo, files)  # Add files to staging area
        if not _run_linter():
            raise RuntimeError(
                "Linter failed. Please fix the issues before committing."
            )

    # Prepare commit message
    commit_date = _commit_date_for_sketch(info)
    commit_message = f"Sketch for {info.day:%Y-%m-%d}"
    author = _author()
    commit = index.commit(
        commit_message,
        author=author,
        committer=author,
        commit_date=commit_date,
        author_date=commit_date,
    )
    return commit


def get_repo() -> Repo:
    """Retorna o repositório Git deste codebase."""
    return Repo.init(ROOT_DIR.parent)


def get_last_commit_for_file(repo: Repo, filepath: Path) -> Commit | None:
    """Retorna o último commit que modificou o arquivo informado.

    :param repo: Repositório Git.
    :param filepath: Caminho absoluto ou relativo do arquivo.
    :returns: Último commit que modificou o arquivo, ou None.
    """
    # Iterate through commits in reverse chronological order
    base_path = Path(repo.git_dir).parent
    filepath = filepath.resolve()
    rel_path = str(filepath.relative_to(base_path))
    for commit in repo.iter_commits():
        try:
            # Check if the file exists in the tree of the current commit
            commit.tree[rel_path]
            return commit  # Found the last commit affecting the file
        except KeyError:
            # File not found in this commit's tree, continue to the
            # previous commit
            pass
    return None


def last_commit_for_day(day: str) -> Commit | None:
    """Retorna o último commit do sketch de um dia específico.

    :param day: Data em formato ISO ou relativa.
    :returns: Último commit do sketch, ou None.
    """
    repo = get_repo()
    formatted_year_month = format_year_month(day)
    formatted_day = format_day(day)
    path = f"sketches/daily/{formatted_year_month}/{formatted_day}"
    last_commit = get_last_commit_for_file(repo, Path(path))
    return last_commit


def sketch_for_day(day: str, commit: Commit | None = None) -> Sketch:
    """Retorna o objeto Sketch completo de um dia específico.

    :param day: Data em formato ISO ou relativa.
    :param commit: Commit associado ao sketch (opcional).
    :returns: Objeto Sketch com informações e dados do commit.
    """
    info = sketch_info_for_day(day)
    if not commit:
        commit = last_commit_for_day(day)
    commit_date = datetime.fromtimestamp(commit.committed_date) if commit else None
    commit_hash = commit.hexsha if commit else None
    return Sketch(info=info, commit_hash=commit_hash, commit_date=commit_date)
