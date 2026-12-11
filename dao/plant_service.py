from dao.interfaces import IPlantService
from dao.repository import Repository
from entity.plant import Plant

COLUMNS = ['PlantID', 'PlantName', 'City']


class PlantService(IPlantService):
    connection = None

    def __init__(self, context=None):
        if context is not None:
            PlantService.connection = context.get_connection()
        self.repo = Repository('Plant', COLUMNS, 'plant_id', lambda r: Plant(*r),
                               lambda p: (p.plant_name, p.city), context)

    def get_plant_by_id(self, plant_id):
        return self.repo.get(plant_id)

    def get_all_plants(self):
        return self.repo.all()

    def add_plant(self, plant):
        return self.repo.add(plant)

    def update_plant(self, plant):
        return self.repo.update(plant)

    def delete_plant(self, plant_id):
        return self.repo.delete(plant_id)
