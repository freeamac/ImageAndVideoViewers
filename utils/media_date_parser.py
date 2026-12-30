"""Utilities for converting human-readable media dates into sortable integers."""


def media_date_parser(media_date_string: str) -> int:
    """Convert a human-readable media date into an integer sort key.

    The function accepts years, month-and-year values, month-day-year values,
    approximate year descriptions, and the literal value ``"Unknown"``.
    Accepted formats include ``"2024"``, ``"June, 2024"``,
    ``"March 14th, 2024"``, ``"Circa 2024"``, and ``"Summer 2024"``.

    Normalized values use ``year * 10000 + month_value + day_value``.
    Month values range from 100 (January) to 1200 (December). Approximate
    adjectives use offsets from 0 to 1225, allowing them to sort within their
    year. For example, ``"March 14th, 2024"`` produces ``20240314``.

    Args:
        media_date_string: A media date string. Leading and trailing whitespace
            is ignored for an exact ``"Unknown"`` match and for year-only
            values.

    Returns:
        An integer sort key. ``"Unknown"`` returns ``1000000000``. Invalid
        month names and date adjectives print an error and return the
        year-only or year-and-month portion that could be determined.

    Raises:
        ValueError: If a numeric portion cannot be converted to an integer,
            or if a day or approximate-year value has no valid numeric prefix.

    Examples:
        >>> media_date_parser("2024")
        20240000
        >>> media_date_parser("June, 2024")
        20240600
        >>> media_date_parser("March 14th, 2024")
        20240314
        >>> media_date_parser("Summer 2024")
        20240700
        >>> media_date_parser("Unknown")
        1000000000
    """
    unknown_value = 1000000000
    year_adjectives = {'Circa': 0,
                        'Spring': 400,
                        'Summer': 700,
                        'Fall': 1000,
                        'Winter': 1200,
                        'Christmas': 1225}
    month_names = {'January': 100,
                    'February': 200,
                    'March': 300,
                    'April': 400,
                    'May': 500,
                    'June': 600,
                    'July': 700,
                    'August': 800,
                    'September': 900,
                    'October': 1000,
                    'November': 1100,
                    'December': 1200}
    month_max_days = {'January': 31,
                    'February': 28,
                    'March': 31,
                    'April': 30,
                    'May': 31,
                    'June': 30,
                    'July': 31,
                    'August': 31,
                    'September': 30,
                    'October': 31,
                    'November': 30,
                    'December': 31}
    year_multiplier = 10000

    # Check if we have an "Unknown" date
    clean_media_date_string = media_date_string.strip()
    if clean_media_date_string == 'Unknown':
        return unknown_value

    # Do we have more than just a year?
    if ',' in media_date_string:
        part_1, part_2 = media_date_string.split(',')
        part_1 = part_1.strip()
        part_2 = part_2.strip()
        year = int(part_2)

        # Do we have a month and day?
        if ' ' in part_1:
            month, day = part_1.split(' ')
            month = month.strip()
            day = day.strip()

            # Do we have an invalid month?
            if month not in month_names.keys():
                print(f"Invalid month date format: {media_date_string}")
                return year * year_multiplier
            

            # Get month a month value
            month_value = month_names[month]

            # Ensure there is something to parse for a date ordinal
            if (len(day) < 3):
                print(f"Invalid day. Missing ordinal? {media_date_string}")
                return year * year_multiplier + month_value

            # Get day value and date ordinal
            date_ordinal = day[-2:]
            try:
                day_value = int(day[:-2])
            except ValueError:
                print(f"Invalid integer day value {day[:-2]}: {media_date_string}")
                return year * year_multiplier

            # Do we have an invalid date ordinal?
            if date_ordinal not in ['st', 'nd', 'rd', 'th']:
                print(f"Invalid date ordinal: {media_date_string}")
                return year * year_multiplier + month_value + day_value
            
            # Is the day value to big for the month?
            if day_value > month_max_days[month]:
                # Handle Feb 29th valid exception
                if (day_value == 29) and (month == "February") and (year % 4 == 0):
                    return year * year_multiplier + month_value + day_value
                print(f"Day to big for the month: {media_date_string}")
                return year * year_multiplier + month_value
            
            # Check the correct date ordinal is specified
            if (day_value % 10 == 1) and (date_ordinal != 'st'):
                if (day_value == 11):
                    if (date_ordinal != 'th'):
                        print(f"Invalid date ordinal {date_ordinal} for {day_value}. Should be 'th': {media_date_string}")
                else:
                    print(f"Invalid date ordinal {date_ordinal} for {day_value}. Should be 'st': {media_date_string}")
                return year * year_multiplier + month_value + day_value
            if (day_value % 10 == 2) and (date_ordinal != 'nd'):
                if (day_value == 12):
                    if (date_ordinal != 'th'):
                        print(f"Invalid date ordinal {date_ordinal} for {day_value}. Should be 'th': {media_date_string}")
                else:
                    print(f"Invalid date ordinal {date_ordinal} for {day_value}. Should be 'nd': {media_date_string}")
                return year * year_multiplier + month_value + day_value
            if (day_value % 10 == 3) and (date_ordinal != 'rd'):
                if (day_value == 13):
                    if (date_ordinal != 'th'):
                        print(f"Invalid date ordinal {date_ordinal} for {day_value}. Should be 'th': {media_date_string}")
                else:
                    print(f"Invalid date ordinal. Should be 'rd': {media_date_string}")
                return year * year_multiplier + month_value + day_value  
            return year * year_multiplier + month_value + day_value  
        # Just a month
        else:
            # Check it is a valid month
            if part_1 not in month_names.keys():
                print(f"Invalid month date format: {media_date_string}")
                return year * year_multiplier
            else:
                return year * year_multiplier + month_names[part_1]
    # Do we have a time approximation adjective?
    elif ' ' in media_date_string:
        part_1, part_2 = media_date_string.split(' ')
        part_2 = part_2.strip()
        year = int(part_2)
        if part_1 not in year_adjectives.keys():
            print(f"Invalid date format: {media_date_string}")
            return year * year_multiplier
        else:
            return year * year_multiplier + year_adjectives[part_1]
    # Just a year
    else:
        return int(media_date_string.strip()) * year_multiplier