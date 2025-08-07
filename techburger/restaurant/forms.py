from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, Ingredient, Burger, RecipeItem

class CustomerSignUpForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('username', 'first_name', 'last_name', 'email')
    def save(self, commit=True):
        user = super().save(commit=False); user.user_type = 'customer'
        if commit: user.save()
        return user

class ManagerSignUpForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('username', 'first_name', 'last_name', 'email')
    def save(self, commit=True):
        user = super().save(commit=False); user.user_type = 'manager'
        if commit: user.save()
        return user

class IngredientForm(forms.ModelForm):
    class Meta: model = Ingredient; fields = ['name', 'stock', 'unit']

class BurgerForm(forms.ModelForm):
    class Meta: model = Burger; fields = ['name', 'price', 'description', 'image', 'low_stock_threshold']

RecipeItemFormSet = forms.inlineformset_factory(Burger, RecipeItem, fields=('ingredient', 'quantity'), extra=1, can_delete=True)
