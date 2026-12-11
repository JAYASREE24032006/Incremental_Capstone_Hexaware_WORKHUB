from datetime import date
from decimal import Decimal, InvalidOperation

from dao.database_context import DatabaseContext
from dao.department_service import DepartmentService
from dao.employee_service import EmployeeService as EmployeeDao
from dao.leave_request_service import LeaveRequestService
from dao.performance_review_service import PerformanceReviewService as ReviewDao
from dao.plant_service import PlantService
from dao.timesheet_service import TimesheetService as TimesheetDao
from entity.department import Department
from entity.employee import Employee
from entity.leave_request import LeaveRequest
from entity.manager import Manager
from entity.payroll_record import PayrollRecord
from entity.performance_review import PerformanceReview
from entity.plant import Plant
from entity.timesheet import Timesheet
from exception.errors import (CircularReportingError, DatabaseError, DuplicateReviewError, EmployeeNotFoundError,
                              InsufficientLeaveBalanceError, InvalidLeaveRequestError, InvalidTimesheetError,
                              RecordNotFoundError, UnauthorizedApprovalError)
from dao.concurrency_scenarios import ConcurrencyScenarios
from dao.employee_rules import EmployeeService
from dao.leave_service import LeaveService
from dao.payroll_service import PayrollService
from dao.review_rules import PerformanceReviewService
from dao.report_generator import ReportGenerator
from dao.timesheet_rules import TimesheetService
from util.db_connection import DBConnection
from util.property_util import PropertyUtil



def ask(prompt, convert=str, optional=False):
    while True:
        raw = input(f'{prompt}{" (blank = none)" if optional else ""}: ').strip()
        if raw == '' and optional:
            return None
        try:
            return convert(raw)
        except (ValueError, InvalidOperation):
            print('  Invalid value, please try again.')


def as_int(s):
    return int(s)


def as_date(s):
    return date.fromisoformat(s)


def as_decimal(s):
    return Decimal(s)


def show(rows):
    rows = list(rows)
    if not rows:
        print('  (nothing found)')
    for row in rows:
        print(' ', row)



def read_employee(existing_id=None):
    manager_id = ask('ManagerID', as_int, optional=True)
    return Employee(existing_id, ask('First name'), ask('Last name'), ask('Email'), ask('DepartmentID', as_int),
                    Employee(employee_id=manager_id) if manager_id else None,
                    ask('Hire date YYYY-MM-DD', as_date), ask('Salary', as_decimal))


def read_department(existing_id=None):
    return Department(existing_id, ask('Department name'), Plant(plant_id=ask('PlantID', as_int)))


def read_plant(existing_id=None):
    return Plant(existing_id, ask('Plant name'), ask('City'))


def read_leave(existing_id=None):
    return LeaveRequest(existing_id, Employee(employee_id=ask('EmployeeID', as_int)), ask('Leave type'),
                        ask('Start date YYYY-MM-DD', as_date), ask('End date YYYY-MM-DD', as_date),
                        ask('Status (Pending/Approved/Rejected/Cancelled)'))


def read_timesheet(existing_id=None):
    return Timesheet(existing_id, Employee(employee_id=ask('EmployeeID', as_int)), ask('Work date YYYY-MM-DD', as_date),
                     ask('Hours worked', as_decimal), ask('Overtime hours', as_decimal))


def read_review(existing_id=None):
    return PerformanceReview(existing_id, Employee(employee_id=ask('EmployeeID', as_int)),
                             Employee(employee_id=ask('ReviewerID', as_int)), ask('Review date YYYY-MM-DD', as_date),
                             ask('Rating 1-5', as_int), ask('Comments'))


class CrudMenu:

    def __init__(self, title, get_by_id, get_all, add, update, delete, reader):
        self.title, self.get_by_id, self.get_all = title, get_by_id, get_all
        self.add, self.update, self.delete, self.reader = add, update, delete, reader

    def run(self):
        print(f'\n-- {self.title} --  1 Get by ID  2 Get all  3 Add  4 Update  5 Delete  0 Back')
        choice = input('Choice: ').strip()
        if choice == '1':
            print(' ', self.get_by_id(ask('ID', as_int)))
        elif choice == '2':
            show(self.get_all())
        elif choice == '3':
            print(f'  Added, new ID = {self.add(self.reader())}')
        elif choice == '4':
            self.update(self.reader(ask('ID of the row to update', as_int)))
            print('  Updated.')
        elif choice == '5':
            self.delete(ask('ID', as_int))
            print('  Deleted.')



class MainModule:
    def __init__(self):
        self.context = DatabaseContext()
        self.employee_dao = EmployeeDao(self.context)
        self.department_dao = DepartmentService(self.context)
        self.plant_dao = PlantService(self.context)
        self.leave_dao = LeaveRequestService(self.context)
        self.timesheet_dao = TimesheetDao(self.context)
        self.review_dao = ReviewDao(self.context)
        policy = PropertyUtil.get_policy()
        self.leave_service = LeaveService(self.leave_dao, self.employee_dao, self.context, int(policy['annual_leave_days']))
        self.timesheet_service = TimesheetService(self.timesheet_dao, self.employee_dao)
        self.review_service = PerformanceReviewService(self.review_dao, self.employee_dao, self.context)
        self.employee_service = EmployeeService(self.employee_dao, self.context)
        self.payroll_service = PayrollService(self.timesheet_dao, policy)
        self.reports = ReportGenerator()
        self.scenarios = ConcurrencyScenarios(self.employee_dao, self.leave_dao, self.review_dao,
                                              self.payroll_service, self.leave_service)
        self.menus = {
            1: CrudMenu('Employee', self.employee_dao.get_employee_by_id, self.employee_dao.get_all_employees,
                        self.employee_dao.add_employee, self.employee_dao.update_employee,
                        self.employee_dao.delete_employee, read_employee),
            2: CrudMenu('Department', self.department_dao.get_department_by_id, self.department_dao.get_all_departments,
                        self.department_dao.add_department, self.department_dao.update_department,
                        self.department_dao.delete_department, read_department),
            3: CrudMenu('Plant', self.plant_dao.get_plant_by_id, self.plant_dao.get_all_plants,
                        self.plant_dao.add_plant, self.plant_dao.update_plant, self.plant_dao.delete_plant, read_plant),
            4: CrudMenu('Leave request', self.leave_dao.get_leave_request_by_id, self.leave_dao.get_all_leave_requests,
                        self.leave_dao.add_leave_request, self.leave_dao.update_leave_request,
                        self.leave_dao.delete_leave_request, read_leave),
            5: CrudMenu('Timesheet', self.timesheet_dao.get_timesheet_by_id, self.timesheet_dao.get_all_timesheets,
                        self.timesheet_dao.add_timesheet, self.timesheet_dao.update_timesheet,
                        self.timesheet_dao.delete_timesheet, read_timesheet),
            6: CrudMenu('Performance review', self.review_dao.get_performance_review_by_id,
                        self.review_dao.get_all_performance_reviews, self.review_dao.add_performance_review,
                        self.review_dao.update_performance_review, self.review_dao.delete_performance_review, read_review),
        }


    def domain_operations(self):
        print('\n-- Domain operations --\n 1 Request leave   2 Approve leave   3 Reject leave   4 Leave balance\n'
              ' 5 Submit timesheet   6 Submit review   7 Assign manager   8 Manager conducts review\n'
              ' 9 Department headcount   10 Net pay (PayrollRecord)   11 Polymorphism demo   0 Back')
        choice = ask('Choice', as_int)
        if choice == 1:
            request = Employee(employee_id=ask('EmployeeID', as_int)).request_leave(
                LeaveRequest(None, None, ask('Leave type (Annual/Sick/Casual)'),
                             ask('Start YYYY-MM-DD', as_date), ask('End YYYY-MM-DD', as_date)))
            print(f'  Leave request saved, ID {self.leave_service.request_leave(request)} (Pending)')
        elif choice == 2:
            print(' ', self.leave_service.approve_leave(ask('Leave ID', as_int), ask('Approver (manager) ID', as_int)))
        elif choice == 3:
            print(' ', self.leave_service.reject_leave(ask('Leave ID', as_int), ask('Approver (manager) ID', as_int)))
        elif choice == 4:
            print('  Remaining days:', self.leave_service.get_leave_balance(
                ask('EmployeeID', as_int), ask('Leave type'), ask('Year', as_int)))
        elif choice == 5:
            ts = Timesheet(None, Employee(employee_id=ask('EmployeeID', as_int)), ask('Work date YYYY-MM-DD', as_date),
                           ask('Hours worked', as_decimal), ask('Overtime hours', as_decimal))
            print(f'  Timesheet saved, ID {self.timesheet_service.submit(ts)}')
        elif choice == 6:
            review = PerformanceReview(None, Employee(employee_id=ask('EmployeeID', as_int)),
                                       Employee(employee_id=ask('ReviewerID', as_int)), None,
                                       ask('Rating 1-5', as_int), ask('Comments'))
            print(f'  Review saved, ID {self.review_service.submit(review)}')
        elif choice == 7:
            employee = self.employee_service.assign_manager(ask('EmployeeID', as_int), ask('New ManagerID', as_int))
            print('  Done:', employee)
        elif choice == 8:
            manager_id = ask('Manager ID', as_int)
            manager = self._load_manager(manager_id)
            employee = self.employee_dao.get_employee_by_id(ask('Employee ID', as_int))
            review = manager.conduct_review(employee, ask('Rating 1-5', as_int), ask('Comments'))
            print(f'  Review saved, ID {self.review_service.submit(review)}')
        elif choice == 9:
            department = self.department_dao.get_department_by_id(ask('DepartmentID', as_int))
            for e in self.employee_dao.get_employees_by_department(department.department_id):
                department.add_employee(e)
            print(f'  {department.department_name}: headcount {department.headcount()}')
        elif choice == 10:
            employee = self.employee_dao.get_employee_by_id(ask('EmployeeID', as_int))
            record, hours, overtime, days = self.payroll_service.calculate_payroll(
                employee, ask('Year', as_int), ask('Month 1-12', as_int))
            print(f'  {days} day(s), {hours}h worked, {overtime}h overtime')
            print(' ', record, '| calculate_net_pay():', record.calculate_net_pay())
        elif choice == 11:
            manager = self._load_manager(ask('Manager ID', as_int))
            print(' Same call, different behaviour:')
            for person in [manager] + manager.get_direct_reports()[:3]:
                print('  ', person.describe())

    def _load_manager(self, manager_id):
        e = self.employee_dao.get_employee_by_id(manager_id)
        manager = Manager(e.employee_id, e.first_name, e.last_name, e.email, e.department_id, e.manager,
                          e.hire_date, e.salary)
        manager.direct_reports = self.employee_dao.get_direct_reports(manager_id)
        return manager


    def run_reports(self):
        employees = self.employee_dao.get_all_employees()
        leaves = self.leave_dao.get_all_leave_requests()
        names = {d.department_id: f'{d.department_name} (plant {d.plant_id})' for d in self.department_dao.get_all_departments()}
        print('\nDepartments by headcount:')
        show(self.reports.get_departments_by_headcount(employees, names))
        print('Employees on leave today:')
        show(self.reports.get_employees_on_leave_today(leaves))
        print('Average overtime by department (all timesheets):')
        lookup = {e.employee_id: e.department_id for e in employees}
        show(f'{names.get(d, d)}: {v}h' for d, v in
             self.reports.get_average_overtime_by_department(self.timesheet_dao.get_all_timesheets(), lookup).items())
        print('Top 5 rated employees:')
        show(self.reports.get_top_rated_employees(self.review_dao.get_all_performance_reviews(), 5))
        print('Pending leave approvals for a manager:')
        manager = self._load_manager(ask('Manager ID', as_int))
        show(self.reports.get_pending_leave_approvals(leaves, manager))
        print('Salary distribution by department (min, max, avg):')
        show(f'{names.get(d, d)}: {v}' for d, v in self.reports.get_salary_distribution_by_department(employees).items())


    def concurrency_demo(self):
        sheets = self.timesheet_dao.get_all_timesheets()
        latest = max((t.work_date for t in sheets), default=date.today())
        print('\n 1 Parallel payroll  2 Bulk leave balances  3 Review reminder sweep  4 HR dashboard  0 Back')
        choice = ask('Choice', as_int)
        year = ask(f'Year [{latest.year}]', as_int, optional=True) or latest.year
        if choice == 1:
            month = ask(f'Month [{latest.month}]', as_int, optional=True) or latest.month
            self.scenarios.parallel_payroll(year, month)
        elif choice == 2:
            self.scenarios.bulk_leave_balances(ask('DepartmentID', as_int), year)
        elif choice == 3:
            self.scenarios.review_reminder_sweep(year)
        elif choice == 4:
            self.scenarios.hr_dashboard(year, latest.month)


    def loop(self):
        while True:
            print('\n=========== WORKHUB ===========\n 1 Employees  2 Departments  3 Plants  4 Leave requests\n'
                  ' 5 Timesheets  6 Performance reviews  7 Domain operations  8 Reports  9 Concurrency demo  0 Exit')
            try:
                choice = int(input('Choice: ').strip())
                if choice == 0:
                    return
                if choice in self.menus:
                    self.menus[choice].run()
                elif choice == 7:
                    self.domain_operations()
                elif choice == 8:
                    self.run_reports()
                elif choice == 9:
                    self.concurrency_demo()
                else:
                    print('Please choose 0-9.')
            except ValueError as e:
                print(f'Invalid input: {e}')
            except EmployeeNotFoundError as e:
                print(f'Not found: {e}')
            except RecordNotFoundError as e:
                print(f'Not found: {e}')
            except InvalidLeaveRequestError as e:
                print(f'Leave request rejected: {e}')
            except InsufficientLeaveBalanceError as e:
                print(f'Insufficient leave balance: {e}')
            except InvalidTimesheetError as e:
                print(f'Timesheet rejected: {e}')
            except UnauthorizedApprovalError as e:
                print(f'Not authorised: {e}')
            except DuplicateReviewError as e:
                print(f'Duplicate review: {e}')
            except CircularReportingError as e:
                print(f'Reporting line rejected: {e}')
            except DatabaseError as e:
                print(f'Database problem: {e}')
            except (EOFError, KeyboardInterrupt):
                print('\nInput closed - exiting.')
                return
            except Exception as e:
                print(f'Unexpected error ({type(e).__name__}): {e}')


def main():
    try:
        app = MainModule()
    except DatabaseError as e:
        print(f'Could not start WorkHub: {e}')
        return
    try:
        app.loop()
    finally:
        DBConnection.close()
        print('Goodbye.')


if __name__ == '__main__':
    main()
