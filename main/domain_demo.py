from datetime import date
from decimal import Decimal

from entity.department import Department
from entity.employee import Employee
from entity.leave_request import LeaveRequest
from entity.manager import Manager
from entity.payroll_record import PayrollRecord
from entity.plant import Plant
from entity.timesheet import Timesheet
from exception.errors import (CircularReportingError, InvalidLeaveRequestError, InvalidTimesheetError,
                              UnauthorizedApprovalError)


def attempt(title, action):
    try:
        print(f'  {title}: {action()}')
    except Exception as e:
        print(f'  {title}: REJECTED -> {type(e).__name__}: {e}')


def main():
    print('--- composition & polymorphism ---')
    plant = Plant(1, 'Ferrovia Chennai Works', 'Chennai')
    production = Department(1, 'Production', plant)
    boss = Manager(1, 'Rajesh', 'Iyer', 'rajesh@ferrovia.example', 1, None, date(2014, 6, 16), 2100000)
    staff = Employee(2, 'Karthik', 'Subramanian', 'karthik@ferrovia.example', 1, None, date(2019, 7, 1), 620000)
    boss.add_direct_report(staff)
    for person in (boss, staff):
        production.add_employee(person)
    people = [staff, boss]
    for person in people:
        print(' ', person.describe())
    print('  Headcount:', production.headcount(), '| plant:', production.plant.plant_name)

    print('--- leave rules ---')
    leave = LeaveRequest(None, staff, 'Annual', date(2026, 12, 1), date(2026, 12, 5))
    print('  days:', staff.request_leave(leave).calculate_days())
    attempt('end before start', lambda: LeaveRequest(None, staff, 'Annual', date(2026, 12, 5), date(2026, 12, 1)).calculate_days())
    attempt('not the manager approving', lambda: Manager(9, 'Other', 'Boss').approve_leave(leave))
    attempt('manager approving', lambda: (boss.approve_leave(leave), leave.status)[1])
    clash = LeaveRequest(None, staff, 'Annual', date(2026, 12, 4), date(2026, 12, 8))
    attempt('overlap with approved', lambda: clash.ensure_no_overlap_with([leave]))

    print('--- other rules ---')
    attempt('own manager', lambda: setattr(staff, 'manager', staff))
    attempt('reporting cycle', lambda: setattr(boss, 'manager', staff))
    attempt('negative salary', lambda: setattr(staff, 'salary', -5))
    attempt('25 hours', lambda: Timesheet(None, staff, date(2026, 11, 2), 25))
    attempt('24 hours', lambda: Timesheet(None, staff, date(2026, 11, 2), 24).validate_hours())
    attempt('review by manager', lambda: boss.conduct_review(staff, 4, 'Solid quarter'))
    attempt('rating 6', lambda: boss.conduct_review(staff, 6))
    print('  payroll:', PayrollRecord(1, staff, Decimal('51666.67'), Decimal('5166.67')))


if __name__ == '__main__':
    main()
