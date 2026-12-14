from __future__ import annotations

from dataclasses import dataclass

from .infrai_client import InfraiClient


@dataclass(frozen=True)
class Appointment:
    patient_email: str
    patient_first_name: str
    clinician_name: str
    starts_at: str
    manage_url: str


def send_appointment_reminder(client: InfraiClient, appointment: Appointment) -> str:
    subject = f"Appointment reminder for {appointment.starts_at}"
    body = (
        f"Hi {appointment.patient_first_name},\n\n"
        f"Your appointment with {appointment.clinician_name} starts at {appointment.starts_at}.\n"
        f"Manage it securely: {appointment.manage_url}\n\n"
        "If this message is unexpected, contact your care team."
    )
    result = client.send_email(appointment.patient_email, subject, body)
    return result["message_id"]
