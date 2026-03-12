from django import forms
from .models import Pet, FinderReport

class PetForm(forms.ModelForm):
    class Meta:
        model = Pet
        exclude = ['owner', 'public_id', 'qr_code', 'is_lost']
        widgets = {
            'medical_notes': forms.Textarea(attrs={'rows': 3}),
            'address_optional': forms.Textarea(attrs={'rows': 2}),
        }

class FinderReportForm(forms.ModelForm):
    class Meta:
        model = FinderReport
        fields = ['finder_name', 'finder_contact', 'message', 'location_text']