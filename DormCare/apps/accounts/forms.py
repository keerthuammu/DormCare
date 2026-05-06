from django import forms
from apps.hostels.models import Hostel

class StudentRegistrationForm(forms.Form):
    first_name = forms.CharField(max_length=150, label='First Name')
    last_name = forms.CharField(max_length=150, label='Last Name')
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput, label='Confirm Password')
    phone = forms.CharField(max_length=20, required=False)
    department = forms.CharField(max_length=100)
    year = forms.IntegerField(min_value=1, max_value=6)

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match")
        return cleaned_data

class WardenAddStudentForm(forms.Form):
    username = forms.CharField(max_length=150)
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
    phone = forms.CharField(max_length=20, required=False)
    department = forms.CharField(max_length=100)
    year = forms.IntegerField(min_value=1, max_value=6)

class WardenEditStudentForm(forms.Form):
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    email = forms.EmailField()
    phone = forms.CharField(max_length=20, required=False)
    department = forms.CharField(max_length=100)
    year = forms.IntegerField(min_value=1, max_value=6)
