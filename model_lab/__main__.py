import argparse
import sys
import tomllib
from pathlib import Path

from . import fpt, planning
from .planning import money


def load(path):
    try:
        with Path(path).open('rb') as file:
            return tomllib.load(file)
    except (ValueError, OSError):
        raise ValueError('Missing or invalid TOML. Check the file and README setup.') from None


def main(argv=None):
    parser = argparse.ArgumentParser(description='Read-only Model Lab planner. No provisioning.')
    parser.add_argument('--config', default='.lab.toml')
    commands = parser.add_subparsers(dest='command', required=True)
    gpu = commands.add_parser('gpu').add_subparsers(required=True)
    gpu.add_parser('list').add_argument('--all', action='store_true', help='Include out-of-stock GPUs')
    commands.add_parser('budget', help='Show manually reconciled funds offline')
    for name in ('check', 'plan'):
        commands.add_parser(name).add_argument('spec')
    args = parser.parse_args(argv)
    try:
        if args.command in ('check', 'plan'):
            spec = load(args.spec)
            planning.validate(spec)
            if args.command == 'check':
                print('Valid compute spec (offline); price and stock not checked.')
                return 0
        config = load(args.config)
        if args.command in ('plan', 'budget'):
            headroom = planning.budget(config.get('budget', {}))
            if headroom is not None:
                print(f'Manual budget headroom: {money(headroom)}')
            if args.command == 'budget':
                return 0
        flavors = fpt.catalog(config.get('fpt', {}))
        if args.command == 'gpu':
            for item in flavors:
                if args.all or item.available:
                    rate = money(item.hourly_cents) + '/h' if item.available else 'out of stock'
                    print(f'{item.region:14} {item.name:25} {rate}')
            if not any(item.available for item in flavors):
                print('No available GPUs.')
            return 0
        minutes, cost = planning.estimate(spec, flavors)
        print(f"{spec['region']} | {spec['flavor']} | {minutes} billed minutes | "
              f"compute only {money(cost)} | cap {money(spec['max_cost'])}")
        if headroom is None or cost > min(headroom, spec['max_cost']):
            print('Blocked: unknown or insufficient budget, or compute exceeds cap.')
            return 2
        print('Compute estimate fits. Not a quote, approval, or enforced limit.')
        return 0
    except (OSError, UnicodeError, TypeError, AttributeError):
        print('Cannot read configuration or credentials; check setup.', file=sys.stderr)
    except (ValueError, RuntimeError) as error:
        print(error, file=sys.stderr)
    return 1


if __name__ == '__main__':
    sys.exit(main())
