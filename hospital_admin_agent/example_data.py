from db.database import (
    init_db,
    upsert_patient,
    set_room_status,
    schedule_ot,
    create_task
)

print("Initializing database...")
init_db()

print("Inserting sample rooms...")
set_room_status("101", "occupied")
set_room_status("102", "available")
set_room_status("103", "cleaning")

print("Inserting sample patients...")
upsert_patient("P001", "Alice", "Fever")
upsert_patient("P002", "Bob", "Surgery Required")

print("Scheduling some OTs...")
schedule_ot("OT1", "P001", "Appendix surgery scheduled")
schedule_ot("OT2", "P002", "Knee replacement scheduled")


print("Inserting sample tasks...")
create_task("checkup", "pending", "P001", "General checkup")
create_task("surgery", "scheduled", "P002", "Appendix removal")

print("Sample data inserted successfully!")
