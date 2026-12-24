"""Development/test-only seed script for RESQ.

Generates clearly-labelled SYNTHETIC demonstration data around Bengaluru.
Never presents this as real-world data. Refuses to run when APP_ENV is production.
"""

from geoalchemy2.shape import from_shape
from shapely.geometry import Point
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import (
    Incident,
    IncidentCategory,
    IncidentSeverity,
    IncidentStatus,
    Resource,
    User,
    UserRole,
)

BENGALURU_CENTER = (12.9716, 77.5946)  # lat, lon

INCIDENTS = [
    {
        "title": "Heavy flooding on MG Road near Brigade Road",
        "description": "Waterlogging reported after heavy rain; vehicles stranded.",
        "category": IncidentCategory.FLOOD,
        "severity": IncidentSeverity.HIGH,
        "status": IncidentStatus.VERIFIED,
        "lat": 12.9750, "lon": 77.6050,
        "address": "MG Road, Bengaluru, Karnataka",
        "source": "voqalize",
    },
    {
        "title": "Fire in residential building, Koramangala",
        "description": "Smoke seen coming from 3rd floor apartment; residents evacuating.",
        "category": IncidentCategory.FIRE,
        "severity": IncidentSeverity.CRITICAL,
        "status": IncidentStatus.IN_PROGRESS,
        "lat": 12.9350, "lon": 77.6250,
        "address": "Koramangala 5th Block, Bengaluru",
        "source": "mobile_app",
    },
    {
        "title": "Earthquake tremors felt in Indiranagar",
        "description": "Mild tremors reported; no structural damage confirmed yet.",
        "category": IncidentCategory.EARTHQUAKE,
        "severity": IncidentSeverity.MEDIUM,
        "status": IncidentStatus.UNDER_REVIEW,
        "lat": 12.9780, "lon": 77.6400,
        "address": "Indiranagar, Bengaluru",
        "source": "citizen_call",
    },
    {
        "title": "Landslide blocking road near Nandi Hills",
        "description": "Debris on road; traffic diverted.",
        "category": IncidentCategory.LANDSLIDE,
        "severity": IncidentSeverity.HIGH,
        "status": IncidentStatus.REPORTED,
        "lat": 13.3900, "lon": 77.6800,
        "address": "Nandi Hills Road, Bengaluru Rural",
        "source": "web",
    },
    {
        "title": "Cyclone alert - coastal preparedness",
        "description": "Precautionary monitoring; citizens advised to stay indoors.",
        "category": IncidentCategory.CYCLONE,
        "severity": IncidentSeverity.LOW,
        "status": IncidentStatus.REPORTED,
        "lat": 12.9000, "lon": 77.5500,
        "address": "South Bengaluru",
        "source": "voqalize",
    },
    {
        "title": "Medical emergency near Whitefield",
        "description": "Elderly person collapsed; needs ambulance.",
        "category": IncidentCategory.MEDICAL,
        "severity": IncidentSeverity.CRITICAL,
        "status": IncidentStatus.ASSIGNED,
        "lat": 12.9690, "lon": 77.7500,
        "address": "Whitefield, Bengaluru",
        "source": "mobile_app",
    },
    {
        "title": "Bridge crack detected, Electronic City",
        "description": "Visible crack on pedestrian bridge; inspection needed.",
        "category": IncidentCategory.INFRASTRUCTURE,
        "severity": IncidentSeverity.MEDIUM,
        "status": IncidentStatus.REPORTED,
        "lat": 12.8450, "lon": 77.6650,
        "address": "Electronic City, Bengaluru",
        "source": "web",
    },
    {
        "title": "Garbage fire, Basavanagudi",
        "description": "Small fire in garbage pile; smoke causing discomfort.",
        "category": IncidentCategory.FIRE,
        "severity": IncidentSeverity.LOW,
        "status": IncidentStatus.RESOLVED,
        "lat": 12.9400, "lon": 77.5750,
        "address": "Basavanagudi, Bengaluru",
        "source": "citizen_call",
    },
    {
        "title": "Waterlogging, Jayanagar 4th Block",
        "description": "Street flooded; two-wheelers stuck.",
        "category": IncidentCategory.FLOOD,
        "severity": IncidentSeverity.MEDIUM,
        "status": IncidentStatus.UNDER_REVIEW,
        "lat": 12.9250, "lon": 77.5850,
        "address": "Jayanagar 4th Block, Bengaluru",
        "source": "mobile_app",
    },
    {
        "title": "Power outage, Malleshwaram",
        "description": "No electricity since morning; residents affected.",
        "category": IncidentCategory.INFRASTRUCTURE,
        "severity": IncidentSeverity.MEDIUM,
        "status": IncidentStatus.REPORTED,
        "lat": 13.0000, "lon": 77.5700,
        "address": "Malleshwaram, Bengaluru",
        "source": "web",
    },
    {
        "title": "Minor collision, Hebbal flyover",
        "description": "Two-vehicle collision; no injuries reported.",
        "category": IncidentCategory.INFRASTRUCTURE,
        "severity": IncidentSeverity.LOW,
        "status": IncidentStatus.REPORTED,
        "lat": 13.0350, "lon": 77.5900,
        "address": "Hebbal Flyover, Bengaluru",
        "source": "voqalize",
    },
    {
        "title": "Gas leak suspicion, Rajajinagar",
        "description": "Strong gas smell reported near commercial complex.",
        "category": IncidentCategory.INFRASTRUCTURE,
        "severity": IncidentSeverity.HIGH,
        "status": IncidentStatus.UNDER_REVIEW,
        "lat": 12.9800, "lon": 77.5550,
        "address": "Rajajinagar, Bengaluru",
        "source": "citizen_call",
    },
    {
        "title": "Tree fallen on road, Banashankari",
        "description": "Large tree fell blocking one lane.",
        "category": IncidentCategory.INFRASTRUCTURE,
        "severity": IncidentSeverity.LOW,
        "status": IncidentStatus.RESOLVED,
        "lat": 12.9100, "lon": 77.5600,
        "address": "Banashankari 2nd Stage, Bengaluru",
        "source": "web",
    },
    {
        "title": "Medical camp needed, Anekal",
        "description": "Remote area requests mobile medical unit.",
        "category": IncidentCategory.MEDICAL,
        "severity": IncidentSeverity.MEDIUM,
        "status": IncidentStatus.REPORTED,
        "lat": 12.6900, "lon": 77.7100,
        "address": "Anekal, Bengaluru Rural",
        "source": "mobile_app",
    },
    {
        "title": "Fire in godown, Peenya industrial area",
        "description": "Warehouse fire; fire brigade dispatched.",
        "category": IncidentCategory.FIRE,
        "severity": IncidentSeverity.CRITICAL,
        "status": IncidentStatus.IN_PROGRESS,
        "lat": 13.0200, "lon": 77.5100,
        "address": "Peenya Industrial Area, Bengaluru",
        "source": "voqalize",
    },
    {
        "title": "Landslip near Hosur road",
        "description": "Soil slipped onto road after rain.",
        "category": IncidentCategory.LANDSLIDE,
        "severity": IncidentSeverity.MEDIUM,
        "status": IncidentStatus.REPORTED,
        "lat": 12.8700, "lon": 77.7200,
        "address": "Hosur Road, Bengaluru",
        "source": "web",
    },
    {
        "title": "Minor flood, CV Raman Nagar",
        "description": "Street waterlogging; receding slowly.",
        "category": IncidentCategory.FLOOD,
        "severity": IncidentSeverity.LOW,
        "status": IncidentStatus.REPORTED,
        "lat": 12.9900, "lon": 77.6600,
        "address": "CV Raman Nagar, Bengaluru",
        "source": "citizen_call",
    },
    {
        "title": "Structural crack, old building, Chickpet",
        "description": "Crack in heritage building wall; inspection requested.",
        "category": IncidentCategory.INFRASTRUCTURE,
        "severity": IncidentSeverity.LOW,
        "status": IncidentStatus.REPORTED,
        "lat": 12.9550, "lon": 77.5800,
        "address": "Chickpet, Bengaluru",
        "source": "web",
    },
    {
        "title": "Medical emergency, Jayanagar",
        "description": "Chest pain reported; ambulance en route.",
        "category": IncidentCategory.MEDICAL,
        "severity": IncidentSeverity.HIGH,
        "status": IncidentStatus.ASSIGNED,
        "lat": 12.9200, "lon": 77.5900,
        "address": "Jayanagar, Bengaluru",
        "source": "mobile_app",
    },
    {
        "title": "Fireworks fire, Malleswaram ground",
        "description": "Small fire from fireworks; under control.",
        "category": IncidentCategory.FIRE,
        "severity": IncidentSeverity.LOW,
        "status": IncidentStatus.CLOSED,
        "lat": 12.9950, "lon": 77.5750,
        "address": "Malleswaram Ground, Bengaluru",
        "source": "voqalize",
    },
]


def seed(db: Session) -> None:
    _refuse_production()
    print("Seeding RESQ synthetic demonstration data...")

    # Clear existing data (idempotent reseed)
    db.query(Incident).delete()
    db.query(Resource).delete()
    db.query(User).delete()
    db.commit()

    # Users: 1 dispatcher, 1 citizen reporter, 8 responders
    dispatcher = User(
        email="dispatcher@resq.local",
        password_hash=hash_password("password"),
        role=UserRole.DISPATCHER,
        full_name="ResQ Dispatcher",
        phone="9999900001",
    )
    citizen = User(
        email="citizen@resq.local",
        password_hash=hash_password("password"),
        role=UserRole.CITIZEN,
        full_name="Demo Citizen",
        phone="9999900002",
    )
    db.add_all([dispatcher, citizen])
    db.flush()

    responders = []
    responder_names = [
        ("Ravi Kumar", "ravi@resq.local"), ("Sita Rao", "sita@resq.local"),
        ("Arun M", "arun@resq.local"), ("Kavitha S", "kavitha@resq.local"),
        ("John D", "john@resq.local"), ("Meena P", "meena@resq.local"),
        ("Vijay K", "vijay@resq.local"), ("Anita B", "anita@resq.local"),
    ]
    skills_pool = ["medical", "first_aid", "firefighting", "rescue", "boat", "engineering", "utility"]
    for i, (name, email) in enumerate(responder_names):
        u = User(
            email=email,
            password_hash=hash_password("password"),
            role=UserRole.RESPONDER,
            full_name=name,
            phone=f"9999900{i:03d}",
        )
        db.add(u)
        db.flush()
        from app.models import Responder
        r = Responder(
            user_id=u.id,
            skills=[skills_pool[i % len(skills_pool)], skills_pool[(i + 1) % len(skills_pool)]],
            availability="available",
            capacity=1,
        )
        db.add(r)
        responders.append(u)
    db.flush()

    # Incidents
    for i, inc in enumerate(INCIDENTS):
        reporter = citizen if i % 2 == 0 else dispatcher
        inc_obj = Incident(
            title=inc["title"],
            description=inc["description"],
            category=inc["category"],
            severity=inc["severity"],
            status=inc["status"],
            verification_status="verified" if inc["status"] in ("VERIFIED", "ASSIGNED", "IN_PROGRESS", "RESOLVED", "CLOSED") else "unverified",
            source=inc["source"],
            latitude=inc["lat"],
            longitude=inc["lon"],
            location=from_shape(Point(inc["lon"], inc["lat"]), srid=4326),
            address=inc["address"],
            reporter_id=reporter.id,
        )
        db.add(inc_obj)
    db.flush()

    # Resources
    resources = [
        ("Ambulance Unit 1", "ambulance", 12.9690, 77.7500, "available", 2),
        ("Fire Engine 2", "fire_truck", 12.9350, 77.6250, "available", 4),
        ("Medical Team A", "medical_team", 12.9750, 77.6050, "available", 5),
        ("Rescue Boat 1", "rescue_boat", 12.9780, 77.6400, "available", 3),
        ("Shelter Hall B", "shelter", 12.9250, 77.5850, "available", 50),
        ("Water Tanker 3", "water_supply", 12.9000, 77.5500, "available", 10),
        ("Food Supply Depot", "food_supply", 12.9400, 77.5750, "available", 100),
        ("Equipment Trailer", "equipment", 12.8450, 77.6650, "available", 6),
        ("Ambulance Unit 2", "ambulance", 12.9900, 77.6600, "busy", 2),
        ("Mobile Clinic", "medical_team", 12.6900, 77.7100, "available", 4),
    ]
    for name, rtype, lat, lon, status, cap in resources:
        r = Resource(
            name=name,
            type=rtype,
            address="Bengaluru (synthetic)",
            status=status,
            capacity=cap,
            location=from_shape(Point(lon, lat), srid=4326),
        )
        db.add(r)
    db.flush()

    db.commit()
    print(f"Seeded: {len(INCIDENTS)} incidents, {len(resources)} resources, {len(responders)} responders, 2 users.")
    print("All data is SYNTHETIC demonstration data around Bengaluru.")


def main() -> None:
    _refuse_production()
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()


def _refuse_production() -> None:
    if settings.app_env.strip().lower() in {"prod", "production"}:
        raise RuntimeError("The synthetic seed script is disabled in production")


if __name__ == "__main__":
    main()
