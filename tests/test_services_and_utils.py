from unittest.mock import Mock, patch
import pytest
from dao.database_context import DatabaseContext
from exception.errors import DatabaseError
import unittest
from dao.employee_service import EmployeeService as EmployeeDao
from exception.errors import CircularReportingError, EmployeeNotFoundError
from dao.employee_rules import EmployeeService
from tests.helpers import employee, employee_dao_mock
from exception.errors import (EmployeeNotFoundError, InsufficientLeaveBalanceError, InvalidLeaveRequestError,
                              UnauthorizedApprovalError)
from dao.leave_service import LeaveService
from tests.helpers import employee, employee_dao_mock, leave, leave_dao_mock
import os
import tempfile
from datetime import date
from decimal import Decimal
from dao.payroll_service import PayrollService
from tests.helpers import employee, timesheet, timesheet_dao_mock
from util.property_util import PropertyUtil
from datetime import date, timedelta
from entity.manager import Manager
from dao.report_generator import ReportGenerator
from tests.helpers import employee, leave, review, timesheet
from entity.performance_review import PerformanceReview
from exception.errors import DuplicateReviewError, EmployeeNotFoundError
from dao.review_rules import PerformanceReviewService
from tests.helpers import employee, employee_dao_mock, review, review_dao_mock
from entity.timesheet import Timesheet
from exception.errors import EmployeeNotFoundError, InvalidTimesheetError
from dao.timesheet_rules import TimesheetService
from tests.helpers import employee, employee_dao_mock, timesheet, timesheet_dao_mock

def test_parameterized_query():
    connection = Mock()
    cursor = connection.cursor.return_value
    cursor.fetchall.return_value = [(1,)]
    with patch('dao.database_context.DBConnection.get_connection', return_value=connection):
        assert DatabaseContext().execute('SELECT EmployeeID FROM Employee WHERE EmployeeID = %s', (1,), read=True) == [(1,)]
    cursor.execute.assert_called_once_with('SELECT EmployeeID FROM Employee WHERE EmployeeID = %s', (1,))
    connection.commit.assert_called_once()


def test_database_error_rollback():
    connection = Mock()
    error = RuntimeError('query failed')
    connection.cursor.return_value.execute.side_effect = error
    with patch('dao.database_context.DBConnection.get_connection', return_value=connection):
        with pytest.raises(DatabaseError) as caught:
            DatabaseContext().execute('SELECT 1', read=True)
    assert caught.value.__cause__ is error
    connection.rollback.assert_called_once()


def test_transaction_rollback():
    connection = Mock()
    with patch('dao.database_context.DBConnection.get_connection', return_value=connection):
        with pytest.raises(ValueError):
            with DatabaseContext().transaction():
                raise ValueError('invalid operation')
    connection.rollback.assert_called_once()
    connection.commit.assert_not_called()


def test_transaction_commit():
    connection = Mock()
    with patch('dao.database_context.DBConnection.get_connection', return_value=connection):
        context = DatabaseContext()
        with context.transaction():
            context.execute('UPDATE Employee SET Salary = %s WHERE EmployeeID = %s', (100, 1))
    connection.commit.assert_called_once()


class HierarchyTests(unittest.TestCase):
    def setUp(self):

        self.dao = employee_dao_mock(employee(1), employee(2, manager_id=1), employee(3, manager_id=2),
                                     employee(4, manager_id=3), employee(5))
        self.service = EmployeeService(self.dao)

    def test_tc07_self_manager_raises(self):
        with self.assertRaisesRegex(CircularReportingError, 'own manager'):
            self.service.assign_manager(2, 2)
        self.dao.update_employee.assert_not_called()

    def test_tc07_direct_cycle_raises(self):
        with self.assertRaisesRegex(CircularReportingError, 'cycle'):
            self.service.assign_manager(1, 2)

    def test_tc07_indirect_cycle_raises(self):
        with self.assertRaises(CircularReportingError):
            self.service.assign_manager(1, 4)
        self.dao.update_employee.assert_not_called()

    def test_valid_assignment_is_saved(self):
        employee_ = self.service.assign_manager(5, 3)
        self.assertEqual(employee_.manager_id, 3)
        self.dao.update_employee.assert_called_once_with(employee_)

    def test_removing_manager_is_allowed(self):
        self.assertIsNone(self.service.assign_manager(4, None).manager_id)

    def test_unknown_manager_raises_not_found(self):
        with self.assertRaises(EmployeeNotFoundError):
            self.service.assign_manager(5, 99)

    def test_tc08_unknown_employee_id_message(self):
        with self.assertRaisesRegex(EmployeeNotFoundError, r'Employee ID 99 not found'):
            EmployeeDao().get_employee_by_id(99)

    def test_tc08_existing_employee_is_found(self):
        dao = EmployeeDao()
        new_id = dao.add_employee(employee(None, first='Ann'))
        self.assertEqual(dao.get_employee_by_id(new_id).employee_id, new_id)


def make_service(existing=(), pending=None):
    employees = employee_dao_mock(employee(1), employee(2, manager_id=1), employee(3, manager_id=1))
    leaves = leave_dao_mock(existing, by_id=pending)
    return LeaveService(leaves, employees), leaves


class RequestLeaveTests(unittest.TestCase):
    def test_tc01_end_before_start_raises(self):
        service, leaves = make_service()
        with self.assertRaises(InvalidLeaveRequestError):
            service.request_leave(leave(start=(2026, 1, 3), end=(2026, 1, 1)))
        leaves.add_leave_request.assert_not_called()

    def test_tc01_overlap_with_approved_raises_and_message(self):
        approved = leave(5, status='Approved', start=(2026, 1, 1), end=(2026, 1, 5))
        service, leaves = make_service([approved])
        with self.assertRaisesRegex(InvalidLeaveRequestError, 'Overlaps approved leave #5'):
            service.request_leave(leave(start=(2026, 1, 5), end=(2026, 1, 8)))
        leaves.add_leave_request.assert_not_called()

    def test_valid_request_does_not_raise_and_is_saved_pending(self):
        approved = leave(5, status='Approved', start=(2026, 1, 1), end=(2026, 1, 5))
        service, leaves = make_service([approved])
        new_id = service.request_leave(leave(start=(2026, 1, 6), end=(2026, 1, 8)))
        self.assertEqual(new_id, 100)
        saved = leaves.add_leave_request.call_args[0][0]
        self.assertEqual(saved.status, 'Pending')

    def test_pending_or_rejected_leave_does_not_block(self):
        rejected = leave(5, status='Rejected', start=(2026, 1, 1), end=(2026, 1, 5))
        service, _ = make_service([rejected])
        service.request_leave(leave(start=(2026, 1, 2), end=(2026, 1, 3)))

    def test_tc02_more_days_than_balance_raises_with_remaining(self):
        service, leaves = make_service()
        with self.assertRaisesRegex(InsufficientLeaveBalanceError, 'only 20 remaining'):
            service.request_leave(leave(start=(2026, 1, 1), end=(2026, 1, 25)))
        leaves.add_leave_request.assert_not_called()

    def test_tc02_balance_is_per_leave_type(self):
        used = leave(5, status='Approved', start=(2026, 2, 1), end=(2026, 2, 15), leave_type='Annual')
        service, _ = make_service([used])
        service.request_leave(leave(start=(2026, 3, 1), end=(2026, 3, 5), leave_type='Sick'))
        with self.assertRaises(InsufficientLeaveBalanceError):
            service.request_leave(leave(start=(2026, 4, 1), end=(2026, 4, 6), leave_type='Annual'))

    def test_exact_remaining_balance_is_accepted(self):
        service, _ = make_service()
        service.request_leave(leave(start=(2026, 1, 1), end=(2026, 1, 20)))

    def test_unknown_employee_raises_not_found(self):
        service, _ = make_service()
        with self.assertRaises(EmployeeNotFoundError):
            service.request_leave(leave(emp=99))


class ApproveLeaveTests(unittest.TestCase):
    def test_tc04_non_manager_cannot_approve(self):
        pending = leave(7)
        service, leaves = make_service(pending=pending)
        with self.assertRaisesRegex(UnauthorizedApprovalError, 'not the manager'):
            service.approve_leave(7, approver_id=3)
        leaves.update_leave_request.assert_not_called()

    def test_tc04_manager_can_approve(self):
        pending = leave(7)
        service, _ = make_service([pending], pending)
        self.assertEqual(service.approve_leave(7, approver_id=1).status, 'Approved')

    def test_tc10_approval_saved_once_and_balance_updated_with_mocked_dao(self):
        pending = leave(7, start=(2026, 1, 1), end=(2026, 1, 2))
        service, leaves = make_service([pending], pending)
        self.assertEqual(service.get_leave_balance(2, 'Annual', 2026), 20)
        approved = service.approve_leave(7, approver_id=1)
        leaves.update_leave_request.assert_called_once_with(approved)
        self.assertEqual(approved.status, 'Approved')
        leaves.add_leave_request.assert_not_called()
        self.assertEqual(service.get_leave_balance(2, 'Annual', 2026), 18)

    def test_cannot_approve_twice(self):
        approved = leave(7, status='Approved')
        service, leaves = make_service([approved], approved)
        with self.assertRaisesRegex(InvalidLeaveRequestError, 'already Approved'):
            service.approve_leave(7, approver_id=1)
        leaves.update_leave_request.assert_not_called()

    def test_reject_by_manager_saves_status(self):
        pending = leave(7)
        service, leaves = make_service([pending], pending)
        self.assertEqual(service.reject_leave(7, approver_id=1).status, 'Rejected')
        leaves.update_leave_request.assert_called_once()

    def test_reject_by_non_manager_raises(self):
        service, _ = make_service(pending=leave(7))
        with self.assertRaises(UnauthorizedApprovalError):
            service.reject_leave(7, approver_id=3)


class PayrollTests(unittest.TestCase):
    def test_payroll_aggregates_month_and_applies_policy(self):
        sheets = [timesheet(emp=1, hours=8, overtime=2, when=(2026, 11, 2)),
                  timesheet(emp=1, hours=9, overtime=1, when=(2026, 11, 30)),
                  timesheet(emp=1, hours=8, overtime=5, when=(2026, 12, 1)),
                  timesheet(emp=2, hours=8, overtime=5, when=(2026, 11, 2))]
        service = PayrollService(timesheet_dao_mock(sheets), {'standard_monthly_hours': '160',
                                                              'overtime_multiplier': '1.5', 'deduction_rate': '0.10'})
        record, hours, overtime, days = service.calculate_payroll(employee(1, salary=1920000), 2026, 11)
        self.assertEqual((hours, overtime, days), (Decimal('17'), Decimal('3'), 2))

        self.assertEqual(record.gross_pay, Decimal('164500.00'))
        self.assertEqual(record.deductions, Decimal('16450.00'))
        self.assertEqual(record.net_pay, Decimal('148050.00'))

    def test_employee_without_timesheets_gets_base_pay_only(self):
        record, _, _, days = PayrollService(timesheet_dao_mock()).calculate_payroll(employee(1, salary=120000), 2026, 11)
        self.assertEqual((days, record.gross_pay), (0, Decimal('10000.00')))


class PropertyUtilTests(unittest.TestCase):
    def _file(self, text):
        f = tempfile.NamedTemporaryFile('w', suffix='.properties', delete=False)
        f.write(text)
        f.close()
        self.addCleanup(os.unlink, f.name)
        return f.name

    def test_connection_string_built_from_file_and_special_chars_are_escaped(self):
        path = self._file('[database]\nhostname=db.local\nport=3307\ndatabase=WorkHubDB\nusername=app\npassword=p@ss:w/rd\n')
        os.environ.pop('WORKHUB_DB_PASSWORD', None)
        self.assertEqual(PropertyUtil.get_property_string(path),
                         'mysql://app:p%40ss%3Aw%2Frd@db.local:3307/WorkHubDB')

    def test_missing_file_gives_a_helpful_error(self):
        with self.assertRaisesRegex(DatabaseError, 'db.properties'):
            PropertyUtil.get_property_string('/nonexistent/db.properties')

    def test_no_credentials_hard_coded_in_source(self):
        import util.db_connection as m
        with open(m.__file__) as f:
            self.assertNotIn('password=', f.read().replace('password=unquote', ''))


class ReportGeneratorTests(unittest.TestCase):
    def setUp(self):
        self.r = ReportGenerator()

    def test_tc09_on_leave_today_filters_and_handles_empty(self):
        today = date(2026, 12, 11)
        inside = leave(1, status='Approved', start=(2026, 12, 7), end=(2026, 12, 18))
        pending = leave(2, status='Pending', start=(2026, 12, 7), end=(2026, 12, 18))
        past = leave(3, status='Approved', start=(2026, 11, 1), end=(2026, 11, 2))
        self.assertEqual(self.r.get_employees_on_leave_today([inside, pending, past], today), [inside])
        self.assertEqual(self.r.get_employees_on_leave_today([], today), [])

    def test_on_leave_today_includes_boundary_days(self):
        today = date(2026, 12, 11)
        first = leave(1, status='Approved', start=(2026, 12, 11), end=(2026, 12, 12))
        last = leave(2, status='Approved', start=(2026, 12, 1), end=(2026, 12, 11))
        self.assertEqual(len(self.r.get_employees_on_leave_today([first, last], today)), 2)

    def test_tc09_pending_approvals_only_for_managers_reports(self):
        boss = Manager(1, 'B', 'B')
        boss.add_direct_report(employee(2))
        mine, other, approved = leave(1, emp=2), leave(2, emp=3), leave(3, emp=2, status='Approved')
        self.assertEqual(self.r.get_pending_leave_approvals([mine, other, approved], boss), [mine])
        self.assertEqual(self.r.get_pending_leave_approvals([], boss), [])
        self.assertEqual(self.r.get_pending_leave_approvals([mine], Manager(9, 'No', 'Reports')), [])

    def test_tc09_average_overtime_by_department(self):
        sheets = [timesheet(emp=1, overtime=1), timesheet(emp=1, overtime=2), timesheet(emp=2, overtime=4),
                  timesheet(emp=99, overtime=9)]
        result = self.r.get_average_overtime_by_department(sheets, {1: 10, 2: 20})
        self.assertEqual(result, {10: Decimal('1.50'), 20: Decimal('4.00')})
        self.assertEqual(self.r.get_average_overtime_by_department([], {}), {})

    def test_departments_by_headcount_sorted_descending_with_names(self):
        emps = [employee(1, dept=2), employee(2, dept=1), employee(3, dept=1), employee(4, dept=1)]
        self.assertEqual(self.r.get_departments_by_headcount(emps, {1: 'Production', 2: 'QA'}),
                         [('Production', 3), ('QA', 1)])
        self.assertEqual(self.r.get_departments_by_headcount([]), [])

    def test_top_rated_employees(self):
        reviews = [review(emp=1, rating=5), review(emp=1, rating=3), review(emp=2, rating=5), review(emp=3, rating=2)]
        self.assertEqual(self.r.get_top_rated_employees(reviews, 2), [(2, 5.0), (1, 4.0)])
        self.assertEqual(self.r.get_top_rated_employees(reviews, 0), [])
        self.assertEqual(self.r.get_top_rated_employees([], 3), [])
        self.assertEqual(len(self.r.get_top_rated_employees(reviews, 10)), 3)

    def test_salary_distribution(self):
        emps = [employee(1, dept=1, salary=100), employee(2, dept=1, salary=300), employee(3, dept=2, salary=50)]
        self.assertEqual(self.r.get_salary_distribution_by_department(emps),
                         {1: (Decimal(100), Decimal(300), Decimal('200.00')), 2: (Decimal(50), Decimal(50), Decimal('50.00'))})
        self.assertEqual(self.r.get_salary_distribution_by_department([]), {})


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.employees = employee_dao_mock(employee(1), employee(2, manager_id=1))

    def test_tc05_second_review_same_cycle_raises(self):
        existing = [review(when=(2026, 3, 1))]
        dao = review_dao_mock(existing)
        with self.assertRaisesRegex(DuplicateReviewError, '2026'):
            PerformanceReviewService(dao, self.employees).submit(review(when=(2026, 11, 20)))
        dao.add_performance_review.assert_not_called()

    def test_tc05_review_in_a_different_cycle_is_allowed(self):
        dao = review_dao_mock([review(when=(2025, 12, 1))])
        self.assertEqual(PerformanceReviewService(dao, self.employees).submit(review(when=(2026, 1, 5))), 1)

    def test_tc05_other_employee_same_year_is_allowed(self):
        dao = review_dao_mock([review(emp=1, reviewer=2, when=(2026, 3, 1))])
        PerformanceReviewService(dao, self.employees).submit(review(emp=2, when=(2026, 4, 1)))

    def test_tc06_rating_boundaries_data_driven(self):
        for rating, ok in [(0, False), (1, True), (3, True), (5, True), (6, False), (-1, False)]:
            with self.subTest(rating=rating):
                if ok:
                    self.assertEqual(PerformanceReview(rating=rating).rating, rating)
                else:
                    with self.assertRaises(ValueError):
                        PerformanceReview(rating=rating)

    def test_rating_must_be_whole_number(self):
        for bad in (2.5, '3', True, None):
            with self.subTest(rating=bad), self.assertRaises(ValueError):
                PerformanceReview(rating=bad)

    def test_unknown_reviewee_rejected(self):
        with self.assertRaises(EmployeeNotFoundError):
            PerformanceReviewService(review_dao_mock(), self.employees).submit(review(emp=77))


class TimesheetTests(unittest.TestCase):
    def setUp(self):
        self.dao = timesheet_dao_mock()
        self.service = TimesheetService(self.dao, employee_dao_mock(employee(2)))

    def test_tc03_boundary_hours_data_driven(self):
        for hours, ok in [(-1, False), (0, True), (8, True), (24, True), (24.5, False), (25, False)]:
            with self.subTest(hours=hours):
                if ok:
                    self.assertEqual(self.service.submit(timesheet(hours=hours)), 1)
                else:
                    with self.assertRaises(InvalidTimesheetError):
                        self.service.submit(timesheet(hours=hours))

    def test_tc03_invalid_hours_are_rejected_before_save_with_message(self):
        with self.assertRaisesRegex(InvalidTimesheetError, 'between 0 and 24'):
            Timesheet(None, None, None, 24.5)
        self.dao.add_timesheet.assert_not_called()

    def test_service_rejects_an_object_that_was_tampered_with_after_creation(self):
        ts = timesheet(hours=8)
        ts._hours_worked = Decimal('30')
        with self.assertRaises(InvalidTimesheetError):
            self.service.submit(ts)
        self.dao.add_timesheet.assert_not_called()

    def test_negative_overtime_rejected(self):
        with self.assertRaises(InvalidTimesheetError):
            timesheet(overtime=-1)

    def test_unknown_employee_rejected(self):
        with self.assertRaises(EmployeeNotFoundError):
            self.service.submit(timesheet(emp=42))
