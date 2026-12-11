import os
from configparser import ConfigParser
from pathlib import Path
from urllib.parse import quote

from exception.errors import DatabaseError

CONFIG_DIR = Path(__file__).resolve().parents[1] / 'config'
POLICY_DEFAULTS = {'annual_leave_days': '20', 'overtime_multiplier': '1.5',
                   'standard_monthly_hours': '160', 'deduction_rate': '0.10'}


class PropertyUtil:

    @staticmethod
    def _read(path=None):
        path = Path(path) if path else CONFIG_DIR / 'db.properties'
        if not path.exists():
            raise DatabaseError(f'{path.name} not found. Create '
                                f'config/db.properties and fill in your MySQL details.')
        config = ConfigParser(interpolation=None)
        config.read(path)
        return config

    @staticmethod
    def get_property_string(path=None):
        config = PropertyUtil._read(path)
        try:
            d = config['database']
            password = os.environ.get('WORKHUB_DB_PASSWORD', d.get('password', ''))
            return (f"mysql://{quote(d['username'], safe='')}:{quote(password, safe='')}"
                    f"@{d['hostname']}:{d.getint('port')}/{d['database']}")
        except KeyError as e:
            raise DatabaseError(f'Missing setting in db.properties: {e}') from e

    @staticmethod
    def get_policy(path=None):
        values = dict(POLICY_DEFAULTS)
        try:
            config = PropertyUtil._read(path)
            if config.has_section('policy'):
                values.update(config['policy'])
        except DatabaseError:
            pass
        return values
