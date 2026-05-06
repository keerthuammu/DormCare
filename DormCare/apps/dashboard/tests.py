from django.test import TestCase
from django.contrib.auth.models import User, Group
from apps.hostels.models import Hostel
from apps.rooms.models import Room
from apps.accounts.models import StudentProfile
from apps.complaints.models import Complaint
from services.student_service import register_student
from services.room_service import allocate_room, RoomAllocationError
from services.complaint_service import create_complaint, update_complaint_status

class CoreWorkflowTests(TestCase):
    def setUp(self):
        # Create roles
        self.warden_group, _ = Group.objects.get_or_create(name='Warden')
        self.student_group, _ = Group.objects.get_or_create(name='Student')
        
        # Create Admin
        self.admin = User.objects.create_superuser('admin', 'admin@example.com', 'pass')
        
        # Create Warden & assign to Hostel
        self.warden = User.objects.create_user('warden1', 'warden@example.com', 'pass')
        self.warden.groups.add(self.warden_group)
        self.hostel = Hostel.objects.create(name='Test Hostel', location='Campus', warden=self.warden)
        
        # Create Room
        self.room = Room.objects.create(hostel=self.hostel, room_number='101', floor=1, capacity=1)

    def test_student_registration(self):
        user = User.objects.create_user('student1', 'student@example.com', 'pass')
        profile = register_student(user, '1234567890', 'CS', 1)
        self.assertFalse(profile.approved)
        self.assertTrue(user.groups.filter(name='Student').exists())
        
    def test_room_allocation(self):
        user = User.objects.create_user('student1', 'student@example.com', 'pass')
        profile = register_student(user, '1234567890', 'CS', 1)
        profile.hostel = self.hostel
        profile.save()
        
        # Allocate success
        allocate_room(profile, self.room)
        self.assertEqual(profile.room, self.room)
        self.assertEqual(self.room.get_vacancy(), 0)
        
        # Allocate failure (no vacancy)
        user2 = User.objects.create_user('student2', 'student2@example.com', 'pass')
        profile2 = register_student(user2, '0987654321', 'CS', 1)
        profile2.hostel = self.hostel
        profile2.save()
        
        with self.assertRaises(RoomAllocationError):
            allocate_room(profile2, self.room)
            
    def test_complaint_creation_and_resolution(self):
        user = User.objects.create_user('student1', 'student@example.com', 'pass')
        profile = register_student(user, '1234567890', 'CS', 1)
        profile.hostel = self.hostel
        profile.save()
        
        complaint = create_complaint(profile, 'Leaky Tap', 'Water', 'Low', 'Tap is leaking')
        self.assertEqual(complaint.status, 'Pending')
        self.assertEqual(complaint.hostel.warden, self.warden)
        
        # Warden resolves
        update_complaint_status(complaint, 'Resolved', self.warden)
        self.assertEqual(complaint.status, 'Resolved')
        
    def test_warden_assignment(self):
        self.assertEqual(self.hostel.warden, self.warden)
