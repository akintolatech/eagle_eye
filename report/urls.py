from django.urls import path

from . import views

app_name = 'report'

urlpatterns = [
    path('report_dashboard/', views.report_dashboard, name='report_dashboard'),
    path("incidents/<int:incident_type_id>/report/", views.incident_report_create, name="incident_report_create"),
    # path("reports/<str:reference>/", views.incident_report_detail, name="incident_report_detail"),
    path(
        'my-reports/',
        views.my_incident_reports,
        name='my_incident_reports'
    ),
]
