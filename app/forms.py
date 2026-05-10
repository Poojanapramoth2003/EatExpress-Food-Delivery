
from django import forms

from .models import Food

class FoodForm(forms.ModelForm):
    class Meta:
        model = Food
        fields = [
            'name',
            'description',
            'photo',
            'category',
            'is_available',
            'price',
            'active_status',
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Food Name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Description',
                'rows': 3
            }),
            'photo': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),
            'category': forms.Select(attrs={
                'class': 'form-select w-100'
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Price'
            }),
            'active_status': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'is_available': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }

    def clean(self):
        
        validated_data = super().clean()
        
        price = validated_data.get('price')
        
        if price is not None and price < 0:
            self.add_error('price', 'price must not be negative')

        return validated_data  



