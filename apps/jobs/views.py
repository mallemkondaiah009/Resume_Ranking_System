from asgiref.sync import sync_to_async
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response

from adrf.views import APIView

from .models import CandidateMatch, Job
from .serializers import CandidateMatchSerializer, JobSerializer, MatchCandidatesRequestSerializer
from .tasks import match_job_candidates


class JobListCreateView(APIView):
    async def get(self, request):
        def serialize_jobs() -> list[dict]:
            queryset = Job.objects.all()[:100]
            return JobSerializer(queryset, many=True).data

        return Response(await sync_to_async(serialize_jobs)())

    async def post(self, request):
        serializer = JobSerializer(data=request.data)
        await sync_to_async(serializer.is_valid)(raise_exception=True)
        job = await sync_to_async(serializer.save)()
        return Response(JobSerializer(job).data, status=status.HTTP_201_CREATED)


class JobDetailView(APIView):
    async def get(self, request, pk: int):
        job = await sync_to_async(get_object_or_404)(Job, pk=pk)
        return Response(JobSerializer(job).data)

    async def patch(self, request, pk: int):
        job = await sync_to_async(get_object_or_404)(Job, pk=pk)
        serializer = JobSerializer(job, data=request.data, partial=True)
        await sync_to_async(serializer.is_valid)(raise_exception=True)
        job = await sync_to_async(serializer.save)()
        return Response(JobSerializer(job).data)


class JobMatchCandidatesView(APIView):
    async def post(self, request, pk: int):
        await sync_to_async(get_object_or_404)(Job, pk=pk)
        serializer = MatchCandidatesRequestSerializer(data=request.data)
        await sync_to_async(serializer.is_valid)(raise_exception=True)
        task = match_job_candidates.delay(pk, serializer.validated_data["top_k"])
        return Response({"job_id": pk, "task_id": task.id, "status": "queued"}, status=status.HTTP_202_ACCEPTED)


class JobMatchesView(APIView):
    async def get(self, request, pk: int):
        await sync_to_async(get_object_or_404)(Job, pk=pk)

        def serialize_matches() -> list[dict]:
            queryset = CandidateMatch.objects.select_related("candidate", "job").filter(job_id=pk)
            return CandidateMatchSerializer(queryset, many=True).data

        return Response(await sync_to_async(serialize_matches)())

