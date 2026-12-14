from django import forms
from core_from.models import PatientCoreForm


class PatientCoreFormForm(forms.ModelForm):
    """
    CONSOLIDATED FORM - All fields in one form class
    """
    class Meta:
        model = PatientCoreForm
        exclude = ['patient', 'is_complete', 'approval_status', 'approved_by', 'approval_date', 'rejection_reason', 'created_at', 'updated_at']
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Make all fields optional (validation happens in views.py)
        for field in self.fields.values():
            field.required = False
            if not isinstance(field.widget, (forms.CheckboxInput, forms.RadioSelect, forms.CheckboxSelectMultiple)):
                field.widget.attrs['class'] = 'form-control'
        
        # Date fields
        date_fields = [
            'date_reg', 'date_of_first_diagnosis', 'dob', 'date_of_diagnosis',
            'date_of_death', 'date_of_completion_of_this_form'
        ]
        for field_name in date_fields:
            if field_name in self.fields:
                self.fields[field_name].widget = forms.DateInput(
                    attrs={'type': 'date', 'class': 'form-control'}
                )