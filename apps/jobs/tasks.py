from celery import shared_task

from .scoring import score_job_candidates


@shared_task(bind=True)
def match_job_candidates(self, job_id: int, top_k: int = 10) -> dict:
    result = score_job_candidates(job_id=job_id, top_k=top_k)
    result["celery_task_id"] = self.request.id
    return result

