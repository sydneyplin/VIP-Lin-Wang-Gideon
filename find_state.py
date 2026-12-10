def find_st(lat, lon):
    from geopy.geocoders import Nominatim

    # Initialize the geocoder
    geolocator = Nominatim(user_agent="single_point_finder")

    try:
        # Perform reverse geocoding
        location = geolocator.reverse((lat, lon), timeout=10)
        
        if location and 'address' in location.raw:
            address = location.raw['address']
            
            # Nominatim provides the ISO code (e.g., "US-NY") under 'ISO3166-2-lvl4'
            state_code = address.get('ISO3166-2-lvl4') or address.get('state_code')
            
            if state_code:
                # Strip the country code prefix to get just "NY"
                state_acronym = state_code.split('-')[-1].upper()
            
    except Exception as e:
        return 0
    return state_acronym