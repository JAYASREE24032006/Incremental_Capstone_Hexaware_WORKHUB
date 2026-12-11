from dao.database_context import NoOpContext
from exception.errors import CircularReportingError


class EmployeeService:

    def __init__(self, employee_dao, context=None):
        self.employee_dao = employee_dao
        self.context = context or NoOpContext()

    def assign_manager(self, employee_id, manager_id):
        with self.context.transaction():
            employee = self.employee_dao.get_employee_by_id(employee_id)
            if manager_id is not None:
                if manager_id == employee_id:
                    raise CircularReportingError('An employee cannot be their own manager')
                visited, current = {employee_id}, manager_id
                while current is not None:
                    if current in visited:
                        raise CircularReportingError(
                            f'Assigning manager {manager_id} to {employee_id} would create a reporting cycle')
                    visited.add(current)
                    current = self.employee_dao.get_employee_by_id(current).manager_id
            employee.manager = None if manager_id is None else type(employee)(employee_id=manager_id)
            self.employee_dao.update_employee(employee)
            return employee
