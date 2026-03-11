import httpx
import asyncio
from models.schemas import Aircraft, RegionSummary
from config import (
    OPENSKY_USERNAME,
    OPENSKY_PASSWORD,
    OPENSKY_URL,
    REGIONS,
    AIRCRAFT_WEIGHTS,
    MILITARY_CALLSIGNS,
)


def classify_aircraft(callsign: str) -> tuple[str, float]:
    """
    Takes a callsign string, checks it against known military
    callsign prefixes, returns (aircraft_type, threat_weight).

    If no match found returns ("unknown", 1.0).

    Why prefixes and not exact matches?
    Callsigns include flight numbers after the prefix.
    E.g. "RCH907" is a tanker — prefix "RCH" identifies it.
    """
    callsign = callsign.upper().strip()
    for aircraft_type, prefixes in MILITARY_CALLSIGNS.items():
        for prefix in prefixes:
            if callsign.startswith(prefix):
                return aircraft_type, AIRCRAFT_WEIGHTS[aircraft_type]
    return "unknown", AIRCRAFT_WEIGHTS["unknown"]


def is_military(callsign: str) -> bool:
    """
    Returns True if callsign matches any known military prefix.
    This is our first filter — non-military flights are discarded
    before they enter the pipeline.
    """
    if not callsign or not callsign.strip():
        return False
    callsign = callsign.upper().strip()
    all_prefixes = [
        prefix
        for prefixes in MILITARY_CALLSIGNS.values()
        for prefix in prefixes
    ]
    return any(callsign.startswith(p) for p in all_prefixes)


async def fetch_aircraft_for_region(
    region_id: str,
) -> RegionSummary:
    """
    Fetches all aircraft in a flashpoint region bounding box.
    Filters for military only.
    Returns a RegionSummary with threat scoring.

    OpenSky states/all response format:
    Each state vector is a list with fixed positions:
    [0]  icao24
    [1]  callsign
    [2]  origin_country
    [3]  time_position
    [4]  last_contact
    [5]  longitude
    [6]  latitude
    [7]  baro_altitude
    [8]  on_ground
    [9]  velocity
    [10] true_track (heading)
    [11] vertical_rate
    """
    region = REGIONS[region_id]
    bbox = region["bbox"]

    params = {
        "lamin": bbox["lamin"],
        "lomin": bbox["lomin"],
        "lamax": bbox["lamax"],
        "lomax": bbox["lomax"],
    }

    # Use credentials if available for higher rate limits
    auth = None
    if OPENSKY_USERNAME and OPENSKY_PASSWORD:
        auth = (OPENSKY_USERNAME, OPENSKY_PASSWORD)

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(
                OPENSKY_URL,
                params=params,
                auth=auth,
            )
            resp.raise_for_status()
            data = resp.json()
    except httpx.TimeoutException:
        print(f"[OpenSky] Timeout for region {region_id}")
        return _empty_summary(region_id, region["name"])
    except httpx.HTTPStatusError as e:
        print(f"[OpenSky] HTTP error for {region_id}: {e.response.status_code}")
        return _empty_summary(region_id, region["name"])
    except Exception as e:
        print(f"[OpenSky] Unexpected error for {region_id}: {e}")
        return _empty_summary(region_id, region["name"])

    states = data.get("states") or []
    military_aircraft = []

    for state in states:
        # Skip if state vector is malformed
        if not state or len(state) < 12:
            continue

        callsign = (state[1] or "").strip()

        # Filter — only keep military callsigns
        if not is_military(callsign):
            continue

        aircraft_type, threat_weight = classify_aircraft(callsign)

        try:
            aircraft = Aircraft(
                icao24=state[0] or "",
                callsign=callsign,
                origin_country=state[2] or "",
                longitude=state[5],
                latitude=state[6],
                altitude=state[7],
                velocity=state[9],
                heading=state[10],
                vertical_rate=state[11],
                on_ground=bool(state[8]),
                aircraft_type=aircraft_type,
                threat_weight=threat_weight,
            )
            military_aircraft.append(aircraft)
        except Exception as e:
            print(f"[OpenSky] Validation error for {callsign}: {e}")
            continue

    total_threat_score = sum(ac.threat_weight for ac in military_aircraft)
    max_weight = max(
        (ac.threat_weight for ac in military_aircraft),
        default=0.0
    )

    return RegionSummary(
        region_id=region_id,
        region_name=region["name"],
        aircraft_count=len(states),
        military_count=len(military_aircraft),
        max_threat_weight=max_weight,
        total_threat_score=total_threat_score,
        aircraft=military_aircraft,
    )


def _empty_summary(region_id: str, region_name: str) -> RegionSummary:
    """
    Returns an empty RegionSummary when API call fails.
    This ensures the pipeline never crashes from one failed region.
    """
    return RegionSummary(
        region_id=region_id,
        region_name=region_name,
        aircraft_count=0,
        military_count=0,
        max_threat_weight=0.0,
        total_threat_score=0.0,
        aircraft=[],
    )


async def fetch_all_regions() -> dict[str, RegionSummary]:
    """
    Fetches all 5 regions CONCURRENTLY using asyncio.gather.

    Why concurrent and not sequential?
    Sequential = 5 API calls × ~2s each = ~10s total wait.
    Concurrent = all 5 fire simultaneously = ~2s total wait.

    This is the function every other module calls.
    """
    tasks = [
        fetch_aircraft_for_region(region_id)
        for region_id in REGIONS
    ]

    results = await asyncio.gather(*tasks, return_exceptions=True)

    output = {}
    for region_id, result in zip(REGIONS.keys(), results):
        if isinstance(result, Exception):
            print(f"[OpenSky] gather error for {region_id}: {result}")
            output[region_id] = _empty_summary(
                region_id, REGIONS[region_id]["name"]
            )
        else:
            output[region_id] = result

    return output