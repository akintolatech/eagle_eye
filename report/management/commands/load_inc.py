from django.core.management.base import BaseCommand
from django.db import transaction

from report.models import IncidentType  # Replace with your actual app import


INCIDENT_TYPES = [
    # A. Before Election Day
    {
        "title": "Attack, threat, or political clash (Pre-Election)",
        "description": (
            "[Before Election Day] Attack, credible threat or political clash "
            "affecting a community, candidate, member or election official. "
            "Escalate at once, marked UNVERIFIED if necessary, while verification continues."
        ),
        "priority": "P1",
        "escalation_minutes": 5,
        "escalate_to": "State Coordinator; security agencies",
        "minimum_evidence": "Time, place, witnesses; photos only if safe",
        "is_active": True,
    },
    {
        "title": "Community or ward unsafe/inaccessible for voting",
        "description": (
            "[Before Election Day] Community or ward becomes unsafe or inaccessible for voting. "
            "Escalate at once, marked UNVERIFIED if necessary, while verification continues."
        ),
        "priority": "P1",
        "escalation_minutes": 5,
        "escalate_to": "State Coordinator; security agencies; INEC",
        "minimum_evidence": "Two independent field reports",
        "is_active": True,
    },
    {
        "title": "Lawful campaign or meeting blocked or disrupted",
        "description": (
            "[Before Election Day] Lawful campaign or meeting blocked or disrupted. "
            "Verify quickly, then escalate."
        ),
        "priority": "P2",
        "escalation_minutes": 15,
        "escalate_to": "Legal Team; security agencies",
        "minimum_evidence": "Notice of event, photos, witness statement",
        "is_active": True,
    },
    {
        "title": "Organised vote buying or PVC/card collection",
        "description": (
            "[Before Election Day] Organised vote buying or collection of voters' PVCs "
            "or card details. Verify quickly, then escalate."
        ),
        "priority": "P2",
        "escalation_minutes": 15,
        "escalate_to": "Legal Team; relevant authorities",
        "minimum_evidence": "Witness statement, photo or message",
        "is_active": True,
    },
    {
        "title": "Sensitive materials diverted or improperly held",
        "description": (
            "[Before Election Day] Sensitive materials diverted, moved without authority "
            "or held in a private place. Escalate at once, marked UNVERIFIED if necessary."
        ),
        "priority": "P1",
        "escalation_minutes": 5,
        "escalate_to": "Legal Team; INEC; security agencies",
        "minimum_evidence": "Location, vehicle details, photos",
        "is_active": True,
    },
    {
        "title": "Widespread false information on dates, venues, or candidates",
        "description": (
            "[Before Election Day] False information on polling dates, venues or candidates "
            "spreading widely. Verify quickly, then escalate."
        ),
        "priority": "P2",
        "escalation_minutes": 15,
        "escalate_to": "Communications Desk; INEC",
        "minimum_evidence": "Screenshot, source, time seen",
        "is_active": True,
    },
    # B. Opening, Accreditation and Voting
    {
        "title": "Violence, gunfire, kidnapping, or attack at polling",
        "description": (
            "[Opening, Accreditation and Voting] Violence, gunfire, kidnapping or attack "
            "on voters, officials, agents or observers. Escalate at once."
        ),
        "priority": "P1",
        "escalation_minutes": 5,
        "escalate_to": "State Coordinator; security agencies; INEC",
        "minimum_evidence": "Caller's account, location; safety first",
        "is_active": True,
    },
    {
        "title": "Ballot box or materials snatched or destroyed",
        "description": (
            "[Opening, Accreditation and Voting] Ballot box or materials snatched or destroyed. "
            "Escalate at once."
        ),
        "priority": "P1",
        "escalation_minutes": 5,
        "escalate_to": "Legal Team; INEC; security agencies",
        "minimum_evidence": "PU code, time, witnesses",
        "is_active": True,
    },
    {
        "title": "Polling unit not open or moved without notice",
        "description": (
            "[Opening, Accreditation and Voting] Polling unit not open, or moved without "
            "adequate notice. Verify quickly, then escalate."
        ),
        "priority": "P2",
        "escalation_minutes": 15,
        "escalate_to": "LGA Coordinator; INEC",
        "minimum_evidence": "PU code, time checked",
        "is_active": True,
    },
    {
        "title": "Result sheet (EC8A) or essential materials missing",
        "description": (
            "[Opening, Accreditation and Voting] Result sheet (EC8A) or other essential "
            "materials missing. Escalate at once."
        ),
        "priority": "P1",
        "escalation_minutes": 5,
        "escalate_to": "Legal Team; INEC",
        "minimum_evidence": "Presiding Officer's response, agent's statement",
        "is_active": True,
    },
    {
        "title": "BVAS failure halting accreditation",
        "description": (
            "[Opening, Accreditation and Voting] BVAS failure not fixed or replaced, "
            "halting accreditation. Verify quickly, then escalate."
        ),
        "priority": "P2",
        "escalation_minutes": 15,
        "escalate_to": "LGA Coordinator; INEC",
        "minimum_evidence": "Failure type, time, number affected",
        "is_active": True,
    },
    {
        "title": "Voting without BVAS accreditation",
        "description": (
            "[Opening, Accreditation and Voting] Voting without BVAS accreditation. "
            "Escalate at once."
        ),
        "priority": "P1",
        "escalation_minutes": 5,
        "escalate_to": "Legal Team; INEC",
        "minimum_evidence": "Agent's written account, time",
        "is_active": True,
    },
    {
        "title": "Voters intimidated/blocked or early voting closure",
        "description": (
            "[Opening, Accreditation and Voting] Voters intimidated, blocked or excluded, "
            "or voting ended early. Verify quickly, then escalate."
        ),
        "priority": "P2",
        "escalation_minutes": 15,
        "escalate_to": "Legal Team; security agencies",
        "minimum_evidence": "Number affected, witness statements",
        "is_active": True,
    },
    {
        "title": "Vote buying at or near polling unit",
        "description": (
            "[Opening, Accreditation and Voting] Vote buying at or near the polling unit. "
            "Verify quickly, then escalate."
        ),
        "priority": "P2",
        "escalation_minutes": 15,
        "escalate_to": "Legal Team; security agencies",
        "minimum_evidence": "Witness account; never photograph a marked ballot without authority",
        "is_active": True,
    },
    # C. Counting and Results Transmission
    {
        "title": "Counting stopped, moved, or out of agents' view",
        "description": (
            "[Counting and Results Transmission] Counting stopped, moved or done out "
            "of agents' view. Escalate at once."
        ),
        "priority": "P1",
        "escalation_minutes": 5,
        "escalate_to": "Legal Team; INEC; security agencies",
        "minimum_evidence": "Agent's account, time, location",
        "is_active": True,
    },
    {
        "title": "EC8A incomplete, altered, or agent denied signing/copy",
        "description": (
            "[Counting and Results Transmission] EC8A not completed, altered, or agent "
            "denied signing or a copy. Escalate at once."
        ),
        "priority": "P1",
        "escalation_minutes": 5,
        "escalate_to": "Legal Team; INEC",
        "minimum_evidence": "Photo of EC8A, agent's statement",
        "is_active": True,
    },
    {
        "title": "Votes recorded exceed BVAS-accredited voters",
        "description": (
            "[Counting and Results Transmission] Votes recorded exceed BVAS-accredited "
            "voters. Escalate at once."
        ),
        "priority": "P1",
        "escalation_minutes": 5,
        "escalate_to": "Legal Team; INEC",
        "minimum_evidence": "EC8A and BVAS accreditation figure",
        "is_active": True,
    },
    {
        "title": "Signed EC8A not transmitted to IReV before departure",
        "description": (
            "[Counting and Results Transmission] Signed EC8A not transmitted to IReV "
            "before officials leave. Escalate at once."
        ),
        "priority": "P1",
        "escalation_minutes": 5,
        "escalate_to": "Legal Team; INEC",
        "minimum_evidence": "EC8A photo, time, reason given",
        "is_active": True,
    },
    {
        "title": "IReV or e-EC8A figures differ from signed EC8A",
        "description": (
            "[Counting and Results Transmission] IReV or electronic template (e-EC8A) "
            "figures differ from signed EC8A. Escalate at once."
        ),
        "priority": "P1",
        "escalation_minutes": 5,
        "escalate_to": "Data Desk; Legal Team",
        "minimum_evidence": "Signed EC8A, screenshot with time",
        "is_active": True,
    },
    # D. Collation and Declaration
    {
        "title": "Forced entry, assault, or unauthorised persons at collation",
        "description": (
            "[Collation and Declaration] Forced entry, assault or unauthorised persons "
            "at a collation centre. Escalate at once."
        ),
        "priority": "P1",
        "escalation_minutes": 5,
        "escalate_to": "State Coordinator; security agencies; INEC",
        "minimum_evidence": "Centre, time, witnesses",
        "is_active": True,
    },
    {
        "title": "Collation result forms (EC8B, EC8C+) missing or destroyed",
        "description": (
            "[Collation and Declaration] Result forms (EC8B, EC8C or higher) removed, "
            "destroyed or missing. Escalate at once."
        ),
        "priority": "P1",
        "escalation_minutes": 5,
        "escalate_to": "Legal Team; INEC",
        "minimum_evidence": "Form type, ward or LGA, agent's statement",
        "is_active": True,
    },
    {
        "title": "Collated figures differ from PU or ward results",
        "description": (
            "[Collation and Declaration] Collated figures differ from polling unit "
            "or ward results. Escalate at once."
        ),
        "priority": "P1",
        "escalation_minutes": 5,
        "escalate_to": "Data Desk; Legal Team",
        "minimum_evidence": "Source forms side by side",
        "is_active": True,
    },
    {
        "title": "Collation suspended, relocated, or agents excluded",
        "description": (
            "[Collation and Declaration] Collation suspended, secretly relocated or "
            "agents excluded. Escalate at once."
        ),
        "priority": "P1",
        "escalation_minutes": 5,
        "escalate_to": "State Coordinator; Legal Team; INEC",
        "minimum_evidence": "Time, reason announced, witnesses",
        "is_active": True,
    },
    {
        "title": "Results cancelled or declared under dispute",
        "description": (
            "[Collation and Declaration] Results cancelled or declared under disputed "
            "circumstances. Escalate at once."
        ),
        "priority": "P1",
        "escalation_minutes": 5,
        "escalate_to": "State Coordinator; Legal Team",
        "minimum_evidence": "Announcement, forms, agent's account",
        "is_active": True,
    },
]


class Command(BaseCommand):
    help = "Seed Adamawa State 2027 IncidentType records from the escalation matrix."

    def add_arguments(self, parser):
        parser.add_argument(
            "--deactivate-missing",
            action="store_true",
            help="Set is_active=False on IncidentType rows not in this matrix.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        created_count = 0
        updated_count = 0
        seeded_titles = []

        for item in INCIDENT_TYPES:
            title = item["title"]
            defaults = {k: v for k, v in item.items() if k != "title"}
            _, created = IncidentType.objects.update_or_create(
                title=title,
                defaults=defaults,
            )
            seeded_titles.append(title)
            if created:
                created_count += 1
            else:
                updated_count += 1

        deactivated_count = 0
        if options["deactivate_missing"]:
            deactivated_count = (
                IncidentType.objects.exclude(title__in=seeded_titles)
                .filter(is_active=True)
                .update(is_active=False)
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Done: {created_count} created, {updated_count} updated, "
                f"{deactivated_count} deactivated."
            )
        )