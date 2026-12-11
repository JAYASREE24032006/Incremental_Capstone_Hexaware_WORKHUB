from calendar import monthrange
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from entity.payroll_record import PayrollRecord

CENT = Decimal('0.01')


class PayrollService:

    def __init__(self, timesheet_dao, policy=None):
        self.timesheet_dao = timesheet_dao
        policy = policy or {}
        self.overtime_multiplier = Decimal(str(policy.get('overtime_multiplier', '1.5')))
        self.standard_hours = Decimal(str(policy.get('standard_monthly_hours', '160')))
        self.deduction_rate = Decimal(str(policy.get('deduction_rate', '0.10')))

    def aggregate_hours(self, employee_id, year, month):
        start, end = date(year, month, 1), date(year, month, monthrange(year, month)[1])
        sheets = self.timesheet_dao.get_timesheets_for_employee(employee_id, start, end)
        return (sum((t.hours_worked for t in sheets), Decimal('0')),
                sum((t.overtime_hours for t in sheets), Decimal('0')), len(sheets))

    def calculate_payroll(self, employee, year, month):
        hours, overtime, days = self.aggregate_hours(employee.employee_id, year, month)
        base = employee.salary / 12
        hourly = employee.salary / 12 / self.standard_hours
        gross = (base + overtime * hourly * self.overtime_multiplier).quantize(CENT, rounding=ROUND_HALF_UP)
        deductions = (gross * self.deduction_rate).quantize(CENT, rounding=ROUND_HALF_UP)
        record = PayrollRecord(None, employee, gross, deductions)
        return record, hours, overtime, days
