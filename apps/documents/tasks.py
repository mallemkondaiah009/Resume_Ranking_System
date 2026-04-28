from celery import shared_task

from .services import process_document


@shared_task(bind=True)
def process_candidate_document(self, document_id: int) -> dict:
    return process_document(document_id=document_id, task_id=self.request.id)

