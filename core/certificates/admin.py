from django.contrib import admin
from .models import Certificate

@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = (
        "certificate_id", 
        "name", 
        "program", 
        "title", 
        "completion_date", 
        "created_at"
    )
    search_fields = ("name", "email", "certificate_id", "title")
    list_filter = ("program", "completion_date")
    ordering = ("-created_at",)
    readonly_fields = ("certificate_id", "qr_code", "pdf", "created_at")

    fieldsets = (
        ("Student Info", {
            "fields": ("name", "email")
        }),
        ("Program Details", {
            "fields": ("program", "title", "duration", "completion_date")
        }),
        ("Certificate Data", {
            "fields": ("certificate_id", "qr_code", "pdf", "created_at")
        }),
    )
