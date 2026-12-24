from django.urls import path

from . import views

app_name = 'administrator'

urlpatterns = [
    path('administrator_dashboard/', views.administrator_dashboard, name='administrator_dashboard'),
    path('field_agents_list', views.field_agents_list, name='field_agents_list'),
    path(
        "field_agent/<int:pk>/delete/",
        views.delete_field_agent,
        name="delete_field_agent"
    ),
    path('report_admin/', views.report_admin, name='report_admin'),

    path(
        "reports/<int:pk>/",
        views.incident_report_detail,
        name="incident_report_detail"
    ),

    path(
        "reports/<int:pk>/delete/",
        views.incident_report_delete,
        name="incident_report_delete"
    ),


]
