from apps.complaints.models import Complaint

def create_complaint(student_profile, title, category, priority, description):
    """
    Creates a complaint and auto-routes to the assigned hostel's warden.
    """
    if not student_profile.hostel:
        raise ValueError("Student is not assigned to a hostel.")

    complaint = Complaint.objects.create(
        student=student_profile,
        hostel=student_profile.hostel,
        title=title,
        category=category,
        priority=priority,
        description=description,
        status='Pending'
    )
    return complaint

def update_complaint_status(complaint, new_status, warden_user=None):
    """
    Updates the status of a complaint. Optionally verifies the warden.
    """
    if warden_user:
        # Check if the warden manages the complaint's hostel
        if complaint.hostel.warden != warden_user:
            raise PermissionError("Warden is not assigned to this hostel.")
            
    complaint.status = new_status
    complaint.save()
    return complaint
