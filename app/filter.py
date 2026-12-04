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


def filter_items(items, region=None, category=None, start_date=None):
    result = []
    for item in items:
        if region and item.get("region") != region:
            continue
        if category:
            full = item.get("category") or ""
            if category not in (full, main_category(full)):
                continue
        if start_date:
            found = item.get("foundDate")
            if not found or found < start_date:
                continue
        result.append(item)
    return result
