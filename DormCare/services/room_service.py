from apps.rooms.models import Room
from apps.accounts.models import StudentProfile

class RoomAllocationError(Exception):
    pass

def allocate_room(student_profile, room):
    """
    Allocate a student to a room if vacancy > 0.
    """
    if student_profile.room == room:
        return True
        
    if room.get_vacancy() <= 0:
        raise RoomAllocationError("Room has no vacancy.")
        
    if student_profile.hostel != room.hostel:
        raise RoomAllocationError("Student is not assigned to this hostel.")

    student_profile.room = room
    student_profile.save()
    return True

def deallocate_room(student_profile):
    student_profile.room = None
    student_profile.save()
    return True
