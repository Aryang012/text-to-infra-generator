from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import click


def validate_terraform_dir(tf_dir: Path) -> None:
    tf = shutil.which("terraform")
    if not tf:
        raise click.ClickException(
            "terraform not found in PATH; install Terraform to use validate-tf.",
        )

    fmt = subprocess.run(
        [tf, "fmt", "-check", "-recursive", str(tf_dir)],
        capture_output=True,
        text=True,
    )
    if fmt.stdout:
        click.echo(fmt.stdout)
    if fmt.stderr:
        click.echo(fmt.stderr, err=True)
    if fmt.returncode != 0:
        raise click.ClickException(
            "terraform fmt -check failed; run `terraform fmt -recursive` on this directory.",
        )

    init = subprocess.run(
        [tf, "init", "-backend=false", "-input=false"],
        cwd=tf_dir,
        capture_output=True,
        text=True,
    )
    if init.stdout:
        click.echo(init.stdout)
    if init.stderr:
        click.echo(init.stderr, err=True)
    if init.returncode != 0:
        raise click.ClickException("terraform init failed.")

    validate = subprocess.run(
        [tf, "validate"],
        cwd=tf_dir,
        capture_output=True,
        text=True,
    )
    if validate.stdout:
        click.echo(validate.stdout)
    if validate.stderr:
        click.echo(validate.stderr, err=True)
    if validate.returncode != 0:
        raise click.ClickException("terraform validate failed.")

    click.echo("terraform fmt check, init, and validate OK.")
