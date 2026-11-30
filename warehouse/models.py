from django.db import models
from django.db.models import Q


class Location(models.Model):
    class Kind(models.TextChoices):
        TRANSFER = "transfer", "Transfer"
        STORAGE = "storage", "Storage"

    code = models.CharField(max_length=2, unique=True)
    kind = models.CharField(max_length=20, choices=Kind.choices)
    column = models.CharField(max_length=1)
    row = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["column", "row"]

    def __str__(self) -> str:
        return self.code

    @property
    def is_occupied(self) -> bool:
        return hasattr(self, "pallet") and self.pallet is not None


class Pallet(models.Model):
    pallet_number = models.CharField(max_length=64)
    barcode = models.CharField(max_length=128)
    product_name = models.CharField(max_length=255)
    quantity = models.PositiveIntegerField()
    location = models.OneToOneField(
        Location,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="pallet",
    )
    loaded_at = models.DateTimeField(auto_now_add=True)
    unloaded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["pallet_number"],
                condition=Q(unloaded_at__isnull=True),
                name="unique_in_stock_pallet_number",
            )
        ]
        ordering = ["-loaded_at"]

    def __str__(self) -> str:
        return self.pallet_number

    @property
    def in_stock(self) -> bool:
        return self.unloaded_at is None and self.location_id is not None


class Shuttle(models.Model):
    identifier = models.CharField(max_length=64, unique=True)
    status = models.CharField(max_length=64, default="idle")
    battery_percent = models.PositiveSmallIntegerField(default=100)

    def __str__(self) -> str:
        return self.identifier


class OccupancySnapshot(models.Model):
    date = models.DateField(unique=True)
    occupied_count = models.PositiveSmallIntegerField()
    free_count = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["date"]

    def __str__(self) -> str:
        return f"{self.date}: {self.occupied_count}/{self.occupied_count + self.free_count}"
