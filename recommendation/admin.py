from django.contrib import admin
from .models import CropRecommendation


@admin.register(CropRecommendation)
class CropRecommendationAdmin(admin.ModelAdmin):

    # Columns shown in admin list view
    list_display = (
        "recommended_crop",
        "district",
        "soil",
        "rainfall",
        "temperature",
        "humidity",
        "confidence",
        "profit",
        "risk",
        "created_at"
    )

    # Filters on right side
    list_filter = (
        "district",
        "soil",
        "rainfall",
        "risk",
        "recommended_crop",
        "created_at"
    )

    # Search bar
    search_fields = (
        "recommended_crop",
        "district",
        "soil"
    )

    # Sorting (latest first)
    ordering = ("-created_at",)

    # Read-only fields
    readonly_fields = ("created_at",)