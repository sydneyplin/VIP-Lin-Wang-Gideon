def grade_check(latitude, long, use_land):
    from pyhigh import get_elevation
    
    area = use_land * 4046.86   # conversion from acres to square meters
    width = area ** 0.5         # width of a square plot in m

    # EW check
    # 1 deg ~ 111139 m --> we can use this approximation because we are working off of a very small dx
    east = ((latitude * 111139) + (width / 2)) / 111139
    west = ((latitude * 111139) - (width / 2)) / 111139
    grade_ew = abs(get_elevation(lat = east, lon = long) - get_elevation(lat = west, lon = long)) / width # unitless, meters high / meters wide
    # NS check
    north = ((long * 111139) + (width / 2)) / 111139
    south = ((long * 111139) - (width / 2)) / 111139
    grade_ns = abs(get_elevation(lat = latitude, lon = north) - get_elevation(lat = latitude, lon = south)) / width # unitless, meters high / meters wide
    # NE-SW check
    grade_ne_sw = abs(get_elevation(lat = east, lon = north) - get_elevation(lat = west, lon = south)) / width # unitless, meters high / meters wide
    # NW-SE check
    grade_nw_se = abs(get_elevation(lat = west, lon = north) - get_elevation(lat = east, lon = south)) / width # unitless, meters high / meters wide

    largest_grade = max(grade_ew, grade_ns, grade_ne_sw, grade_nw_se)

    return largest_grade