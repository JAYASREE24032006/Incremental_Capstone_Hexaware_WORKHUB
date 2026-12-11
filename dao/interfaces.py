from abc import ABC, abstractmethod

class IDepartmentService(ABC):
    @abstractmethod
    def get_department_by_id(self, department_id):
        pass

    @abstractmethod
    def get_all_departments(self):
        pass

    @abstractmethod
    def add_department(self, department):
        pass

    @abstractmethod
    def update_department(self, department):
        pass

    @abstractmethod
    def delete_department(self, department_id):
        pass





class IEmployeeService(ABC):
    @abstractmethod
    def get_employee_by_id(self, employee_id):
        pass

    @abstractmethod
    def get_all_employees(self):
        pass

    @abstractmethod
    def add_employee(self, employee):
        pass

    @abstractmethod
    def update_employee(self, employee):
        pass

    @abstractmethod
    def delete_employee(self, employee_id):
        pass

    @abstractmethod
    def get_employees_by_department(self, department_id):
        pass

    @abstractmethod
    def get_direct_reports(self, manager_id):
        pass





class ILeaveRequestService(ABC):
    @abstractmethod
    def get_leave_request_by_id(self, leave_request_id):
        pass

    @abstractmethod
    def get_all_leave_requests(self):
        pass

    @abstractmethod
    def add_leave_request(self, leave_request):
        pass

    @abstractmethod
    def update_leave_request(self, leave_request):
        pass

    @abstractmethod
    def delete_leave_request(self, leave_request_id):
        pass

    @abstractmethod
    def get_leave_requests_for_employee(self, employee_id):
        pass

    @abstractmethod
    def get_pending_leave_requests(self):
        pass





class IPerformanceReviewService(ABC):
    @abstractmethod
    def get_performance_review_by_id(self, performance_review_id):
        pass

    @abstractmethod
    def get_all_performance_reviews(self):
        pass

    @abstractmethod
    def add_performance_review(self, performance_review):
        pass

    @abstractmethod
    def update_performance_review(self, performance_review):
        pass

    @abstractmethod
    def delete_performance_review(self, performance_review_id):
        pass

    @abstractmethod
    def get_reviews_for_employee(self, employee_id):
        pass





class IPlantService(ABC):
    @abstractmethod
    def get_plant_by_id(self, plant_id):
        pass

    @abstractmethod
    def get_all_plants(self):
        pass

    @abstractmethod
    def add_plant(self, plant):
        pass

    @abstractmethod
    def update_plant(self, plant):
        pass

    @abstractmethod
    def delete_plant(self, plant_id):
        pass





class ITimesheetService(ABC):
    @abstractmethod
    def get_timesheet_by_id(self, timesheet_id):
        pass

    @abstractmethod
    def get_all_timesheets(self):
        pass

    @abstractmethod
    def add_timesheet(self, timesheet):
        pass

    @abstractmethod
    def update_timesheet(self, timesheet):
        pass

    @abstractmethod
    def delete_timesheet(self, timesheet_id):
        pass

    @abstractmethod
    def get_timesheets_for_employee(self, employee_id, start_date, end_date):
        pass
