"""Write test results to a file for clean reading."""
import sys, os, io
BASE = os.path.dirname(os.path.abspath(__file__))
PARTYCHECK = os.path.join(BASE, 'partycheck')
sys.path.insert(0, PARTYCHECK)
os.chdir(PARTYCHECK)
from app.import_service import ImportService
from app.validation_service import ValidationService
from app.export_service import ExportService

TEST_DIR = os.path.join('test_data', 'real_anonymized')
test_files = [
    ('积极分子_上半年_50人.xlsx', 'activist', 'output_activist_1'),
    ('积极分子_下半年_50人.xlsx', 'activist', 'output_activist_2'),
    ('发展对象_50人.xlsx', 'development', 'output_dev'),
    ('预备党员_2021_50人.xlsx', 'probationary', 'output_pre_2021'),
    ('预备党员_2025_50人.xlsx', 'probationary', 'output_pre_2025'),
]

lines = []
summary_rows = []

for fname, exp_type, out_dir in test_files:
    fpath = os.path.join(TEST_DIR, fname)
    out_path = os.path.join(TEST_DIR, out_dir)
    os.makedirs(out_path, exist_ok=True)

    lines.append(f"\n{'='*70}")
    lines.append(f"FILE: {fname}")
    lines.append(f"{'='*70}")

    imp = ImportService()
    r = imp.import_file(fpath)
    if not r.success:
        lines.append(f"  IMPORT FAILED: {r.message}")
        summary_rows.append((fname, "FAIL", r.message, 0, 0, 0, 0, 0, 0))
        continue

    type_ok = r.table_type == exp_type
    lines.append(f"  Import:     OK ({r.record_count} records)")
    lines.append(f"  Type:       {r.table_type} ({r.table_type_name}) [{'PASS' if type_ok else 'FAIL expected='+exp_type}]")
    if r.detection:
        lines.append(f"  Confidence: {r.detection.confidence:.0%}")
        lines.append(f"  Matched:    {len(r.detection.matched_fields)} fields")
        if r.detection.missing_fields:
            lines.append(f"  Missing:    {r.detection.missing_fields}")
        if r.detection.extra_fields:
            lines.append(f"  Extra:      {r.detection.extra_fields}")

    v = ValidationService()
    vr = v.validate(r)

    lines.append(f"")
    lines.append(f"  Validation Results:")
    lines.append(f"    Total:       {vr.total_count}")
    lines.append(f"    Normal:      {vr.normal_count}")
    lines.append(f"    Issues:      {vr.issue_count}")
    lines.append(f"    Critical:    {vr.critical_count}")
    lines.append(f"    Warning:     {vr.warning_count}")
    lines.append(f"    Info:        {vr.info_count}")
    lines.append(f"    Norm Fixes:  {vr.normalization_fixes}")
    lines.append(f"    Duration:    {vr.duration_ms}ms")

    if vr.issues:
        lines.append(f"")
        lines.append(f"  Issues (showing first 15):")
        for i, iss in enumerate(vr.issues[:15], 1):
            lines.append(f"    {i:2d}. [{iss.severity}] Row {iss.row_index} | {iss.person_name} | {iss.field_name}")
            lines.append(f"        {iss.message}")
            if iss.suggestion:
                lines.append(f"        Suggestion: {iss.suggestion}")

    # Export
    try:
        e = ExportService()
        er = e.export_all(vr, out_path)
        lines.append(f"")
        lines.append(f"  Export: {er.message}")
        exported = os.listdir(out_path)
        lines.append(f"  Files:  {exported}")
    except Exception as ex:
        lines.append(f"  Export ERROR: {ex}")

    summary_rows.append((fname, "PASS" if type_ok else "FAIL",
                          r.table_type, r.record_count,
                          vr.issue_count, vr.critical_count,
                          vr.warning_count, vr.info_count,
                          vr.normalization_fixes))

lines.append(f"\n\n{'='*70}")
lines.append("SUMMARY TABLE")
lines.append(f"{'='*70}")
lines.append(f"{'File':<35} {'Type':>6} {'Recs':>5} {'Issues':>7} {'Crit':>5} {'Warn':>5} {'Info':>5} {'Fixes':>6}")
lines.append("-" * 90)
for row in summary_rows:
    fname, status, typ, recs, iss, crit, warn, info, fixes = row
    lines.append(f"{fname:<35} {status:>6} {recs:>5} {iss:>7} {crit:>5} {warn:>5} {info:>5} {fixes:>6}")

# Write to file
os.chdir(BASE)
with open('test_results.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))
print("Results written to test_results.txt")
