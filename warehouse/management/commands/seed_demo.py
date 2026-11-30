import os
from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import User
from warehouse.models import Location, OccupancySnapshot, Pallet, Shuttle
from warehouse.services import record_today_occupancy


COLUMNS = ["A", "B", "C", "D", "E"]
ROWS = [1, 2, 3, 4, 5]


class Command(BaseCommand):
    help = (
        "Idempotently seed warehouse grid, shuttle, occupancy history, "
        "sample pallets, and demo accounts from EVAL_* env vars."
    )

    def handle(self, *args, **options):
        with transaction.atomic():
            self._seed_locations()
            self._seed_shuttle()
            self._seed_demo_users()
            self._seed_sample_pallets()
            self._seed_history()
        self.stdout.write(self.style.SUCCESS("Demo data ready."))

    def _seed_locations(self):
        for col in COLUMNS:
            for row in ROWS:
                code = f"{col}{row}"
                kind = Location.Kind.TRANSFER if code == "A1" else Location.Kind.STORAGE
                Location.objects.update_or_create(
                    code=code,
                    defaults={"kind": kind, "column": col, "row": row},
                )

    def _seed_shuttle(self):
        Shuttle.objects.update_or_create(
            identifier="SHUTTLE-01",
            defaults={"status": "idle", "battery_percent": 87},
        )

    def _seed_demo_users(self):
        specs = [
            (
                os.environ.get("EVAL_ADMIN_USERNAME", "demo_admin"),
                os.environ.get("EVAL_ADMIN_PASSWORD"),
                User.Role.ADMIN,
            ),
            (
                os.environ.get("EVAL_AUDITOR_USERNAME", "demo_auditor"),
                os.environ.get("EVAL_AUDITOR_PASSWORD"),
                User.Role.AUDITOR,
            ),
            (
                os.environ.get("EVAL_TECHNICIAN_USERNAME", "demo_technician"),
                os.environ.get("EVAL_TECHNICIAN_PASSWORD"),
                User.Role.TECHNICIAN,
            ),
        ]
        for username, password, role in specs:
            if not password:
                self.stdout.write(
                    self.style.WARNING(
                        f"No password env for {username}; skipping password update "
                        "(set EVAL_*_PASSWORD for local/eval use)."
                    )
                )
                user, created = User.objects.get_or_create(
                    username=username,
                    defaults={"role": role, "is_active": True},
                )
                if created:
                    user.set_password("changeme-local-only")
                    user.role = role
                    user.save()
                continue

            user, created = User.objects.get_or_create(
                username=username,
                defaults={"role": role, "is_active": True},
            )
            user.role = role
            user.is_active = True
            user.set_password(password)
            if role == User.Role.ADMIN:
                user.is_staff = True
            user.save()
            action = "Created" if created else "Updated"
            self.stdout.write(f"{action} demo user {username} ({role})")

    def _seed_sample_pallets(self):
        """Place a few pallets if the warehouse is empty (idempotent)."""
        in_stock = Pallet.objects.filter(unloaded_at__isnull=True).count()
        if in_stock > 0:
            return

        samples = [
            ("PLT-1001", "BC-1001", "Widget Alpha", 40, "B2"),
            ("PLT-1002", "BC-1002", "Widget Beta", 25, "C3"),
            ("PLT-1003", "BC-1003", "Gadget Gamma", 12, "E5"),
        ]
        for number, barcode, name, qty, code in samples:
            location = Location.objects.get(code=code)
            Pallet.objects.create(
                pallet_number=number,
                barcode=barcode,
                product_name=name,
                quantity=qty,
                location=location,
            )

    def _seed_history(self):
        """Seed past 6 days of occupancy; today mirrors live counts."""
        # Synthetic history approaching today's seeded occupancy (~3 occupied).
        past = [
            (6, 5, 19),
            (5, 7, 17),
            (4, 6, 18),
            (3, 8, 16),
            (2, 4, 20),
            (1, 5, 19),
        ]
        today = date.today()
        for days_ago, occupied, free in past:
            OccupancySnapshot.objects.update_or_create(
                date=today - timedelta(days=days_ago),
                defaults={"occupied_count": occupied, "free_count": free},
            )
        record_today_occupancy()
