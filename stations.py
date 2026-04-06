"""Chennai Metro Station List"""

CHENNAI_METRO_STATIONS = [
    "Alandur",
    "Airport",
    "Ashok Nagar",
    "Chennai International Airport",
    "CMBT",
    "Ekkattuthangal",
    "Guindy",
    "Kaladhipet",
    "Koyambedu",
    "Little Mount",
    "Meenambakkam",
    "Nanganallur Road",
    "Nehru Park",
    "Pallavaram",
    "Puratchi Thalaivar Dr. M.G. Ramachandran Central",
    "St. Thomas Mount",
    "Vadapalani",
    "Wimco Nagar",
    "Thirumangalam",
    "Arumbakkam",
    "Anna Nagar East",
    "Anna Nagar Tower",
    "Shenoy Nagar",
    "Tiruvottiyur",
    "Wimco Nagar Depot"
]

# Fallback fare matrix (station pair -> fare in INR)
FARE_MATRIX = {
    ("Vadapalani", "Alandur"): 16,
    ("Alandur", "Vadapalani"): 16,
    ("Airport", "Ashok Nagar"): 8,
    ("Ashok Nagar", "Airport"): 8,
    ("Koyambedu", "CMBT"): 8,
    ("CMBT", "Koyambedu"): 8,
    ("Guindy", "Little Mount"): 8,
    ("Little Mount", "Guindy"): 8,
    ("Vadapalani", "Guindy"): 24,
    ("Guindy", "Vadapalani"): 24,
    ("Airport", "Alandur"): 16,
    ("Alandur", "Airport"): 16,
    ("Koyambedu", "Vadapalani"): 16,
    ("Vadapalani", "Koyambedu"): 16,
    ("CMBT", "Airport"): 32,
    ("Airport", "CMBT"): 32,
    ("Pallavaram", "Alandur"): 8,
    ("Alandur", "Pallavaram"): 8,
}

def get_default_fare(from_station, to_station):
    """Get fare from matrix or return default based on distance estimate"""
    pair = (from_station, to_station)
    if pair in FARE_MATRIX:
        return FARE_MATRIX[pair]
    # Default fare if not in matrix
    return 16
