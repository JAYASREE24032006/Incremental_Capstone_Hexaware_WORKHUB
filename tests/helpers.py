from datetime import date
from unittest.mock import Mock

from dao.interfaces import IEmployeeService
from dao.interfaces import ILeaveRequestService
from dao.interfaces import IPerformanceReviewService
from dao.interfaces import ITimesheetService
from entity.employee import Employee
from entity.leave_request import LeaveRequest
from entity.performance_review import PerformanceReview
from entity.timesheet import Timesheet


def employee(employee_id, manager_id=None, dept=1, salary=600000, first='E'):
    manager = Employee(employee_id=manager_id) if manager_id else None
    return Employee(employee_id, f'{first}{employee_id}', 'Test', f'e{employee_id}@x.example', dept, manager,
                    date(2020, 1, 1), salary)


def leave(leave_id=None, emp=2, start=(2026, 1, 1), end=(2026, 1, 2), status='Pending', leave_type='Annual'):
    return LeaveRequest(leave_id, Employee(employee_id=emp), leave_type, date(*start), date(*end), status)


def review(emp=2, reviewer=1, when=(2026, 1, 1), rating=3):
    return PerformanceReview(None, Employee(employee_id=emp), Employee(employee_id=reviewer), date(*when), rating, 'ok')


def timesheet(emp=2, hours=8, overtime=0, when=(2026, 11, 2)):
    return Timesheet(None, Employee(employee_id=emp), date(*when), hours, overtime)


def employee_dao_mock(*employees):
    from exception.errors import EmployeeNotFoundError
    by_id = {e.employee_id: e for e in employees}
    dao = Mock(spec=IEmployeeService)

    def get(employee_id):
        if employee_id not in by_id:
            raise EmployeeNotFoundError(f'Employee ID {employee_id} not found')
        return by_id[employee_id]
    dao.get_employee_by_id.side_effect = get
    return dao


def leave_dao_mock(existing=(), by_id=None):
    dao = Mock(spec=ILeaveRequestService)
    dao.get_leave_requests_for_employee.side_effect = lambda emp_id: [r for r in existing if r.employee_id == emp_id]
    dao.add_leave_request.return_value = 100
    if by_id is not None:
        dao.get_leave_request_by_id.return_value = by_id
    return dao


def review_dao_mock(existing=()):
    dao = Mock(spec=IPerformanceReviewService)
    dao.get_reviews_for_employee.side_effect = lambda emp_id: [r for r in existing if r.employee_id == emp_id]
    dao.add_performance_review.return_value = 1
    return dao


def timesheet_dao_mock(rows=()):
    dao = Mock(spec=ITimesheetService)
    dao.get_timesheets_for_employee.side_effect = (
        lambda emp_id, start, end: [t for t in rows if t.employee_id == emp_id and start <= t.work_date <= end])
    dao.add_timesheet.return_value = 1
    return dao
