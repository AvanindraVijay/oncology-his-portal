from django import forms
from .models import ICDOTopography, ICDOMorphology, ChemoLoadProtocol

class BootstrapFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = 'form-check-input'
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control form-control-sm'

class ICDOTopographyForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ICDOTopography
        fields = '__all__'

class ICDOMorphologyForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ICDOMorphology
        exclude = ['icd10_code']

class ChemoLoadProtocolForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ChemoLoadProtocol
        fields = '__all__'
        labels = {
            'label': 'Protocol Label',
            'tumour_label': 'Tumour Label',
        }
