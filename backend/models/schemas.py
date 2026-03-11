from pydantic import BaseModel, Field
from typing import Optional

class Aircraft(BaseModel):
    """
    Represents a single aircraft position from OpenSky.
    Optional fields exist because OpenSky sometimes returns
    null values for altitude, speed, heading when data is
    unavailable from the transponder.
    """
    icao24: str                          # Unique hex identifier
    callsign: str = ""                   # Flight callsign
    origin_country: str = ""             # Country of registration
    longitude: Optional[float] = None   # Current longitude
    latitude: Optional[float] = None    # Current latitude
    altitude: Optional[float] = None    # Altitude in meters
    velocity: Optional[float] = None    # Ground speed in m/s
    heading: Optional[float] = None     # Track angle in degrees
    vertical_rate: Optional[float] = None  # Climb/descent rate m/s
    on_ground: bool = False              # True if on ground
    aircraft_type: str = "unknown"       # Our classification
    threat_weight: float = 1.0          # Our threat score weight

class RegionSummary(BaseModel):
    """
    Summary of military air activity for one flashpoint region.
    This is what gets passed to the escalation engine in Phase 6.
    """
    region_id: str
    region_name: str
    aircraft_count: int
    military_count: int
    max_threat_weight: float
    total_threat_score: float            # Sum of all threat weights
    aircraft: list[Aircraft]