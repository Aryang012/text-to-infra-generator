# Text to Infra Generator

Turn short natural-language descriptions into starter **Helm** charts and **Terraform** snippets, then optionally validate them with local `helm` and `terraform` CLIs.

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

From the repository root:

```bash
python -m text_to_infra --help
```

## Usage

```bash
# Show help
python -m text_to_infra --help

# Extract structured intent from text (JSON on stdout)
python -m text_to_infra extract "Deploy my-app with 3 replicas on port 8080"

# Write Helm chart under ./out/helm/<release>
python -m text_to_infra generate-helm "Run api-service with 2 replicas, image nginx:1.25" --output ./out

# Write Terraform files under ./out/tf/<stack>
python -m text_to_infra generate-tf "api-service 2 replicas port 8080" --output ./out

# Validate an existing chart or Terraform directory (requires helm / terraform in PATH)
python -m text_to_infra validate-helm ./out/helm/my-chart
python -m text_to_infra validate-tf ./out/tf/my-stack
```

## Layout

- `text_to_infra/parser` — intent extraction from free text
- `text_to_infra/generator` — Helm and Terraform emitters
- `text_to_infra/validator` — thin wrappers around `helm` and `terraform` commands
- `text_to_infra/utils` — shared logging helpers

## License

See `LICENSE`.
