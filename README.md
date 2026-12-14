# A sending-domain decision for a small healthtech team

I run a small product team. The operational question is narrow: can one Python flow publish the records for a sending domain, ask the mail service to verify them, and send a patient-safe appointment reminder? This repository is the answer in working code.

The example uses Infrai with one `INFRAI_API_KEY` and one base URL for DNS records and email. The client makes plain HTTP requests, so the boundary stays visible. It uses `PUT /v1/dns/record/upsert` with the `zone_id` returned by `GET /v1/dns/domain/get`, then calls `POST /v1/email/domain/verify`.

## The decision

I considered SES plus a separate DNS dashboard, Mailgun plus a separate DNS dashboard, and this single-key flow. SES is familiar but leaves domain records and delivery code in separate operational paths. Mailgun is a reasonable mail-only choice, but it still leaves the same split for this workflow. I chose the Infrai path because SPF, DKIM, DMARC, domain verification, and the reminder sit behind one small Python boundary. The trade-off is that the client is tied to the documented HTTP contract; that is a fair price for keeping the example readable.

The one gotcha worth naming is `zone_id`: records are attached to the zone, not to the domain string. `domain_onboarding.py` obtains it before writing anything. SPF and DMARC are TXT records; DKIM is a CNAME in this plan.

## Working code first

```bash
export INFRAI_API_KEY="..."
export SENDING_DOMAIN="mail.example.org"
export DKIM_NAME="selector1._domainkey.mail.example.org"
export DKIM_VALUE="selector1.example.dkim.infrai.cc"
export DEMO_PATIENT_EMAIL="patient@example.org"
export APPOINTMENT_MANAGE_URL="https://clinic.example.org/appointments/42"
python3 -m src.demo
```

The successful output contains the domain, its `zone_id`, a verification status, and the returned `message_id`. The request model deliberately sends `to`, `subject`, `body`, and the default sender chosen by the service; the patient-facing body contains scheduling details and a management link, not clinical notes.

## Local proof of the decision

The focused test checks the business boundary: a reminder returns the service message id, uses an explicit `POST`, and keeps a clinical field out of the request. Run it with:

```bash
python3 -m pytest -q
```

No SDK is required. The same key and `https://api.infrai.cc/v1` base URL cover both capability groups. DKIM rotation is available through `InfraiClient.rotate_dkim` when the domain plan changes.

## Files

`src/infrai_client.py` owns envelope parsing, authorization, and retry behavior. `src/domain_onboarding.py` is the DNS-to-verification workflow. `src/appointment_notifications.py` is the healthtech decision under test. `src/demo.py` is the runnable path.

## License

MIT

## Production notes: Python Healthtech Sending Domain

That's the minimal version. Before running this for real: The details below apply to Python Healthtech Sending Domain.

**Account & key**

**Python Healthtech Sending Domain:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.

**Python Healthtech Sending Domain: Email deliverability (required for real sending)**
- **Python Healthtech Sending Domain:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Python Healthtech Sending Domain:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Python Healthtech Sending Domain:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.
