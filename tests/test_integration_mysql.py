import os
import unittest
from datetime import date

from exception.errors import (DatabaseError, DuplicateReviewError, EmployeeNotFoundError,
                              InsufficientLeaveBalanceError, UnauthorizedApprovalError)

RUN = os.environ.get('WORKHUB_IT') == '1'


@unittest.skipUnless(RUN, 'set WORKHUB_IT=1 to run the MySQL integration tests')
class MySqlIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from dao.database_context import DatabaseContext
        from dao.employee_service import EmployeeService
        from dao.leave_request_service import LeaveRequestService
        from dao.performance_review_service import PerformanceReviewService
        from dao.timesheet_service import TimesheetService
        from dao.leave_service import LeaveService
        from dao.review_rules import PerformanceReviewService as ReviewRules
        from dao.concurrency_scenarios import ConcurrencyScenarios
        from dao.payroll_service import PayrollService
        cls.ctx = DatabaseContext()
        cls.employees = EmployeeService(cls.ctx)
        cls.leaves = LeaveRequestService(cls.ctx)
        cls.reviews = PerformanceReviewService(cls.ctx)
        cls.sheets = TimesheetService(cls.ctx)
        cls.leave_rules = LeaveService(cls.leaves, cls.employees, cls.ctx)
        cls.review_rules = ReviewRules(cls.reviews, cls.employees, cls.ctx)
        cls.payroll = PayrollService(cls.sheets)
        cls.scenarios = ConcurrencyScenarios(cls.employees, cls.leaves, cls.reviews, cls.payroll, cls.leave_rules)
        cls.cleanup = []

    @classmethod
    def tearDownClass(cls):
        for sql, params in reversed(cls.cleanup):
            cls.ctx.execute(sql, params)

    def test_sample_data_loaded(self):
        self.assertGreaterEqual(len(self.employees.get_all_employees()), 10)
        self.assertGreaterEqual(len(self.sheets.get_all_timesheets()), 200)

    def test_employee_crud_and_not_found(self):
        from tests.helpers import employee
        e = employee(None, manager_id=1, dept=1, first='Temp')
        e.email = 'temp.it@ferrovia.example'
        new_id = self.employees.add_employee(e)
        self.cleanup.append(('DELETE FROM Employee WHERE EmployeeID = %s', (new_id,)))
        loaded = self.employees.get_employee_by_id(new_id)
        self.assertEqual((loaded.email, loaded.manager_id), ('temp.it@ferrovia.example', 1))
        loaded.salary = 777
        self.employees.update_employee(loaded)
        self.assertEqual(int(self.employees.get_employee_by_id(new_id).salary), 777)
        self.employees.delete_employee(new_id)
        self.cleanup.pop()
        with self.assertRaises(EmployeeNotFoundError):
            self.employees.get_employee_by_id(new_id)

    def test_duplicate_email_is_wrapped_in_database_error_with_cause(self):
        from tests.helpers import employee
        e = employee(None, manager_id=1)
        e.email = 'ananya.krishnan@ferrovia.example'
        with self.assertRaises(DatabaseError) as caught:
            self.employees.add_employee(e)
        self.assertIsNotNone(caught.exception.__cause__)

    def test_leave_workflow_and_transaction(self):
        from tests.helpers import leave
        request = leave(None, emp=10, start=(2027, 3, 1), end=(2027, 3, 3))
        new_id = self.leave_rules.request_leave(request)
        self.cleanup.append(('DELETE FROM LeaveRequest WHERE LeaveID = %s', (new_id,)))
        with self.assertRaises(UnauthorizedApprovalError):
            self.leave_rules.approve_leave(new_id, approver_id=3)
        self.leave_rules.approve_leave(new_id, approver_id=2)
        self.assertEqual(self.leaves.get_leave_request_by_id(new_id).status, 'Approved')
        self.assertEqual(self.leave_rules.get_leave_balance(10, 'Annual', 2027), 17)
        with self.assertRaises(InsufficientLeaveBalanceError):
            self.leave_rules.request_leave(leave(None, emp=10, start=(2027, 5, 1), end=(2027, 5, 30)))

    def test_transaction_rolls_back_on_error(self):
        before = len(self.leaves.get_all_leave_requests())
        from tests.helpers import leave
        with self.assertRaises(RuntimeError):
            with self.ctx.transaction():
                self.leaves.add_leave_request(leave(None, emp=10, start=(2027, 6, 1), end=(2027, 6, 2)))
                raise RuntimeError('boom')
        self.assertEqual(len(self.leaves.get_all_leave_requests()), before)

    def test_duplicate_review_rejected(self):
        from tests.helpers import review
        with self.assertRaises(DuplicateReviewError):
            self.review_rules.submit(review(emp=10, reviewer=2, when=(2026, 12, 1)))

    def test_concurrent_scenarios_run_against_workers_with_own_connections(self):
        results = self.scenarios.parallel_payroll(2026, 11)
        self.assertEqual(len(results), len(self.employees.get_all_employees()))
        self.assertIn('Headcount', self.scenarios.hr_dashboard(2026, 11))


if __name__ == '__main__':
    unittest.main()
