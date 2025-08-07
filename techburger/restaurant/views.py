from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.views.generic import CreateView
from .forms import ManagerSignUpForm, CustomerSignUpForm, IngredientForm, BurgerForm, RecipeItemFormSet
from .models import CustomUser, Ingredient, Burger, RecipeItem, Order, OrderItem, Notification
from django.db import transaction
from django.contrib import messages

def home(request):
    if request.user.is_authenticated: return redirect('dashboard')
    return render(request, 'restaurant/home.html')
class ManagerSignUpView(CreateView):
    model = CustomUser; form_class = ManagerSignUpForm; template_name = 'restaurant/signup.html'
    def form_valid(self, form): user = form.save(); login(self.request, user); return redirect('dashboard')
class CustomerSignUpView(CreateView):
    model = CustomUser; form_class = CustomerSignUpForm; template_name = 'restaurant/customer_signup.html'
    def form_valid(self, form): user = form.save(); login(self.request, user); return redirect('burger_menu')
@login_required
def dashboard(request):
    if request.user.user_type == 'manager':
        notifications = Notification.objects.filter(is_read=False)
        return render(request, 'restaurant/manager_dashboard.html', {'notifications': notifications})
    else: return render(request, 'restaurant/customer_dashboard.html')
@login_required
def ingredient_list(request):
    if request.user.user_type != 'manager': return redirect('dashboard')
    ingredients = Ingredient.objects.all()
    return render(request, 'restaurant/ingredient_list.html', {'ingredients': ingredients})
@login_required
def ingredient_create(request):
    if request.user.user_type != 'manager': return redirect('dashboard')
    if request.method == 'POST':
        form = IngredientForm(request.POST)
        if form.is_valid(): form.save(); return redirect('ingredient_list')
    else: form = IngredientForm()
    return render(request, 'restaurant/ingredient_form.html', {'form': form, 'action': 'Add'})
@login_required
def ingredient_update(request, pk):
    if request.user.user_type != 'manager': return redirect('dashboard')
    ingredient = get_object_or_404(Ingredient, pk=pk)
    if request.method == 'POST':
        form = IngredientForm(request.POST, instance=ingredient)
        if form.is_valid(): form.save(); return redirect('ingredient_list')
    else: form = IngredientForm(instance=ingredient)
    return render(request, 'restaurant/ingredient_form.html', {'form': form, 'action': 'Update'})
@login_required
def ingredient_delete(request, pk):
    if request.user.user_type != 'manager': return redirect('dashboard')
    ingredient = get_object_or_404(Ingredient, pk=pk)
    if request.method == 'POST': ingredient.delete(); return redirect('ingredient_list')
    return render(request, 'restaurant/ingredient_confirm_delete.html', {'ingredient': ingredient})
@login_required
def burger_list(request):
    if request.user.user_type != 'manager': return redirect('dashboard')
    burgers = Burger.objects.all()
    return render(request, 'restaurant/burger_list.html', {'burgers': burgers})
@login_required
def burger_create(request):
    if request.user.user_type != 'manager': return redirect('dashboard')
    if request.method == 'POST':
        form = BurgerForm(request.POST, request.FILES); formset = RecipeItemFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            with transaction.atomic(): burger = form.save(); formset.instance = burger; formset.save()
            return redirect('burger_list')
    else: form = BurgerForm(); formset = RecipeItemFormSet()
    return render(request, 'restaurant/burger_form.html', {'form': form, 'formset': formset, 'action': 'Create'})
@login_required
def burger_update(request, pk):
    if request.user.user_type != 'manager': return redirect('dashboard')
    burger = get_object_or_404(Burger, pk=pk)
    if request.method == 'POST':
        form = BurgerForm(request.POST, request.FILES, instance=burger); formset = RecipeItemFormSet(request.POST, instance=burger)
        if form.is_valid() and formset.is_valid():
            with transaction.atomic(): form.save(); formset.save()
            return redirect('burger_list')
    else: form = BurgerForm(instance=burger); formset = RecipeItemFormSet(instance=burger)
    return render(request, 'restaurant/burger_form.html', {'form': form, 'formset': formset, 'action': 'Update'})
@login_required
def burger_delete(request, pk):
    if request.user.user_type != 'manager': return redirect('dashboard')
    burger = get_object_or_404(Burger, pk=pk)
    if request.method == 'POST': burger.delete(); return redirect('burger_list')
    return render(request, 'restaurant/burger_confirm_delete.html', {'burger': burger})
def burger_menu(request):
    all_burgers = Burger.objects.all()
    burgers_with_stock = [{'burger': b, 'stock': b.get_makeable_quantity()} for b in all_burgers if b.get_makeable_quantity() > 0]
    return render(request, 'restaurant/burger_menu.html', {'burgers_with_stock': burgers_with_stock})
def add_to_cart(request, pk):
    burger = get_object_or_404(Burger, pk=pk)
    cart = request.session.get('cart', {}); burger_id = str(burger.id)
    quantity_to_add = int(request.POST.get('quantity', 1))
    makeable_quantity = burger.get_makeable_quantity(); current_in_cart = cart.get(burger_id, 0)
    if (current_in_cart + quantity_to_add) > makeable_quantity:
        messages.error(request, f"Sorry, we can only make {makeable_quantity} more of '{burger.name}'.")
        return redirect('burger_menu')
    cart[burger_id] = current_in_cart + quantity_to_add
    request.session['cart'] = cart
    return redirect('view_cart')
def view_cart(request):
    cart = request.session.get('cart', {}); cart_items = []; total_price = 0
    for burger_id, quantity in cart.items():
        burger = get_object_or_404(Burger, id=int(burger_id))
        item_total = burger.price * quantity
        cart_items.append({'burger': burger, 'quantity': quantity, 'item_total': item_total})
        total_price += item_total
    return render(request, 'restaurant/view_cart.html', {'cart_items': cart_items, 'total_price': total_price})

# --- ADD THIS NEW VIEW ---
def remove_from_cart(request, pk):
    cart = request.session.get('cart', {})
    burger_id = str(pk)
    if burger_id in cart:
        del cart[burger_id]
        request.session['cart'] = cart
        messages.success(request, "Item removed from your cart.")
    return redirect('view_cart')

@login_required
def checkout(request):
    cart = request.session.get('cart', {})
    if not cart: return redirect('burger_menu')
    with transaction.atomic():
        total_price = 0; order_items_to_create = []
        for burger_id, quantity in cart.items():
            burger = get_object_or_404(Burger, id=int(burger_id))
            if quantity > burger.get_makeable_quantity():
                messages.error(request, f"Sorry, stock for '{burger.name}' changed. Please adjust your cart.")
                return redirect('view_cart')
            total_price += burger.price * quantity
            order_items_to_create.append(OrderItem(burger=burger, quantity=quantity))
        order = Order.objects.create(customer=request.user, total_price=total_price)
        for item in order_items_to_create:
            item.order = order; item.save()
            for recipe_item in item.burger.recipeitem_set.all():
                ingredient = recipe_item.ingredient
                ingredient.stock -= recipe_item.quantity * item.quantity
                ingredient.save()
        burgers_in_order = Burger.objects.filter(id__in=cart.keys())
        for b in burgers_in_order:
            if b.get_makeable_quantity() < b.low_stock_threshold:
                Notification.objects.create(message=f"Low stock warning for {b.name}! Only {b.get_makeable_quantity()} can be made.")
    del request.session['cart']
    return render(request, 'restaurant/order_confirmation.html', {'order': order})
