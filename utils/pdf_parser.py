
def parse_page_numbers(page_numbers_str):
    page_numbers = []
    for part in page_numbers_str.split(','):
        part = part.strip()
        if '-' in part:
            start, end = part.split('-')
            page_numbers.extend(range(int(start) - 1, int(end)))
        else:
            page_numbers.append(int(part) - 1)
    return page_numbers
