from exception.errors import InvalidTimesheetError


class TimesheetService:
    def __init__(self, timesheet_dao, employee_dao):
        self.timesheet_dao = timesheet_dao
        self.employee_dao = employee_dao

    def submit(self, timesheet):
        self.employee_dao.get_employee_by_id(timesheet.employee_id)
        hours = timesheet.hours_worked
        if hours < 0 or hours > 24:
            raise InvalidTimesheetError(f'Hours worked must be between 0 and 24 (got {hours})')
        if timesheet.overtime_hours < 0:
            raise InvalidTimesheetError('Overtime hours cannot be negative')
        return self.timesheet_dao.add_timesheet(timesheet)
