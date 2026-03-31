from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import click


def validate_helm_chart(chart_dir: Path) -> None:
    helm = shutil.which("helm")
    if not helm:
        raise click.ClickException(
            "helm not found in PATH; install Helm to use validate-helm.",
        )

    proc = subprocess.run(
        [helm, "lint", str(chart_dir)],
        capture_output=True,
        text=True,
    )
    if proc.stdout:
        click.echo(proc.stdout)
    if proc.stderr:
        click.echo(proc.stderr, err=True)
    if proc.returncode != 0:
        raise click.ClickException("helm lint failed.")
    click.echo("helm lint OK.")
