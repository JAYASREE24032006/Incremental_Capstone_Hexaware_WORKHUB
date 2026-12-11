from dao.database_context import NoOpContext
from dao.interfaces import IEmployeeService
from dao.repository import Repository
from entity.employee import Employee
from exception.errors import EmployeeNotFoundError

COLUMNS = ['EmployeeID', 'FirstName', 'LastName', 'Email', 'DepartmentID', 'ManagerID', 'HireDate', 'Salary']


class EmployeeService(IEmployeeService):
    connection = None

    def __init__(self, context=None):
        if context is not None:
            EmployeeService.connection = context.get_connection()
        self.repo = Repository('Employee', COLUMNS, 'employee_id', self._to_obj, self._to_row,
                               context, EmployeeNotFoundError)

    @staticmethod
    def _to_obj(row):
        manager = Employee(employee_id=row[5]) if row[5] is not None else None
        return Employee(row[0], row[1], row[2], row[3], row[4], manager, row[6], row[7])

    @staticmethod
    def _to_row(e):
        return (e.first_name, e.last_name, e.email, e.department_id, e.manager_id, e.hire_date, e.salary)

    def get_employee_by_id(self, employee_id):
        return self.repo.get(employee_id)

    def get_all_employees(self):
        employees = self.repo.all()
        by_id = {e.employee_id: e for e in employees}
        for e in employees:
            if e.manager_id in by_id:
                e.manager = by_id[e.manager_id]
        return employees

    def add_employee(self, employee):
        return self.repo.add(employee)

    def update_employee(self, employee):
        return self.repo.update(employee)

    def delete_employee(self, employee_id):
        return self.repo.delete(employee_id)

    def get_employees_by_department(self, department_id):
        return self.repo.find('DepartmentID = %s', (department_id,), lambda e: e.department_id == department_id)

    def get_direct_reports(self, manager_id):
        return self.repo.find('ManagerID = %s', (manager_id,), lambda e: e.manager_id == manager_id)
