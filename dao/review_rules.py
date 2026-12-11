from dao.database_context import NoOpContext
from exception.errors import DuplicateReviewError


class PerformanceReviewService:

    def __init__(self, review_dao, employee_dao, context=None):
        self.review_dao = review_dao
        self.employee_dao = employee_dao
        self.context = context or NoOpContext()

    def submit(self, review):
        review.submit()
        self.employee_dao.get_employee_by_id(review.employee_id)
        if review.reviewer_id is not None:
            self.employee_dao.get_employee_by_id(review.reviewer_id)
        with self.context.transaction():
            for existing in self.review_dao.get_reviews_for_employee(review.employee_id):
                if existing.review_date.year == review.review_date.year:
                    raise DuplicateReviewError(
                        f'Employee {review.employee_id} already has a review in {review.review_date.year}')
            return self.review_dao.add_performance_review(review)
