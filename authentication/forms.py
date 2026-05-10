from django import forms

from .models import Profile




class LoginForm(forms.Form):

    username = forms.CharField(widget=forms.EmailInput(attrs={'placeholder':'enter email','required':'required','class':'form-control'}))

    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder':'enter password','required':'required','class':'form-control'}))


    def clean(self):
        
        cleaned_data = super().clean()

        domain_list = [
            "gmail.com",
            "yahoo.com",
            "outlook.com",
            "hotmail.com",
            "icloud.com",
            "zoho.com",
            "mailinator.com"
        ]

        username = cleaned_data.get('username')

        if not username:
            return cleaned_data

        username = username.strip()

        if '@' not in username:
            cleaned_data['username'] = username
            return cleaned_data

        _, domain = username.split('@', 1)

        if domain not in domain_list:

            self.add_error('username','inavlid email domain')

            return cleaned_data

        user = Profile.objects.filter(email__iexact=username).first()

        if user:
            cleaned_data['username'] = user.username
        else:
            cleaned_data['username'] = username
        
        return cleaned_data
    
class RegisterForm(forms.ModelForm):

    class Meta :

        model = Profile

        fields =['first_name','email']

        widgets={

            'first_name':forms.TextInput(attrs={'class':'form-control','required':'required','placeholder':'Enter Name'}),

            'email':forms.EmailInput(attrs={'class':'form-control','required':'required','placeholder':'Enter Your Email'})
        }
    def clean(self):
        
        domain_list = [
            "gmail.com",
            "yahoo.com",
            "outlook.com",
            "hotmail.com",
            "icloud.com",
            "zoho.com",
            "mailinator.com"
        ]

        email = super().clean().get('email')


        _,domain =email.split('@')

        if domain not in domain_list:

            self.add_error('email','inavlid email domain')
        
        if Profile.objects.filter(email=email).exists():

            self.add_error('email','this email already registered')
        
        return super().clean()
    

class OTPForm(forms.Form):

    otp = forms.CharField(max_length=4,widget=forms.TextInput(attrs={'placeholder':'enter otp','required':'required','class':'form-control'}))



    def clean(self):
        

        otp = super().clean().get('otp')

        if len(otp) < 4:
            
            self.add_error('otp','otp must be 4 digit')
        
        return super().clean()
    
class SetPasswordForm(forms.Form):

    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder':'enter password','required':'required','class':'form-control'}))

    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder':'enter confirm password','required':'required','class':'form-control'}))


    def clean(self):


        password = super().clean().get('password')

        confirm_password = super().clean().get('confirm_password')



        if password != confirm_password:

            self.add_error('confirm_password','password mismatch')
        
        return super().clean()

class ForgotPasswordForm(forms.Form):

    email = forms.EmailField(
        widget=forms.EmailInput(
            attrs={
                'class': 'form-control rounded-3',
                'placeholder': 'Enter your email'
            }
        )
    )

    def clean(self):

        cleaned_data = super().clean()

        email = cleaned_data.get('email')

        if not email:
            return cleaned_data

        domain_list = [
            "gmail.com",
            "yahoo.com",
            "outlook.com",
            "hotmail.com",
            "icloud.com",
            "zoho.com",
            "mailinator.com"
        ]

        _, domain = email.split('@')

        if domain not in domain_list:
            self.add_error('email', 'Invalid email domain')

        if not Profile.objects.filter(email=email).exists():
            self.add_error('email', 'Unregistered email address')

        return cleaned_data
