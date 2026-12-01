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