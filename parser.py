import argparse
import csv
import json
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

FIELDS = ['invoice_id', 'date', 'customer_code', 'quantity', 'unit_price', 'tax_rate']


def parse_row(row):
    if len(row) != len(FIELDS):
        raise ValueError('wrong number of columns')
    invoice, day, customer, quantity, price, tax = [v.strip() for v in row]
    if not all([invoice, day, customer, quantity, price, tax]):
        raise ValueError('missing field')
    parsed_date = date.fromisoformat(day)
    if parsed_date.isoformat() != day:
        raise ValueError('date must be YYYY-MM-DD')
    quantity = int(quantity)
    price, tax = Decimal(price), Decimal(tax)
    if quantity <= 0:
        raise ValueError('quantity must be positive')
    if not price.is_finite() or price < 0:
        raise ValueError('unit_price must be finite and nonnegative')
    if not tax.is_finite() or not 0 <= tax <= 100:
        raise ValueError('tax_rate must be between 0 and 100')
    return dict(zip(FIELDS, [invoice, parsed_date, customer, quantity, price, tax]))


def run(source, destination):
    source, destination = Path(source), Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    accepted = rejected = 0
    status = 'OK'
    with (destination / 'parsed.csv').open('w', newline='', encoding='utf-8') as out, (destination / 'parser.log').open('w', encoding='utf-8') as log:
        writer = csv.DictWriter(out, fieldnames=FIELDS)
        writer.writeheader()
        try:
            with source.open(newline='', encoding='utf-8-sig') as f:
                reader = csv.reader(f, strict=True)
                if next(reader, None) != FIELDS:
                    raise ValueError('missing or incorrect header')
                while True:
                    line = reader.line_num + 1
                    try:
                        row = next(reader)
                    except StopIteration:
                        break
                    except csv.Error as exc:
                        rejected += 1
                        log.write(f'ERROR line {line}: CSV syntax: {exc}\n')
                        continue
                    try:
                        writer.writerow(parse_row(row))
                        accepted += 1
                    except (ValueError, InvalidOperation) as exc:
                        rejected += 1
                        log.write(f'ERROR line {line}: {exc}\n')
                if not accepted and not rejected:
                    status = 'EMPTY'
                    log.write('WARNING: no data rows\n')
                elif rejected:
                    status = 'ROW_ERRORS'
        except (OSError, ValueError, csv.Error) as exc:
            status = 'INPUT_ERROR'
            log.write(f'ERROR input: {exc}\n')
        result = dict(status=status, accepted=accepted, rejected=rejected)
        log.write(json.dumps(result) + '\n')
    return result


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description='Parse synthetic invoice CSV')
    cli.add_argument('source', nargs='?', default='inputs/practice-data.csv')
    cli.add_argument('destination', nargs='?', default='outputs/normal')
    args = cli.parse_args()
    result = run(args.source, args.destination)
    print(json.dumps(result))
    raise SystemExit(0 if result['status'] == 'OK' else 1)
