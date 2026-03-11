import os
from dotenv import load_dotenv

load_dotenv()

# OpenSky credentials
OPENSKY_USERNAME = os.getenv("krishpunjabix250")
OPENSKY_PASSWORD = os.getenv("Kekw6969$")

# Aisstream key (used in Phase 2)
AISSTREAM_API_KEY = os.getenv("282a2d352cb6cd0930d8568ee5566cb5aa6d9850")

# Upstash Redis (used in Phase 5)
UPSTASH_REDIS_REST_URL = os.getenv("https://exact-labrador-67444.upstash.io")
UPSTASH_REDIS_REST_TOKEN = os.getenv("gQAAAAAAAQd0AAIncDE0OWYyYzg0NDBlNzQ0NDA3ODc1ZTRhYjAwZGRlNTRjMXAxNjc0NDQ")

# Flashpoint regions — bounding boxes
# lamin = minimum latitude, lamax = maximum latitude
# lomin = minimum longitude, lomax = maximum longitude
REGIONS = {
    "taiwan_strait": {
        "name": "Taiwan Strait",
        "bbox": {
            "lamin": 21.0,
            "lomin": 118.0,
            "lamax": 27.0,
            "lomax": 123.0
        }
    },
    "persian_gulf": {
        "name": "Persian Gulf",
        "bbox": {
            "lamin": 23.0,
            "lomin": 48.0,
            "lamax": 30.0,
            "lomax": 60.0
        }
    },
    "black_sea": {
        "name": "Black Sea",
        "bbox": {
            "lamin": 40.5,
            "lomin": 27.5,
            "lamax": 47.0,
            "lomax": 41.5
        }
    },
    "korean_peninsula": {
        "name": "Korean Peninsula",
        "bbox": {
            "lamin": 33.0,
            "lomin": 124.0,
            "lamax": 43.0,
            "lomax": 132.0
        }
    },
    "horn_of_africa": {
        "name": "Horn of Africa",
        "bbox": {
            "lamin": 8.0,
            "lomin": 40.0,
            "lamax": 18.0,
            "lomax": 55.0
        }
    },
}

# Aircraft type threat weights
# Higher weight = stronger escalation signal
AIRCRAFT_WEIGHTS = {
    "bomber":    4.0,  # B-52, B-1, Tu-95 — strategic strike
    "tanker":    3.0,  # KC-135, IL-78 — extends combat range
    "awacs":     2.5,  # E-3, A-50 — airborne surveillance
    "isr":       2.5,  # RC-135, P-8 — intelligence gathering
    "fighter":   2.0,  # F-22, Su-35, J-20
    "helicopter": 1.5, # Military rotary wing
    "transport": 1.0,  # C-17, C-130 — logistics
    "unknown":   1.0,  # Unclassified military
}

# Known military callsign prefixes mapped to aircraft type
# These are real ICAO callsign prefixes used by military operators
MILITARY_CALLSIGNS = {
    "tanker":    ["RCH", "JAKE", "ATLAS", "QUID", "LAGR"],
    "awacs":     ["DRAGON", "CROW", "SPUR", "ORBIT"],
    "isr":       ["COBRA", "SIGIL", "GHOST", "STING"],
    "bomber":    ["DEATH", "BONE", "BUFF", "EXILE"],
    "fighter":   ["VIPER", "EAGLE", "RAPTOR", "HORNET", "KNIFE"],
    "transport": ["REACH", "GOAT", "ROCKY", "BISON"],
}

# OpenSky API base URL
OPENSKY_URL = "https://opensky-network.org/api/states/all"