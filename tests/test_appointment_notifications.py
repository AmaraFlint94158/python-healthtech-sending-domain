from src.appointment_notifications import Appointment, send_appointment_reminder
from src.infrai_client import InfraiClient


def test_reminder_uses_patient_safe_content_and_returns_message_id():
    seen = []

    def transport(request):
        seen.append((request.method, request.full_url, request.data))
        return 200, {}, b'{"ok": true, "data": {"message_id": "msg_123"}}'

    appointment = Appointment("sam@example.com", "Sam", "Dr. Rivera", "2026-11-04 09:30 UTC", "https://clinic.test/a/42")
    message_id = send_appointment_reminder(InfraiClient(api_key="test-key", transport=transport), appointment)

    assert message_id == "msg_123"
    assert seen[0][0] == "POST"
    assert b"Sam" in seen[0][2]
    assert b"patient_record" not in seen[0][2]
