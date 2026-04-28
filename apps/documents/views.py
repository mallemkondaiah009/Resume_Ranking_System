from asgiref.sync import sync_to_async
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response

from adrf.views import APIView

from .models import CandidateDocument
from .serializers import CandidateDocumentSerializer, DocumentUploadSerializer, InterviewNoteSerializer
from .services import create_interview_note, create_uploaded_document
from .tasks import process_candidate_document


class DocumentUploadView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    async def post(self, request):
        serializer = DocumentUploadSerializer(data=request.data)
        await sync_to_async(serializer.is_valid)(raise_exception=True)
        data = serializer.validated_data

        document = await sync_to_async(create_uploaded_document)(
            uploaded_file=data["file"],
            document_type=data["document_type"],
            candidate_id=data.get("candidate_id"),
        )
        task = process_candidate_document.delay(document.id)
        response = CandidateDocumentSerializer(document).data
        response["task_id"] = task.id
        return Response(response, status=status.HTTP_202_ACCEPTED)


class InterviewNoteCreateView(APIView):
    async def post(self, request):
        serializer = InterviewNoteSerializer(data=request.data)
        await sync_to_async(serializer.is_valid)(raise_exception=True)
        data = serializer.validated_data
        document = await sync_to_async(create_interview_note)(
            candidate_id=data["candidate_id"],
            note=data["note"],
            metadata=data.get("metadata") or {},
        )
        task = process_candidate_document.delay(document.id)
        response = CandidateDocumentSerializer(document).data
        response["task_id"] = task.id
        return Response(response, status=status.HTTP_202_ACCEPTED)


class DocumentListView(APIView):
    async def get(self, request):
        def serialize_documents() -> list[dict]:
            queryset = CandidateDocument.objects.select_related("candidate").all()[:100]
            return CandidateDocumentSerializer(queryset, many=True).data

        return Response(await sync_to_async(serialize_documents)())


class DocumentDetailView(APIView):
    async def get(self, request, pk: int):
        document = await sync_to_async(get_object_or_404)(CandidateDocument.objects.select_related("candidate"), pk=pk)
        return Response(CandidateDocumentSerializer(document).data)

