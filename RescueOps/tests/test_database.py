from database.database import DatabaseManager
from services.allocation_service import AllocationService
from services.emergency_service import EmergencyService
from services.resource_service import ResourceService


def test_database_crud_and_double_booking_prevention(tmp_path):
    db_file = str(tmp_path / "test_rescueops.db")
    db = DatabaseManager(db_path=db_file)

    em_svc = EmergencyService(db)
    res_svc = ResourceService(db)
    alloc_svc = AllocationService(db)

    # Create two emergency requests
    ok1, _ = em_svc.create_request("REQ-9001", "Medical", "Metro Tech Park", "Critical", "Test cardiac event")
    ok2, _ = em_svc.create_request("REQ-9002", "Fire", "Harbor District", "High", "Test warehouse smoke")
    assert ok1 is True
    assert ok2 is True

    # Prevent duplicate request ID
    dup_ok, _ = em_svc.create_request("REQ-9001", "Medical", "Metro Tech Park", "Low", "Duplicate ID test")
    assert dup_ok is False

    # Add a new available team
    team_ok, _ = res_svc.add_team("TEAM-T1", "Test Unit", "Medical team", "Silverpine Hospital")
    assert team_ok is True

    # Assign TEAM-T1 to REQ-9001
    assign_ok, _ = alloc_svc.assign_team_to_request("REQ-9001", "TEAM-T1")
    assert assign_ok is True

    # Attempt double-booking TEAM-T1 onto REQ-9002 -> MUST FAIL
    double_book_ok, msg = alloc_svc.assign_team_to_request("REQ-9002", "TEAM-T1")
    assert double_book_ok is False
    assert "Double-booking prevented" in msg

    # Complete REQ-9001 -> TEAM-T1 becomes Available again
    comp_ok, _ = alloc_svc.complete_assignment("REQ-9001")
    assert comp_ok is True
    assert res_svc.get_team_by_id("TEAM-T1")["availability"] == "Available"

    # Persistence check: re-open DatabaseManager on same file
    db2 = DatabaseManager(db_path=db_file)
    em_svc2 = EmergencyService(db2)
    req = em_svc2.get_request_by_id("REQ-9001")
    assert req is not None
    assert req["status"] == "Completed"
