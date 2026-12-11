from dao.interfaces import ITimesheetService
from dao.repository import Repository
from entity.employee import Employee
from entity.timesheet import Timesheet

COLUMNS = ['TimesheetID', 'EmployeeID', 'WorkDate', 'HoursWorked', 'OvertimeHours']


class TimesheetService(ITimesheetService):
    connection = None

    def __init__(self, context=None):
        if context is not None:
            TimesheetService.connection = context.get_connection()
        self.repo = Repository('Timesheet', COLUMNS, 'timesheet_id', self._to_obj, self._to_row, context)

    @staticmethod
    def _to_obj(row):
        return Timesheet(row[0], Employee(employee_id=row[1]), row[2], row[3], row[4])

    @staticmethod
    def _to_row(t):
        return (t.employee_id, t.work_date, t.hours_worked, t.overtime_hours)

    def get_timesheet_by_id(self, timesheet_id):
        return self.repo.get(timesheet_id)

    def get_all_timesheets(self):
        return self.repo.all()

    def add_timesheet(self, timesheet):
        return self.repo.add(timesheet)

    def update_timesheet(self, timesheet):
        return self.repo.update(timesheet)

    def delete_timesheet(self, timesheet_id):
        return self.repo.delete(timesheet_id)

    def get_timesheets_for_employee(self, employee_id, start_date, end_date):
        return self.repo.find('EmployeeID = %s AND WorkDate BETWEEN %s AND %s', (employee_id, start_date, end_date),
                              lambda t: t.employee_id == employee_id and start_date <= t.work_date <= end_date)
