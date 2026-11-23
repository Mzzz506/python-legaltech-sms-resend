from dataclasses import dataclass
from datetime import date
from typing import Any, Mapping, Protocol


@dataclass(frozen=True)
class Matter:
    matter_id: str
    verification_message_id: str
    verification_state: str
    signed_document_id: str
    deadline: date


@dataclass(frozen=True)
class DeliveryDecision:
    matter_id: str
    resend_requested: bool
    delivery_state: str
    signed_document_id: str
    deadline: str


class SmsTransport(Protocol):
    def resend(self, message_id: str) -> Mapping[str, Any]:
        pass

    def events(self, message_id: str) -> Mapping[str, Any]:
        pass


def follow_up_matter(matter: Matter, transport: SmsTransport) -> DeliveryDecision:
    stuck = matter.verification_state.lower() == "stuck"
    if stuck:
        transport.resend(matter.verification_message_id)

    event_data = transport.events(matter.verification_message_id)
    state = str(event_data.get("state", "unknown"))
    return DeliveryDecision(
        matter_id=matter.matter_id,
        resend_requested=stuck,
        delivery_state=state,
        signed_document_id=matter.signed_document_id,
        deadline=matter.deadline.isoformat(),
    )
