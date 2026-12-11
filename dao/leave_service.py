from dao.database_context import NoOpContext
from exception.errors import (InsufficientLeaveBalanceError, InvalidLeaveRequestError,
                              UnauthorizedApprovalError)


class LeaveService:

    def __init__(self, leave_dao, employee_dao, context=None, annual_days=20):
        self.leave_dao = leave_dao
        self.employee_dao = employee_dao
        self.context = context or NoOpContext()
        self.annual_days = annual_days

    def get_leave_balance(self, employee_id, leave_type, year):
        used = sum(r.calculate_days() for r in self.leave_dao.get_leave_requests_for_employee(employee_id)
                   if r.status == 'Approved' and r.leave_type == leave_type and r.start_date.year == year)
        return self.annual_days - used

    def request_leave(self, request):
        self.employee_dao.get_employee_by_id(request.employee_id)
        days = request.calculate_days()
        with self.context.transaction():
            existing = self.leave_dao.get_leave_requests_for_employee(request.employee_id)
            request.ensure_no_overlap_with(existing)
            remaining = self.get_leave_balance(request.employee_id, request.leave_type, request.start_date.year)
            if days > remaining:
                raise InsufficientLeaveBalanceError(
                    f'Requested {days} day(s) of {request.leave_type} leave but only {remaining} remaining')
            request.status = 'Pending'
            return self.leave_dao.add_leave_request(request)

    def approve_leave(self, leave_id, approver_id):
        with self.context.transaction():
            request = self._load_for_decision(leave_id, approver_id)
            days = request.calculate_days()
            remaining = self.get_leave_balance(request.employee_id, request.leave_type, request.start_date.year)
            if days > remaining:
                raise InsufficientLeaveBalanceError(
                    f'Cannot approve: {days} day(s) requested but only {remaining} remaining')
            request.ensure_no_overlap_with(self.leave_dao.get_leave_requests_for_employee(request.employee_id))
            request.approve()
            self.leave_dao.update_leave_request(request)
            return request

    def reject_leave(self, leave_id, approver_id):
        with self.context.transaction():
            request = self._load_for_decision(leave_id, approver_id)
            request.reject()
            self.leave_dao.update_leave_request(request)
            return request

    def _load_for_decision(self, leave_id, approver_id):
        request = self.leave_dao.get_leave_request_by_id(leave_id)
        requester = self.employee_dao.get_employee_by_id(request.employee_id)
        if requester.manager_id != approver_id:
            raise UnauthorizedApprovalError(
                f'Employee {approver_id} is not the manager of employee {requester.employee_id}')
        if request.status != 'Pending':
            raise InvalidLeaveRequestError(f'Leave request {leave_id} is already {request.status}')
        return request
