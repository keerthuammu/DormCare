from django import forms
from .models import Room

class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = ['room_number', 'floor', 'capacity']
        widgets = {
            'room_number': forms.TextInput(attrs={
                'class': 'w-full h-11 rounded-full border border-outline-variant bg-surface-container-lowest px-4 text-sm focus:outline-none focus:ring-2 focus:ring-primary',
                'placeholder': 'e.g. 204'
            }),
            'floor': forms.NumberInput(attrs={
                'class': 'w-full h-11 rounded-full border border-outline-variant bg-surface-container-lowest px-4 text-sm focus:outline-none focus:ring-2 focus:ring-primary',
                'placeholder': 'e.g. 2',
                'min': '0'
            }),
            'capacity': forms.Select(choices=[
                (1, '1 Bed (Single)'),
                (2, '2 Beds (Double)'),
                (3, '3 Beds (Triple)'),
                (4, '4 Beds (Quad)'),
            ], attrs={
                'class': 'w-full h-11 rounded-full border border-outline-variant bg-surface-container-lowest px-4 text-sm focus:outline-none focus:ring-2 focus:ring-primary'
            })
        }
