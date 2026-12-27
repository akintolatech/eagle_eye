import mimetypes
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .forms import IncidentReportForm
from .models import IncidentReport, IncidentType, ReportMedia
from .serializers import IncidentTypeSerializer


def _detect_media_type(uploaded_file):
    content_type = (uploaded_file.content_type or "").lower()
    if not content_type:
        guessed, _ = mimetypes.guess_type(uploaded_file.name)
        content_type = (guessed or "").lower()

    if content_type.startswith("audio/"):
        return "AUDIO"
    if content_type.startswith("video/"):
        return "VIDEO"
    return "IMAGE"


@login_required
def report_dashboard(request):
    incident_types = IncidentType.objects.filter(is_active=True).only(
        "id", "title", "priority"
    )
    context = {
        "active_menu": "dashboard",
        "incident_types": incident_types,
    }
    return render(request, "report/report_dashboard.html", context)


@login_required
def incident_report_create(request, incident_type_id):
    incident_type = get_object_or_404(
        IncidentType, pk=incident_type_id, is_active=True
    )

    if request.method == "POST":
        form = IncidentReportForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            files = request.FILES.getlist("media_files")
            with transaction.atomic():
                report = form.save(commit=False)
                report.agent = request.user
                report.incident_type = incident_type
                report.save()

                media_objs = [
                    ReportMedia(
                        report=report,
                        media_type=_detect_media_type(f),
                        file=f,
                    )
                    for f in files
                ]
                if media_objs:
                    ReportMedia.objects.bulk_create(media_objs)

            messages.success(
                request,
                f"Report {report.reference} submitted. Escalation SLA: {incident_type.escalation_minutes} min.",
            )
            return redirect("report:report_dashboard")
    else:
        form = IncidentReportForm(user=request.user)

    context = {
        "active_menu": "dashboard",
        "incident_type": incident_type,
        "form": form,
    }
    return render(request, "report/incident_detail_form.html", context)


# @login_required
# def incident_report_detail(request, reference):
#     report = get_object_or_404(
#         IncidentReport.objects.select_related(
#             "incident_type", "agent", "lga", "ward"
#         ).prefetch_related("media"),
#         reference=reference,
#     )
#     return render(request, "report/incident_report_detail.html", {"report": report})
#


@login_required
def my_incident_reports(request):
    reports_list = IncidentReport.objects.filter(
        agent=request.user
    ).select_related(
        'incident_type',
        'lga',
        'ward'
    ).order_by('-submitted_at')

    paginator = Paginator(reports_list, 10)

    page_number = request.GET.get('page')
    reports = paginator.get_page(page_number)

    context = {
        'reports': reports,
        'active_menu': 'report',
    }

    return render(request, 'report/my_reports.html', context)



# APIs
class IncidentTypeListView(generics.ListAPIView):

    serializer_class = IncidentTypeSerializer
    permission_classes = [IsAuthenticated]

    queryset = IncidentType.objects.filter(
        is_active=True
    ).order_by('priority', 'title')


class IncidentTypeDetailView(generics.RetrieveAPIView):

    serializer_class = IncidentTypeSerializer
    permission_classes = [IsAuthenticated]

    queryset = IncidentType.objects.filter(
        is_active=True
    )













