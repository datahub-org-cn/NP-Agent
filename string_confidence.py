# SPDX-License-Identifier: MIT
"""Classify STRING network response scores on the native 0–1 scale."""
from contextlib import closing


def unit_score(value):
    score = float(value)
    if not 0 <= score <= 1:
        raise ValueError(f"Expected a STRING network response score from 0 to 1, got {value!r}")
    return score


def confidence_label(score):
    if score >= 0.7:
        return "高(≥0.700)"
    if score >= 0.4:
        return "中(0.400–<0.700)"
    return "低(<0.400)"


def update_snapshot_labels(path):
    """Update only the confidence labels in a working copy of a historical export."""
    from openpyxl import load_workbook
    with closing(load_workbook(path)) as book:
        rows = iter(book["PPI边"].rows)
        header = [cell.value for cell in next(rows)]
        score_col, label_col = header.index("combined_score"), header.index("置信级别")
        changed = 0
        for row in rows:
            label = confidence_label(unit_score(row[score_col].value))
            cell = row[label_col]
            if cell.value != label:
                cell.value = label
                changed += 1
        if changed:
            book.save(path)
    return changed
