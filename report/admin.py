
from django.contrib import admin
from .models import (
    LGA,
    Ward,
    IncidentType,
    IncidentReport,
    ReportMedia,
)


# ==========================================
# 1. LGA ADMIN
# ==========================================

@admin.register(LGA)
class LGAAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'is_active',
        'created_at',
        'ward_count',
    )

    list_filter = ('is_active',)

    search_fields = ('name',)

    ordering = ('name',)

    def ward_count(self, obj):
        return obj.wards.count()

    ward_count.short_description = 'Total Wards'


# ==========================================
# 2. WARD ADMIN
# ==========================================

@admin.register(Ward)
class WardAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'lga',
        'is_active',
        'created_at',
    )

    list_filter = (
        'lga',
        'is_active',
    )

    search_fields = (
        'name',
        'lga__name',
    )

    ordering = ('lga__name', 'name')

    autocomplete_fields = ('lga',)


# ==========================================
# 3. INCIDENT TYPE ADMIN
# ==========================================

@admin.register(IncidentType)
class IncidentTypeAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'priority',
        'escalation_minutes',
        'escalate_to',
        'is_active',
        'created_at',
    )

    list_filter = (
        'priority',
        'is_active',
    )

    search_fields = (
        'title',
        'description',
        'escalate_to',
    )

    ordering = ('priority', 'title')

    list_editable = (
        'priority',
        'is_active',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )


# ==========================================
# 4. REPORT MEDIA INLINE
# ==========================================

class ReportMediaInline(admin.TabularInline):

    model = ReportMedia

    extra = 0

    fields = (
        'media_type',
        'file',
        'uploaded_at',
    )

    readonly_fields = ('uploaded_at',)


# ==========================================
# 5. INCIDENT REPORT ADMIN
# ==========================================

@admin.register(IncidentReport)
class IncidentReportAdmin(admin.ModelAdmin):

    list_display = (
        'reference',
        'incident_type',
        'agent',
        'lga',
        'ward',
        'visibility',
        'status',
        'incident_datetime',
        'submitted_at',
    )

    list_filter = (
        'status',
        'visibility',
        'incident_type__priority',
        'incident_type',
        'lga',
        'ward',
        'submitted_at',
    )

    search_fields = (
        'reference',
        'agent__username',
        'agent__email',
        'incident_type__title',
        'lga__name',
        'ward__name',
        'description',
        'polling_unit_code',
    )

    ordering = ('-submitted_at',)

    date_hierarchy = 'submitted_at'

    readonly_fields = (
        'reference',
        'submitted_at',
        'escalation_deadline',
        'escalated_at',
    )

    autocomplete_fields = (
        'agent',
        'incident_type',
        'lga',
        'ward',
    )

    list_per_page = 30

    inlines = (ReportMediaInline,)

    fieldsets = (
        ('Report Information', {
            'fields': (
                'reference',
                'agent',
                'incident_type',
                'description',
                'people_affected',
                'visibility',
                'action_taken',
            )
        }),

        ('Incident Location', {
            'fields': (
                'lga',
                'ward',
                'polling_unit_code',
            )
        }),

        ('Incident Timeline', {
            'fields': (
                'incident_datetime',
                'submitted_at',
                'escalation_deadline',
                'escalated_at',
            )
        }),

        ('Verification and Escalation', {
            'fields': (
                'status',
                'admin_notes',
            )
        }),
    )


# ==========================================
# 6. REPORT MEDIA ADMIN
# ==========================================

@admin.register(ReportMedia)
class ReportMediaAdmin(admin.ModelAdmin):

    list_display = (
        'report',
        'media_type',
        'file',
        'uploaded_at',
    )

    list_filter = (
        'media_type',
        'uploaded_at',
    )

    search_fields = (
        'report__reference',
        'report__agent__username',
    )

    readonly_fields = ('uploaded_at',)

    date_hierarchy = 'uploaded_at'

    list_per_page = 30
