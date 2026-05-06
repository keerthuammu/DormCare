from apps.accounts.models import StudentProfile
from django.contrib.auth.models import Group

def register_student(user, phone, department, year):
    student_group, _ = Group.objects.get_or_create(name='Student')
    user.groups.add(student_group)
    
    profile = StudentProfile.objects.create(
        user=user,
        phone=phone,
        department=department,
        year=year,
        approved=False
    )
    return profile

def approve_student(student_profile, hostel=None):
    student_profile.approved = True
    if hostel:
        student_profile.hostel = hostel
    student_profile.save()
    return student_profile
