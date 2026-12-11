from dao.interfaces import ILeaveRequestService
from dao.repository import Repository
from entity.employee import Employee
from entity.leave_request import LeaveRequest

COLUMNS = ['LeaveID', 'EmployeeID', 'LeaveType', 'StartDate', 'EndDate', 'Status']


class LeaveRequestService(ILeaveRequestService):
    connection = None

    def __init__(self, context=None):
        if context is not None:
            LeaveRequestService.connection = context.get_connection()
        self.repo = Repository('LeaveRequest', COLUMNS, 'leave_id', self._to_obj, self._to_row, context)

    @staticmethod
    def _to_obj(row):
        return LeaveRequest(row[0], Employee(employee_id=row[1]), row[2], row[3], row[4], row[5])

    @staticmethod
    def _to_row(r):
        return (r.employee_id, r.leave_type, r.start_date, r.end_date, r.status)

    def get_leave_request_by_id(self, leave_request_id):
        return self.repo.get(leave_request_id)

    def get_all_leave_requests(self):
        return self.repo.all()

    def add_leave_request(self, leave_request):
        return self.repo.add(leave_request)

    def update_leave_request(self, leave_request):
        return self.repo.update(leave_request)

    def delete_leave_request(self, leave_request_id):
        return self.repo.delete(leave_request_id)

    def get_leave_requests_for_employee(self, employee_id):
        return self.repo.find('EmployeeID = %s', (employee_id,), lambda r: r.employee_id == employee_id)

    def get_pending_leave_requests(self):
        return self.repo.find("Status = 'Pending'", (), lambda r: r.status == 'Pending')
