from dao.interfaces import IDepartmentService
from dao.repository import Repository
from entity.department import Department
from entity.plant import Plant

COLUMNS = ['DepartmentID', 'DepartmentName', 'PlantID']


class DepartmentService(IDepartmentService):
    connection = None

    def __init__(self, context=None):
        if context is not None:
            DepartmentService.connection = context.get_connection()
        self.repo = Repository('Department', COLUMNS, 'department_id', self._to_obj, self._to_row, context)

    @staticmethod
    def _to_obj(row):
        return Department(row[0], row[1], Plant(plant_id=row[2]) if row[2] is not None else None)

    @staticmethod
    def _to_row(d):
        return (d.department_name, d.plant_id)

    def get_department_by_id(self, department_id):
        return self.repo.get(department_id)

    def get_all_departments(self):
        return self.repo.all()

    def add_department(self, department):
        return self.repo.add(department)

    def update_department(self, department):
        return self.repo.update(department)

    def delete_department(self, department_id):
        return self.repo.delete(department_id)
