from dao.interfaces import IPerformanceReviewService
from dao.repository import Repository
from entity.employee import Employee
from entity.performance_review import PerformanceReview

COLUMNS = ['ReviewID', 'EmployeeID', 'ReviewerID', 'ReviewDate', 'Rating', 'Comments']


class PerformanceReviewService(IPerformanceReviewService):
    connection = None

    def __init__(self, context=None):
        if context is not None:
            PerformanceReviewService.connection = context.get_connection()
        self.repo = Repository('PerformanceReview', COLUMNS, 'review_id', self._to_obj, self._to_row, context)

    @staticmethod
    def _to_obj(row):
        reviewer = Employee(employee_id=row[2]) if row[2] is not None else None
        return PerformanceReview(row[0], Employee(employee_id=row[1]), reviewer, row[3], row[4], row[5])

    @staticmethod
    def _to_row(r):
        return (r.employee_id, r.reviewer_id, r.review_date, r.rating, r.comments)

    def get_performance_review_by_id(self, performance_review_id):
        return self.repo.get(performance_review_id)

    def get_all_performance_reviews(self):
        return self.repo.all()

    def add_performance_review(self, performance_review):
        return self.repo.add(performance_review)

    def update_performance_review(self, performance_review):
        return self.repo.update(performance_review)

    def delete_performance_review(self, performance_review_id):
        return self.repo.delete(performance_review_id)

    def get_reviews_for_employee(self, employee_id):
        return self.repo.find('EmployeeID = %s', (employee_id,), lambda r: r.employee_id == employee_id)
