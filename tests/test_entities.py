import unittest
from datetime import date
from decimal import Decimal

from entity.department import Department
from entity.employee import Employee
from entity.leave_request import LeaveRequest
from entity.manager import Manager
from entity.payroll_record import PayrollRecord
from entity.value_objects import DateRange
from exception.errors import (CircularReportingError, InvalidLeaveRequestError, InvalidTimesheetError,
                              UnauthorizedApprovalError)
from tests.helpers import employee, leave


class EntityRuleTests(unittest.TestCase):
    def test_employee_cannot_be_own_manager(self):
        e = employee(1)
        with self.assertRaises(CircularReportingError):
            e.manager = e

    def test_manager_setter_detects_cycle_through_objects(self):
        a, b = Employee(1), Employee(2)
        b.manager = a
        with self.assertRaises(CircularReportingError):
            a.manager = b

    def test_salary_must_be_non_negative(self):
        with self.assertRaises(ValueError):
            Employee(salary=-1)
        self.assertEqual(Employee(salary=0).salary, Decimal('0'))

    def test_polymorphism_without_type_checks(self):
        people = [Employee(1, 'A'), Manager(2, 'B')]
        self.assertEqual([p.role() for p in people], ['Employee', 'Manager'])
        self.assertEqual([p.can_approve_leave() for p in people], [False, True])

    def test_manager_approve_leave_authorisation(self):
        boss, staff = Manager(1, 'B'), employee(2, manager_id=1)
        request = LeaveRequest(5, staff, 'Annual', date(2026, 1, 1), date(2026, 1, 2))
        with self.assertRaises(UnauthorizedApprovalError):
            Manager(9, 'X').approve_leave(request)
        boss.approve_leave(request)
        self.assertEqual(request.status, 'Approved')

    def test_leave_days_are_inclusive_and_dates_validated(self):
        self.assertEqual(leave(start=(2026, 1, 1), end=(2026, 1, 1)).calculate_days(), 1)
        self.assertEqual(leave(start=(2026, 1, 30), end=(2026, 2, 2)).calculate_days(), 4)
        with self.assertRaises(InvalidLeaveRequestError):
            leave(start=(2026, 1, 2), end=(2026, 1, 1)).calculate_days()

    def test_leave_status_transitions(self):
        r = leave()
        r.reject()
        with self.assertRaises(InvalidLeaveRequestError):
            r.approve()
        with self.assertRaises(ValueError):
            r.status = 'Maybe'

    def test_department_headcount_and_duplicates(self):
        d = Department(1, 'Prod')
        d.add_employee(employee(1))
        d.add_employee(employee(2))
        self.assertEqual(d.headcount(), 2)
        with self.assertRaises(ValueError):
            d.add_employee(employee(2))

    def test_payroll_net_pay_equals_gross_minus_deductions(self):
        p = PayrollRecord(1, employee(1), Decimal('1000.50'), Decimal('100.25'))
        self.assertEqual(p.calculate_net_pay(), Decimal('900.25'))
        self.assertEqual(p.net_pay, p.calculate_net_pay())
        with self.assertRaises(ValueError):
            PayrollRecord(gross_pay=-1)

    def test_date_range_is_immutable_value_object(self):
        r = DateRange(date(2026, 1, 1), date(2026, 1, 3))
        self.assertEqual(r.days(), 3)
        self.assertTrue(r.overlaps(DateRange(date(2026, 1, 3), date(2026, 1, 9))))
        with self.assertRaises(Exception):
            r.start = date(2026, 2, 1)

    def test_entities_have_no_database_code(self):
        import entity.employee as m
        with open(m.__file__) as f:
            self.assertNotIn('mysql', f.read().lower())


if __name__ == '__main__':
    unittest.main()
