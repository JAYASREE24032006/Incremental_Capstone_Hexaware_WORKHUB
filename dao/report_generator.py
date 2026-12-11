from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal

CENT = Decimal('0.01')


def _dec(value):
    return value if isinstance(value, Decimal) else Decimal(str(value))


class ReportGenerator:

    def get_departments_by_headcount(self, employees, department_names=None):
        names = department_names or {}
        counts = Counter(e.department_id for e in employees)
        rows = [(names.get(dept, dept), n) for dept, n in counts.items()]
        return sorted(rows, key=lambda r: (-r[1], str(r[0])))

    def get_employees_on_leave_today(self, requests, today=None):
        today = today or date.today()
        return [r for r in requests
                if r.status == 'Approved' and r.start_date <= today <= r.end_date]

    def get_average_overtime_by_department(self, timesheets, dept_lookup):
        groups = defaultdict(list)
        for t in timesheets:
            if t.employee_id in dept_lookup:
                groups[dept_lookup[t.employee_id]].append(_dec(t.overtime_hours))
        return {d: (sum(v) / len(v)).quantize(CENT) for d, v in sorted(groups.items())}

    def get_top_rated_employees(self, reviews, top_n):
        if top_n <= 0:
            return []
        groups = defaultdict(list)
        for r in reviews:
            groups[r.employee_id].append(r.rating)
        rows = [(emp, round(sum(v) / len(v), 2)) for emp, v in groups.items()]
        return sorted(rows, key=lambda r: (-r[1], r[0]))[:top_n]

    def get_pending_leave_approvals(self, requests, manager):
        report_ids = {e.employee_id for e in manager.get_direct_reports()}
        return [r for r in requests if r.status == 'Pending' and r.employee_id in report_ids]

    def get_salary_distribution_by_department(self, employees):
        groups = defaultdict(list)
        for e in employees:
            groups[e.department_id].append(_dec(e.salary))
        return {d: (min(v), max(v), (sum(v) / len(v)).quantize(CENT)) for d, v in sorted(groups.items())}
