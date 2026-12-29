"""Linha de comando ``sketches``."""

from sketches.gestao.criacao import create_new_sketch
from sketches.gestao.datas import process_day
from sketches.gestao.datas import sketch_info_for_day
from sketches.gestao.datas import sketch_path_for_day
from sketches.gestao.galeria import update_readme
from sketches.gestao.paletas import exibe_paletas
from sketches.gestao.repositorio import commit_changes
from sketches.gestao.repositorio import sketch_for_day
from sketches.gestao.site import post_to_site
from typing import Annotated

import typer


DAY_HELP = "Day of the sketch in YYYY-MM-DD format, e.g., 2027-01-01"


app = typer.Typer(no_args_is_help=True)


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    """Sketches Cli."""
    pass


@app.command(name="create")
def create(day: Annotated[str, typer.Argument(help=DAY_HELP)]):
    """Create a new sketch structure."""
    day = process_day(day)
    typer.echo(f"Creating sketch for day {day}")
    try:
        create_new_sketch(day)
    except FileExistsError as exc:
        typer.echo(f"{exc}. Nothing was changed.", err=True)
        raise typer.Exit(code=1) from exc


@app.command(name="path")
def path(day: Annotated[str, typer.Argument(help=DAY_HELP)]):
    """Print the path to the sketch for a given day."""
    day = process_day(day)
    dst = sketch_path_for_day(day)
    path = f"{dst}/__main__.py"
    typer.echo(path)


@app.command(name="readme")
def readme(day: Annotated[str, typer.Argument(help=DAY_HELP)]):
    """Update the README.md file with the entry for a given day."""
    day = process_day(day)
    info = sketch_info_for_day(day)
    typer.echo(f"Updating the README.md file for day {day}")
    update_readme(info)


@app.command(name="commit")
def commit(day: Annotated[str, typer.Argument(help=DAY_HELP)]):
    """Commit changes for a given day."""
    day = process_day(day)
    info = sketch_info_for_day(day)
    typer.echo(f"Commit changes for day {day}")
    commit_info = commit_changes(info)
    typer.echo(f"Changes committed with SHA: {commit_info.hexsha}")


@app.command(name="publish")
def publish(day: Annotated[str, typer.Argument(help=DAY_HELP)]):
    """Publish sketch to ericof.com."""
    day = process_day(day)
    sketch = sketch_for_day(day)
    typer.echo(f"Publish sketch for day {day} to ericof.com")
    url = post_to_site(sketch)
    typer.echo(f"Sketch for day {day} published on {url}")


@app.command(name="all")
def run_all(day: Annotated[str, typer.Argument(help=DAY_HELP)]):
    """Update Readme, Commit changes, Publish on ericof.com."""
    day = process_day(day)
    info = sketch_info_for_day(day)
    if not info.exists:
        typer.echo(f"Stopping, as the image {info.filepath} was not created.")
        return
    typer.echo(f"Updating the README.md file for day {day}")
    update_readme(info)
    typer.echo(f"Commit changes for day {day}")
    commit_info = commit_changes(info)
    typer.echo(f"Changes committed with SHA: {commit_info.hexsha}")
    sketch = sketch_for_day(day, commit=commit_info)
    typer.echo(f"Publish sketch for day {day} to ericof.com")
    url = post_to_site(sketch, commit_hash=commit_info.hexsha)
    typer.echo(f"Sketch for day {day} published on {url}")


@app.command(name="palettes")
def palettes(
    name: Annotated[
        str, typer.Argument(help="Part of a palette name, to show its color codes")
    ] = "",
):
    """Show the available color palettes."""
    if not exibe_paletas(name):
        typer.echo(f"No palette matches {name!r}.", err=True)
        raise typer.Exit(code=1)
