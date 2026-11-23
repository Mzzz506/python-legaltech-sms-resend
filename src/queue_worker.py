import json
import os
from datetime import date

from .infrai_client import InfraiSmsClient
from .matter_intake import Matter, follow_up_matter


def main() -> None:
    message_id = os.environ["VERIFICATION_MESSAGE_ID"]
    matter = Matter(
        matter_id="matter-demo-42",
        verification_message_id=message_id,
        verification_state="stuck",
        signed_document_id="signed-document-42",
        deadline=date(2026, 11, 7),
    )
    result = follow_up_matter(matter, InfraiSmsClient())
    print(json.dumps(result.__dict__, sort_keys=True))


if __name__ == "__main__":
    main()
