from django.contrib import admin
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from accounts.views import LoginView, MeView, UserDetailView, UserListCreateView
from warehouse.views import (
    DashboardStatsView,
    HealthView,
    LoadView,
    LocationDetailView,
    RootView,
    ShuttleView,
    UnloadView,
    WarehouseMapView,
)

urlpatterns = [
    path("", RootView.as_view(), name="root"),
    path("admin/", admin.site.urls),
    path("health/", HealthView.as_view(), name="health"),
    path("api/auth/login/", LoginView.as_view(), name="login"),
    path("api/auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/auth/me/", MeView.as_view(), name="me"),
    path("api/warehouse/", WarehouseMapView.as_view(), name="warehouse"),
    path("api/locations/<str:code>/", LocationDetailView.as_view(), name="location-detail"),
    path("api/operations/load/", LoadView.as_view(), name="load"),
    path("api/operations/unload/", UnloadView.as_view(), name="unload"),
    path("api/shuttle/", ShuttleView.as_view(), name="shuttle"),
    path("api/dashboard/stats/", DashboardStatsView.as_view(), name="dashboard-stats"),
    path("api/users/", UserListCreateView.as_view(), name="users"),
    path("api/users/<int:pk>/", UserDetailView.as_view(), name="user-detail"),
]
