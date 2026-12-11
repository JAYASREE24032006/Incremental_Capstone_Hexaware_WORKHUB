import queue
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from decimal import Decimal
from time import perf_counter


class ConcurrencyScenarios:

    def __init__(self, employee_dao, leave_dao, review_dao, payroll_service, leave_service, workers=8):
        self.employee_dao = employee_dao
        self.leave_dao = leave_dao
        self.review_dao = review_dao
        self.payroll_service = payroll_service
        self.leave_service = leave_service
        self.workers = workers

    def _run(self, label, task, items):
        items = list(items)
        t0 = perf_counter()
        sequential = [task(i) for i in items]
        sequential_s = perf_counter() - t0
        before = datetime.now()
        t0 = perf_counter()
        with ThreadPoolExecutor(max_workers=self.workers) as pool:
            futures = [pool.submit(task, i) for i in items]
            results = [f.result() for f in futures]
        concurrent_s = perf_counter() - t0
        after = datetime.now()
        print(f'[{label}] tasks={len(items)} workers={self.workers}')
        print(f'  BEFORE {before:%H:%M:%S.%f}   AFTER {after:%H:%M:%S.%f}')
        print(f'  sequential {sequential_s:.3f}s | concurrent {concurrent_s:.3f}s')
        return results


    def parallel_payroll(self, year, month):
        employees = self.employee_dao.get_all_employees()
        results = self._run('Parallel payroll', lambda e: self.payroll_service.calculate_payroll(e, year, month), employees)
        gross = sum((r[0].gross_pay for r in results), Decimal('0'))
        deductions = sum((r[0].deductions for r in results), Decimal('0'))
        print(f'  Payroll run {year}-{month:02d}: {len(results)} employees | gross {gross} | '
              f'deductions {deductions} | net {gross - deductions}')
        for record, hours, overtime, days in results[:5]:
            print(f'    emp {record.employee.employee_id}: {days} day(s), {hours}h, OT {overtime}h -> {record}')
        if len(results) > 5:
            print(f'    ... {len(results) - 5} more')
        return results


    def bulk_leave_balances(self, department_id, year):
        employees = self.employee_dao.get_employees_by_department(department_id)

        def balances(e):
            return e.employee_id, {t: self.leave_service.get_leave_balance(e.employee_id, t, year)
                                   for t in ('Annual', 'Sick', 'Casual')}
        results = self._run(f'Leave balances dept {department_id}', balances, employees)
        for emp_id, b in results:
            print(f'    emp {emp_id}: {b}')
        return results


    def review_reminder_sweep(self, year):
        employees = self.employee_dao.get_all_employees()

        def due(e):
            reviewed = any(r.review_date.year == year for r in self.review_dao.get_reviews_for_employee(e.employee_id))
            return None if reviewed else e
        due_list = [e for e in self._run('Review reminder sweep', due, employees) if e is not None]
        outbox = queue.Queue()
        for e in due_list:
            if e.manager_id is not None:
                outbox.put((e.manager_id, e.employee_id))
        print(f'  {len(due_list)} employee(s) due for review; {outbox.qsize()} reminder(s) queued')
        while not outbox.empty():
            manager_id, employee_id = outbox.get()
            print(f'    reminder -> manager {manager_id}: review employee {employee_id}')
        return due_list


    def hr_dashboard(self, year, month):
        def headcount():
            return len(self.employee_dao.get_all_employees())

        def pending_leave():
            return len(self.leave_dao.get_pending_leave_requests())

        def review_completion():
            employees = self.employee_dao.get_all_employees()
            done = sum(1 for e in employees
                       if any(r.review_date.year == year for r in self.review_dao.get_reviews_for_employee(e.employee_id)))
            return f'{done}/{len(employees)} ({(100 * done / len(employees)) if employees else 0:.0f}%)'

        def payroll_status():
            employees = self.employee_dao.get_all_employees()
            with_data = sum(1 for e in employees if self.payroll_service.aggregate_hours(e.employee_id, year, month)[2])
            return f'{with_data}/{len(employees)} employees have timesheets for {year}-{month:02d}'

        tasks = [('Headcount', headcount), ('Pending leave', pending_leave),
                 ('Review completion', review_completion), ('Payroll status', payroll_status)]
        results = self._run('HR dashboard', lambda item: (item[0], item[1]()), tasks)
        for name, value in results:
            print(f'    {name}: {value}')
        return dict(results)
