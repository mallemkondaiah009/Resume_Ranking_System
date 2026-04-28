from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework.response import Response

from adrf.views import APIView
from celery.result import AsyncResult


class HealthCheckView(APIView):
    async def get(self, request):
        return Response({"status": "ok"})


class TaskStatusView(APIView):
    async def get(self, request, task_id: str):
        result = AsyncResult(task_id)
        payload = {
            "task_id": task_id,
            "status": result.status,
            "ready": result.ready(),
            "successful": result.successful() if result.ready() else False,
        }
        if result.ready():
            payload["result"] = result.result if result.successful() else str(result.result)
        return Response(payload)


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", HealthCheckView.as_view(), name="health-check"),
    path("api/tasks/<str:task_id>/", TaskStatusView.as_view(), name="task-status"),
    path("api/candidates/", include("apps.candidates.urls")),
    path("api/documents/", include("apps.documents.urls")),
    path("api/jobs/", include("apps.jobs.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
