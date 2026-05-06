from django import forms
from django.contrib.auth.models import User, Group
from .models import Hostel

class HostelForm(forms.ModelForm):
    warden = forms.ModelChoiceField(
        queryset=User.objects.none(),
        required=False,
        empty_label="— No Warden Assigned —",
        widget=forms.Select(attrs={
            'class': 'w-full h-12 rounded-full border border-outline-variant bg-surface-container-lowest px-4 text-body-md focus:outline-none focus:ring-2 focus:ring-primary transition-all'
        })
    )

    class Meta:
        model = Hostel
        fields = ['name', 'location', 'description', 'warden']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full h-12 rounded-full border border-outline-variant bg-surface-container-lowest px-4 text-body-md focus:outline-none focus:ring-2 focus:ring-primary transition-all',
                'placeholder': 'e.g. North Wing'
            }),
            'location': forms.TextInput(attrs={
                'class': 'w-full h-12 rounded-full border border-outline-variant bg-surface-container-lowest px-4 text-body-md focus:outline-none focus:ring-2 focus:ring-primary transition-all',
                'placeholder': 'e.g. Block A, Main Campus'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full rounded-2xl border border-outline-variant bg-surface-container-lowest px-4 py-3 text-body-md focus:outline-none focus:ring-2 focus:ring-primary transition-all resize-none',
                'rows': 3,
                'placeholder': 'Optional: describe the hostel facilities, rules, etc.'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        warden_group = Group.objects.filter(name='Warden').first()
        if warden_group:
            self.fields['warden'].queryset = warden_group.user_set.all()
        else:
            self.fields['warden'].queryset = User.objects.none()
        self.fields['warden'].widget.attrs.update({
            'class': 'w-full h-12 rounded-full border border-outline-variant bg-surface-container-lowest px-4 text-body-md focus:outline-none focus:ring-2 focus:ring-primary transition-all'
        })
