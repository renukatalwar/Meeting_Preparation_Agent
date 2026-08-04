import re


def extract_company(event):

    title = event.get("summary", "")

    # Case 1: "Demo with Microsoft"

    match = re.search(
        r"with\s+(.+)",
        title,
        re.IGNORECASE
    )

    if match:
        return match.group(1)

    attendees = event.get("attendees", [])

    # Case 2:
    # john@linear.app

    for attendee in attendees:

        email = attendee.get("email", "")

        if "@" not in email:
            continue

        domain = email.split("@")[1]

        if "gmail" in domain:
            continue

        return domain.split(".")[0].capitalize()

    return "Unknown"