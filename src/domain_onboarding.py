from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .infrai_client import InfraiClient


@dataclass(frozen=True)
class DomainPlan:
    domain: str
    spf: str
    dkim_name: str
    dkim_value: str
    dmarc: str


def onboard_sending_domain(client: InfraiClient, plan: DomainPlan) -> dict[str, Any]:
    zone = client.domain_zone(plan.domain)
    zone_id = zone["zone_id"]
    records = [
        {"zone_id": zone_id, "record_type": "TXT", "name": plan.domain,
         "content": plan.spf},
        {"zone_id": zone_id, "record_type": "CNAME", "name": plan.dkim_name,
         "content": plan.dkim_value},
        {"zone_id": zone_id, "record_type": "TXT", "name": f"_dmarc.{plan.domain}",
         "content": plan.dmarc},
    ]
    for record in records:
        client.upsert_record(record)
    verification = client.verify_domain(plan.domain)
    return {"domain": plan.domain, "zone_id": zone_id,
            "verification_status": verification["verification"]["status"]}
