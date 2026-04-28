from asgiref.sync import sync_to_async
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response

from adrf.views import APIView

from apps.jobs.models import Job
from apps.rag.llm import generate_interview_questions
from apps.rag.retrievers import semantic_candidate_search

from .models import Candidate
from .serializers import (
    CandidateSearchSerializer,
    CandidateSerializer,
    InterviewQuestionRequestSerializer,
)


class CandidateListCreateView(APIView):
    async def get(self, request):
        def serialize_candidates() -> list[dict]:
            queryset = Candidate.objects.all()[:100]
            return CandidateSerializer(queryset, many=True).data

        return Response(await sync_to_async(serialize_candidates)())

    async def post(self, request):
        serializer = CandidateSerializer(data=request.data)
        await sync_to_async(serializer.is_valid)(raise_exception=True)
        candidate = await sync_to_async(serializer.save)()
        return Response(CandidateSerializer(candidate).data, status=status.HTTP_201_CREATED)


class CandidateDetailView(APIView):
    async def get(self, request, pk: int):
        candidate = await sync_to_async(get_object_or_404)(Candidate, pk=pk)
        return Response(CandidateSerializer(candidate).data)

    async def patch(self, request, pk: int):
        candidate = await sync_to_async(get_object_or_404)(Candidate, pk=pk)
        serializer = CandidateSerializer(candidate, data=request.data, partial=True)
        await sync_to_async(serializer.is_valid)(raise_exception=True)
        candidate = await sync_to_async(serializer.save)()
        return Response(CandidateSerializer(candidate).data)


class CandidateSemanticSearchView(APIView):
    async def post(self, request):
        serializer = CandidateSearchSerializer(data=request.data)
        await sync_to_async(serializer.is_valid)(raise_exception=True)
        data = serializer.validated_data

        results = await semantic_candidate_search(
            query=data["query"],
            top_k=data["top_k"],
            required_skills=data["required_skills"],
            bias_blind=data["bias_blind"],
        )
        return Response({"query": data["query"], "results": results})


class CandidateInterviewQuestionView(APIView):
    async def post(self, request, pk: int):
        candidate = await sync_to_async(get_object_or_404)(Candidate, pk=pk)
        serializer = InterviewQuestionRequestSerializer(data=request.data)
        await sync_to_async(serializer.is_valid)(raise_exception=True)
        data = serializer.validated_data

        job = None
        if data.get("job_id"):
            job = await sync_to_async(get_object_or_404)(Job, pk=data["job_id"])

        questions = await generate_interview_questions(
            candidate=candidate,
            job=job,
            focus_areas=data["focus_areas"],
            question_count=data["question_count"],
        )
        return Response({"candidate_id": candidate.id, "questions": questions})

