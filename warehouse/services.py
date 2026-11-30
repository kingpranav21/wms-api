from datetime import date

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import Location, OccupancySnapshot, Pallet


STORAGE_CAPACITY = 24


def storage_counts() -> tuple[int, int]:
    occupied = Pallet.objects.filter(
        unloaded_at__isnull=True,
        location__kind=Location.Kind.STORAGE,
    ).count()
    return occupied, STORAGE_CAPACITY - occupied


def record_today_occupancy() -> OccupancySnapshot:
    occupied, free = storage_counts()
    snapshot, _ = OccupancySnapshot.objects.update_or_create(
        date=date.today(),
        defaults={"occupied_count": occupied, "free_count": free},
    )
    return snapshot


@transaction.atomic
def load_pallet(
    *,
    pallet_number: str,
    barcode: str,
    product_name: str,
    quantity: int,
    destination: str,
) -> Pallet:
    try:
        location = Location.objects.select_for_update().get(code=destination)
    except Location.DoesNotExist as exc:
        raise ValidationError({"destination": "Location does not exist."}) from exc

    if location.kind != Location.Kind.STORAGE:
        raise ValidationError({"destination": "Destination must be a storage location (not A1)."})

    if hasattr(location, "pallet") and location.pallet is not None and location.pallet.unloaded_at is None:
        raise ValidationError({"destination": f"Location {destination} is already occupied."})

    if Pallet.objects.filter(pallet_number=pallet_number, unloaded_at__isnull=True).exists():
        raise ValidationError({"pallet_number": "A pallet with this number is already in stock."})

    pallet = Pallet.objects.create(
        pallet_number=pallet_number,
        barcode=barcode,
        product_name=product_name,
        quantity=quantity,
        location=location,
    )
    record_today_occupancy()
    return pallet


@transaction.atomic
def unload_pallet(*, location_code: str) -> Pallet:
    try:
        location = Location.objects.select_for_update().get(code=location_code)
    except Location.DoesNotExist as exc:
        raise ValidationError({"location": "Location does not exist."}) from exc

    if location.kind != Location.Kind.STORAGE:
        raise ValidationError({"location": "Unload requires a storage location."})

    try:
        pallet = location.pallet
    except Pallet.DoesNotExist as exc:
        raise ValidationError({"location": f"Location {location_code} is empty."}) from exc

    if pallet.unloaded_at is not None:
        raise ValidationError({"location": f"Location {location_code} is empty."})

    pallet.location = None
    pallet.unloaded_at = timezone.now()
    pallet.save(update_fields=["location", "unloaded_at"])
    record_today_occupancy()
    return pallet
