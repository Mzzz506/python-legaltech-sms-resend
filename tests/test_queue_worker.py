from datetime import date

from src.matter_intake import Matter, follow_up_matter


class RecordingTransport:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []

    def resend(self, message_id: str) -> dict[str, str]:
        self.calls.append(("POST", f"/v1/sms/resend/{message_id}"))
        return {"message_id": message_id}

    def events(self, message_id: str) -> dict[str, str]:
        self.calls.append(("GET", f"/v1/sms/events/{message_id}"))
        return {"state": "queued"}


def test_stuck_verification_is_resent_and_delivery_is_recorded() -> None:
    transport = RecordingTransport()
    matter = Matter("m-7", "msg-7", "stuck", "doc-7", date(2026, 11, 7))

    result = follow_up_matter(matter, transport)

    assert result.resend_requested is True
    assert result.delivery_state == "queued"
    assert result.signed_document_id == "doc-7"
    assert transport.calls == [
        ("POST", "/v1/sms/resend/msg-7"),
        ("GET", "/v1/sms/events/msg-7"),
    ]
