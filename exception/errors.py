

class InvalidLeaveRequestError(Exception):
    pass


class InsufficientLeaveBalanceError(Exception):
    pass


class InvalidTimesheetError(Exception):
    pass


class UnauthorizedApprovalError(Exception):
    pass


class DuplicateReviewError(Exception):
    pass


class EmployeeNotFoundError(Exception):
    pass


class CircularReportingError(Exception):
    pass


class RecordNotFoundError(Exception):
    pass


class DatabaseError(Exception):
    pass
