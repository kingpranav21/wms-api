from datetime import date, timedelta

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAuditorOrAdmin, IsTechnicianOrAdmin

from .models import Location, OccupancySnapshot, Pallet, Shuttle
from .serializers import (
    DashboardStatsSerializer,
    LoadSerializer,
    LocationSerializer,
    OccupancySnapshotSerializer,
    PalletSerializer,
    ShuttleSerializer,
    UnloadSerializer,
)
from .services import load_pallet, storage_counts, unload_pallet


class HealthView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        return Response({"status": "ok"})


class RootView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        return Response(
            {
                "service": "wms-api",
                "status": "ok",
                "endpoints": {
                    "health": {"method": "GET", "path": "/health/"},
                    "login": {"method": "POST", "path": "/api/auth/login/"},
                    "refresh": {"method": "POST", "path": "/api/auth/refresh/"},
                    "me": {"method": "GET", "path": "/api/auth/me/"},
                    "warehouse": {"method": "GET", "path": "/api/warehouse/"},
                    "location": {"method": "GET", "path": "/api/locations/<code>/"},
                    "load": {"method": "POST", "path": "/api/operations/load/"},
                    "unload": {"method": "POST", "path": "/api/operations/unload/"},
                    "shuttle": {"method": "GET", "path": "/api/shuttle/"},
                    "dashboard": {"method": "GET", "path": "/api/dashboard/stats/"},
                    "users": {"methods": ["GET", "POST"], "path": "/api/users/"},
                    "user_detail": {
                        "methods": ["GET", "PATCH", "DELETE"],
                        "path": "/api/users/<id>/",
                    },
                },
            }
        )




class WarehouseMapView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        locations = Location.objects.select_related("pallet").all()
        return Response(
            {
                "locations": LocationSerializer(locations, many=True).data,
                "columns": ["A", "B", "C", "D", "E"],
                "rows": [1, 2, 3, 4, 5],
            }
        )


class LocationDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, code: str):
        try:
            location = Location.objects.select_related("pallet").get(code=code.upper())
        except Location.DoesNotExist:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(LocationSerializer(location).data)


class LoadView(APIView):
    permission_classes = [IsTechnicianOrAdmin]

    def post(self, request):
        serializer = LoadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        pallet = load_pallet(
            pallet_number=data["pallet_number"],
            barcode=data["barcode"],
            product_name=data["product_name"],
            quantity=data["quantity"],
            destination=data["destination"],
        )
        return Response(
            {
                "detail": f"Pallet {pallet.pallet_number} loaded to {data['destination']}.",
                "pallet": PalletSerializer(pallet).data,
            },
            status=status.HTTP_201_CREATED,
        )


class UnloadView(APIView):
    permission_classes = [IsTechnicianOrAdmin]

    def post(self, request):
        serializer = UnloadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        pallet = unload_pallet(location_code=serializer.validated_data["location"])
        return Response(
            {
                "detail": f"Pallet {pallet.pallet_number} unloaded via A1.",
                "pallet": PalletSerializer(pallet).data,
            }
        )


class ShuttleView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        shuttle = Shuttle.objects.first()
        if not shuttle:
            return Response({"detail": "Shuttle not configured."}, status=status.HTTP_404_NOT_FOUND)
        return Response(ShuttleSerializer(shuttle).data)


class DashboardStatsView(APIView):
    permission_classes = [IsAuditorOrAdmin]

    def get(self, request):
        occupied, free = storage_counts()
        start = date.today() - timedelta(days=6)
        history = OccupancySnapshot.objects.filter(date__gte=start, date__lte=date.today())
        pallets = Pallet.objects.filter(unloaded_at__isnull=True).select_related("location")
        payload = {
            "occupied": occupied,
            "free": free,
            "total_storage": 24,
            "history": OccupancySnapshotSerializer(history, many=True).data,
            "pallets": PalletSerializer(pallets, many=True).data,
        }
        return Response(DashboardStatsSerializer(payload).data)
