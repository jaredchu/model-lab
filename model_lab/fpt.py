"""Only the FPT AI Factory GPU catalog. No generic API dispatch."""

import http.client
import json
import os
import re
import stat
from dataclasses import dataclass
from decimal import Decimal, DecimalException, ROUND_CEILING
from pathlib import Path
from uuid import UUID


@dataclass(frozen=True)
class Flavor:
    name: str
    region: str
    available: bool
    hourly_cents: int | None


def token(config):
    value = os.environ.get('FPTAI_PAT')
    if not value and config.get('env_file'):
        path = Path(config['env_file']).expanduser()
        info = path.lstat()
        if not (stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid()
                and not info.st_mode & 0o077):
            raise ValueError('Use an owner-only regular PAT file (chmod 600).')
        matches = re.findall(
            r'''(?m)^[ \t]*(?:export[ \t]+)?FPTAI_PAT[ \t]*=[ \t]*(["']?)([^\s"']+)\1[ \t]*$''',
            path.read_text(encoding='utf-8'),
        )
        if len(matches) == 1:
            value = matches[0][1]
    if not value or not re.fullmatch(r'[!-~]+', value):
        raise ValueError('Provide one FPTAI_PAT via environment or private env_file.')
    return value


def parse_flavor(item):
    name, region, available = item['name'], item['region_code'], item['is_available']
    if not (isinstance(name, str) and name.isprintable() and name.strip()
            and isinstance(region, str) and re.fullmatch(r'[a-z0-9-]+', region)
            and type(available) is bool):
        raise ValueError
    cents = None
    price = item.get('price_info')
    if available:
        if price['currency'] != 'USD' or price['unit'] != 'hour':
            raise ValueError
        rate = Decimal(price['value'])
        if not rate.is_finite() or not 0 < rate < 100000 or isinstance(price['value'], bool):
            raise ValueError
        # Round up, including the portal's fractional-cent representations.
        cents = int((rate * 100).to_integral_value(rounding=ROUND_CEILING))
    return Flavor(name, region, available, cents)


def catalog(config):
    try:
        org = str(UUID(config['org_id']))
        workspace = str(UUID(config['workspace_id']))
    except (KeyError, TypeError, AttributeError, ValueError):
        raise ValueError('Set fpt.org_id and fpt.workspace_id to UUIDs.') from None
    headers = {'Authorization': 'Bearer ' + token(config), 'Content-Type': 'application/json',
               'X-Org-Id': org, 'X-Workspace-Id': workspace, 'X-Region': 'all',
               'x-scope': 'workspace'}
    path = f'/api/bff/v1/gpu-vm/{org}/workspaces/{workspace}/gpu-vm.flavor.list'
    conn = http.client.HTTPSConnection('api-neo.fpt.ai', timeout=12)
    try:
        conn.request('POST', path, b'{}', headers)
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f'FPT catalog HTTP {response.status}; check PAT and workspace.')
        data = json.loads(response.read(4_000_000), parse_float=Decimal)
        if data.get('code') or not isinstance(data['data'], list) or not data['data']:
            raise ValueError
        return [parse_flavor(item) for item in data['data']]
    except (OSError, http.client.HTTPException):
        raise RuntimeError('FPT catalog unavailable.') from None
    except (ValueError, KeyError, TypeError, AttributeError, DecimalException, OverflowError):
        raise RuntimeError('Unexpected FPT catalog response or pricing units.') from None
    finally:
        conn.close()
