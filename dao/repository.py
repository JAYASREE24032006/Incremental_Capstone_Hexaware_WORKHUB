import copy

from exception.errors import RecordNotFoundError


class Repository:

    def __init__(self, table, columns, pk_attr, to_obj, to_row, context=None, not_found=RecordNotFoundError):
        self.table, self.columns, self.pk_attr = table, columns, pk_attr
        self.to_obj, self.to_row = to_obj, to_row
        self.context, self.not_found = context, not_found
        self.rows = []

    def _missing(self, key):
        return self.not_found(f'{self.table} ID {key} not found')

    def _select(self, where=''):
        return f"SELECT {', '.join(self.columns)} FROM {self.table}{where} ORDER BY {self.columns[0]}"

    def all(self):
        if self.context is None:
            return [copy.copy(r) for r in self.rows]
        return [self.to_obj(row) for row in self.context.execute(self._select(), read=True)]

    def get(self, key):
        if self.context is None:
            for r in self.rows:
                if getattr(r, self.pk_attr) == key:
                    return copy.copy(r)
            raise self._missing(key)
        rows = self.context.execute(self._select(f' WHERE {self.columns[0]} = %s'), (key,), read=True)
        if not rows:
            raise self._missing(key)
        return self.to_obj(rows[0])

    def find(self, where, params, predicate):
        if self.context is None:
            return [copy.copy(r) for r in self.rows if predicate(r)]
        return [self.to_obj(row) for row in self.context.execute(self._select(f' WHERE {where}'), params, read=True)]

    def add(self, obj):
        if self.context is None:
            new_id = max([getattr(r, self.pk_attr) for r in self.rows] + [0]) + 1
            setattr(obj, self.pk_attr, new_id)
            self.rows.append(copy.copy(obj))
            return new_id
        cols = self.columns[1:]
        sql = f"INSERT INTO {self.table} ({', '.join(cols)}) VALUES ({', '.join(['%s'] * len(cols))})"
        new_id = self.context.execute(sql, tuple(self.to_row(obj)))
        setattr(obj, self.pk_attr, new_id)
        return new_id

    def update(self, obj):
        key = getattr(obj, self.pk_attr)
        self.get(key)
        if self.context is None:
            index = next(i for i, r in enumerate(self.rows) if getattr(r, self.pk_attr) == key)
            self.rows[index] = copy.copy(obj)
            return 1
        sets = ', '.join(f'{c} = %s' for c in self.columns[1:])
        return self.context.execute(f'UPDATE {self.table} SET {sets} WHERE {self.columns[0]} = %s',
                                    tuple(self.to_row(obj)) + (key,))

    def delete(self, key):
        self.get(key)
        if self.context is None:
            self.rows = [r for r in self.rows if getattr(r, self.pk_attr) != key]
            return 1
        return self.context.execute(f'DELETE FROM {self.table} WHERE {self.columns[0]} = %s', (key,))
