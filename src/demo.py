import os

from .appointment_notifications import Appointment, send_appointment_reminder
from .domain_onboarding import DomainPlan, onboard_sending_domain
from .infrai_client import InfraiClient


def main() -> None:
    client = InfraiClient()
    domain = os.environ["SENDING_DOMAIN"]
    plan = DomainPlan(
        domain=domain,
        spf="v=spf1 include:infrai.cc ~all",
        dkim_name=os.environ["DKIM_NAME"],
        dkim_value=os.environ["DKIM_VALUE"],
        dmarc=f"v=DMARC1; p=none; rua=mailto:dmarc@{domain}",
    )
    print(onboard_sending_domain(client, plan))
    appointment = Appointment(
        patient_email=os.environ["DEMO_PATIENT_EMAIL"], patient_first_name="Sam",
        clinician_name="Dr. Rivera", starts_at="2026-11-04 09:30 UTC",
        manage_url=os.environ["APPOINTMENT_MANAGE_URL"],
    )
    print({"message_id": send_appointment_reminder(client, appointment)})


if __name__ == "__main__":
    main()
