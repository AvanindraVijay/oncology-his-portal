from django import forms

from .models import ChemoChartMaster
from master.models import ChemoLoadProtocol


class ChemoChartMasterForm(forms.ModelForm):
    protocol_tumour = forms.CharField(
        required=False,
        widget=forms.Select(
            attrs={
                'class': 'form-select',
                'id': 'protocol_tumour',
                'onchange': 'filterProtocols()',
            }
        ),
    )
    protocol_name = forms.ModelChoiceField(
        queryset=ChemoLoadProtocol.objects.none(),
        required=False,
        widget=forms.Select(
            attrs={
                'class': 'form-select',
                'id': 'protocol_select',
            }
        ),
    )
    administration_date = forms.DateField(
        required=False,
        input_formats=['%d/%m/%Y', '%Y-%m-%d'],
        widget=forms.TextInput(attrs={'placeholder': 'DD/MM/YYYY'}),
    )

    last_cycle_date = forms.DateField(
        required=False,
        input_formats=['%d/%m/%Y', '%Y-%m-%d'],
        widget=forms.TextInput(attrs={'placeholder': 'DD/MM/YYYY'}),
    )

    class Meta:
        model = ChemoChartMaster
        fields = [
            'protocol_tumour',
            'protocol_name',
            'weight',
            'bsa',
            'cycle_number',
            'administration_date',
            'treating_physician',
            'ward',
            'allergies',
            'last_cycle_date',
            'pre_hydration',
            'post_hydration',
            'antiemetic_protocol',
            'gcsf',
            'monitoring',
            'additional_nursing',
            'emergency_contact',
            'oncall_oncologist',
            'pharmacy_contact',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['protocol_name'].queryset = ChemoLoadProtocol.objects.all()
