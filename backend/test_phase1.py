import asyncio
from ingestion.opensky import fetch_all_regions


async def main():
    print("=" * 60)
    print("GEOPOLITICAL ESCALATION TRACKER OS")
    print("Phase 1 Test — Military Flight Ingestion")
    print("=" * 60)

    results = await fetch_all_regions()

    for region_id, summary in results.items():
        print(f"\n📍 {summary.region_name.upper()}")
        print(f"   Total aircraft in region : {summary.aircraft_count}")
        print(f"   Military aircraft found  : {summary.military_count}")
        print(f"   Total threat score       : {summary.total_threat_score:.1f}")
        print(f"   Highest threat weight    : {summary.max_threat_weight:.1f}")

        if summary.aircraft:
            print(f"   Detected:")
            for ac in summary.aircraft:
                print(
                    f"     ✈ {ac.callsign:<12} "
                    f"type={ac.aircraft_type:<10} "
                    f"weight={ac.threat_weight} "
                    f"lat={ac.latitude} "
                    f"lon={ac.longitude} "
                    f"alt={ac.altitude}m"
                )
        else:
            print(f"   No military aircraft detected at this time.")

    print("\n" + "=" * 60)
    print("Phase 1 test complete.")
    print("=" * 60)


asyncio.run(main())