from rest_framework import serializers

from .models import Location, OccupancySnapshot, Pallet, Shuttle


class PalletSerializer(serializers.ModelSerializer):
    location_code = serializers.CharField(source="location.code", read_only=True, allow_null=True)

    class Meta:
        model = Pallet
        fields = (
            "id",
            "pallet_number",
            "barcode",
            "product_name",
            "quantity",
            "location_code",
            "loaded_at",
            "unloaded_at",
        )


class LocationSerializer(serializers.ModelSerializer):
    occupied = serializers.SerializerMethodField()
    pallet = PalletSerializer(read_only=True, allow_null=True)

    class Meta:
        model = Location
        fields = ("code", "kind", "column", "row", "occupied", "pallet")

    def get_occupied(self, obj: Location) -> bool:
        if obj.kind == Location.Kind.TRANSFER:
            return False
        return hasattr(obj, "pallet") and obj.pallet is not None and obj.pallet.unloaded_at is None


class LoadSerializer(serializers.Serializer):
    pallet_number = serializers.CharField(max_length=64)
    barcode = serializers.CharField(max_length=128)
    product_name = serializers.CharField(max_length=255)
    quantity = serializers.IntegerField(min_value=1)
    destination = serializers.CharField(max_length=2)

    def validate_destination(self, value: str) -> str:
        return value.upper().strip()


class UnloadSerializer(serializers.Serializer):
    location = serializers.CharField(max_length=2)

    def validate_location(self, value: str) -> str:
        return value.upper().strip()


class ShuttleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shuttle
        fields = ("identifier", "status", "battery_percent")


class OccupancySnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = OccupancySnapshot
        fields = ("date", "occupied_count", "free_count")


class DashboardStatsSerializer(serializers.Serializer):
    occupied = serializers.IntegerField()
    free = serializers.IntegerField()
    total_storage = serializers.IntegerField()
    history = OccupancySnapshotSerializer(many=True)
    pallets = PalletSerializer(many=True)
