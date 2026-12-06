from django.core.management.base import BaseCommand

from api.services import send_due_reminders


class Command(BaseCommand):
    help = "Send 1-hour-before SMS reminders. Run from cron every 5 minutes."

    def handle(self, *args, **options):
        self.stdout.write(f"Sent {send_due_reminders()} reminder(s).")
