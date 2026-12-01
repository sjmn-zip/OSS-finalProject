def search_items(items, keyword=""):
    word = (keyword or "").strip().lower()
    if not word:
        return list(items)

    result = []
    for item in items:
        name = (item.get("name") or "").lower()
        title = (item.get("title") or "").lower()
        if word in name or word in title:
            result.append(item)
    return result

def main_category(category):
    return (category or "").split(">")[0].strip()

def filter_items(items, region=None, category=None,
                 start_date=None, end_date=None):
    if start_date and end_date and start_date > end_date:
        start_date, end_date = end_date, start_date

    result = []
    for item in items:
        if region and item.get("region") != region:
            continue
        if category:
            full = item.get("category") or ""
            if category not in (full, main_category(full)):
                continue
        if start_date or end_date:
            found = item.get("foundDate")
            if not found:
                continue
            if start_date and found < start_date:
                continue
            if end_date and found > end_date:
                continue
        result.append(item)
    return result