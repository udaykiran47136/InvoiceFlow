import csv
from pathlib import Path
from parser import FIELDS, run, parse_row
from datetime import date
from decimal import Decimal

root = Path(__file__).resolve().parent
# Synthetic cases derived from the first supplied row.
with (root/'inputs/practice-data.csv').open(newline='') as f:
    reader = csv.reader(f)
    header = next(reader)
    first = next(reader)
for name, rows in [('empty', []), ('invalid', [first, first[:3]+['bad']+first[4:], first[:5]+['101'], first[:-1]])]:
    with (root/f'tests/{name}.csv').open('w', newline='') as f:
        csv.writer(f).writerows([header]+rows)
cases = [('T01','Normal input','inputs/practice-data.csv','normal',('OK',160,0)),('T02','Empty input','tests/empty.csv','empty',('EMPTY',0,0)),('T03','Constraint violation','tests/invalid.csv','invalid',('ROW_ERRORS',1,3))]
with (root/'outputs/validation-results.csv').open('w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['test_id','test_case','expected','observed','pass_fail','evidence'])
    for ident,label,source,name,expected in cases:
        result = run(root/source, root/f'outputs/{name}')
        observed = tuple(result[k] for k in ['status','accepted','rejected'])
        with (root/f'outputs/{name}/parsed.csv').open(newline='') as out:
            rows = list(csv.reader(out))
        passed = observed == expected and rows[0] == FIELDS and len(rows)-1 == expected[1]
        if name == 'normal':
            with (root/source).open(newline='') as original:
                passed = passed and rows == list(csv.reader(original))
            typed = parse_row(first)
            passed = passed and type(typed['quantity']) is int and type(typed['date']) is date and all(type(typed[k]) is Decimal for k in ['unit_price','tax_rate'])
        if name == 'invalid':
            log = (root/f'outputs/{name}/parser.log').read_text()
            passed = passed and all(f'ERROR line {n}:' in log for n in [3,4,5]) and rows[1] == first
        writer.writerow([ident,label,str(expected),str(observed),'PASS' if passed else 'FAIL',f'outputs/{name}/parser.log; parsed.csv'])
        print(ident, observed, 'PASS' if passed else 'FAIL')
        assert passed
