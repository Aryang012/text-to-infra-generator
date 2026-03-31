import json
import sys
from pathlib import Path

import click

from text_to_infra.generator.helm_generator import write_helm_chart
from text_to_infra.generator.terraform_generator import write_terraform_stack
from text_to_infra.parser.intent_extractor import extract_intent
from text_to_infra.utils.logger import setup_logging
from text_to_infra.validator.helm_validator import validate_helm_chart
from text_to_infra.validator.tf_validator import validate_terraform_dir


@click.group()
@click.option("-v", "--verbose", is_flag=True, help="More log output.")
def main(verbose: bool) -> None:
    setup_logging(verbose)


@main.command("extract")
@click.argument("text", type=str)
def extract_cmd(text: str) -> None:
    """Print InfraIntent as JSON."""
    intent = extract_intent(text)
    json.dump(intent.to_dict(), sys.stdout, indent=2)
    click.echo("")


@main.command("generate-helm")
@click.argument("text", type=str)
@click.option(
    "-o",
    "--output",
    "output_dir",
    type=click.Path(path_type=Path, file_okay=False, writable=True),
    default=Path("out"),
    help="Base directory; chart goes under <output>/helm/<name>.",
)
def generate_helm_cmd(text: str, output_dir: Path) -> None:
    """Generate a minimal Helm chart from natural language."""
    intent = extract_intent(text)
    chart_dir = output_dir / "helm" / intent.release_name
    write_helm_chart(intent, chart_dir)
    click.echo(f"Wrote Helm chart to {chart_dir}")


@main.command("generate-tf")
@click.argument("text", type=str)
@click.option(
    "-o",
    "--output",
    "output_dir",
    type=click.Path(path_type=Path, file_okay=False, writable=True),
    default=Path("out"),
    help="Base directory; stack goes under <output>/tf/<name>.",
)
def generate_tf_cmd(text: str, output_dir: Path) -> None:
    """Generate a minimal Terraform stack stub from natural language."""
    intent = extract_intent(text)
    stack_dir = output_dir / "tf" / intent.release_name
    write_terraform_stack(intent, stack_dir)
    click.echo(f"Wrote Terraform files to {stack_dir}")


@main.command("validate-helm")
@click.argument(
    "chart_dir",
    type=click.Path(path_type=Path, file_okay=False, exists=True),
)
def validate_helm_cmd(chart_dir: Path) -> None:
    """Run helm lint on an existing chart."""
    validate_helm_chart(chart_dir)


@main.command("validate-tf")
@click.argument(
    "tf_dir",
    type=click.Path(path_type=Path, file_okay=False, exists=True),
)
def validate_tf_cmd(tf_dir: Path) -> None:
    """Run terraform fmt -check and terraform validate."""
    validate_terraform_dir(tf_dir)
