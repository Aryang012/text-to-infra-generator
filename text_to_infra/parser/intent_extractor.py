from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


def _snakeish(s: str) -> str:
    s = s.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-") or "app"


@dataclass
class InfraIntent:
    """Structured guess at what the user wants to run in-cluster + supporting TF."""

    release_name: str
    image: str
    replicas: int
    container_port: int
    labels: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "release_name": self.release_name,
            "image": self.image,
            "replicas": self.replicas,
            "container_port": self.container_port,
            "labels": dict(self.labels),
        }


def extract_intent(text: str) -> InfraIntent:
    raw = text.strip()
    lowered = raw.lower()

    name_match = re.search(
        r"(?:^|\s)(?:deploy|run)\s+['\"]?([\w.-]+)['\"]?|"
        r"(?<![\w-])service\s+['\"]?([\w.-]+)['\"]?|"
        r"(?:^|\s)app(?:lication)?\s+['\"]?([\w.-]+)['\"]?",
        lowered,
        re.I,
    )
    raw_name = None
    if name_match:
        raw_name = next((g for g in name_match.groups() if g), None)
    if not raw_name:
        lead = re.match(r"^\s*['\"]?([\w.-]+)['\"]?", raw.strip())
        if lead and lead.group(1).lower() not in {"deploy", "run", "with", "using"}:
            raw_name = lead.group(1)
    release = _snakeish(raw_name or "webapp")

    replicas = 1
    m_rep = re.search(
        r"\b(\d+)\s*(?:replica|instance|pod|cop)",
        lowered,
        re.I,
    )
    if m_rep:
        replicas = max(1, min(32, int(m_rep.group(1))))

    port = 8080
    m_port = re.search(r"(?:port)\s*[:=]?\s*(\d{2,5})\b", lowered)
    if not m_port:
        m_port = re.search(r"\bon\s+(?:port\s+)?(\d{2,5})\b", lowered)
    if m_port:
        port = max(1, min(65535, int(m_port.group(1))))

    image = "nginx:latest"
    m_img = re.search(
        r"\bimage\s*[:=]\s*([^\s,]+)|\b(?:using|with)\s+image\s+([^\s,]+)",
        lowered,
        re.I,
    )
    if m_img:
        image = (m_img.group(1) or m_img.group(2) or image).strip("'\"")

    if image == "nginx:latest":
        m_ref = re.search(
            r"\b([a-z0-9][a-z0-9._/:-]*/?[a-z0-9._-]+:[a-z0-9._-]+)\b",
            raw,
            re.I,
        )
        if m_ref:
            image = m_ref.group(1)

    labels = {"app.kubernetes.io/name": release}

    return InfraIntent(
        release_name=release,
        image=image,
        replicas=replicas,
        container_port=port,
        labels=labels,
    )
