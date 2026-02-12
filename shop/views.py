from django.shortcuts import render, get_object_or_404, redirect
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import CustomUserCreationForm
from django.contrib import messages
from .models import Category, Product, Order, OrderItem, Banner


def home(request):
    # 1. Fetch data from Models
    banner_data = Banner.objects.first() 
    categories = Category.objects.all()
    
    # 2. Get cart count from session
    cart = request.session.get('cart', {})
    cart_items_count = sum(cart.values())

    # 3. Pass EVERYTHING in one context dictionary
    context = {
        'banner': banner_data,
        'categories': categories,
        'cart_items_count': cart_items_count
    }
    
    return render(request, 'home.html', context)


@login_required(login_url='/accounts/login/')
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = request.session.get('cart', {})  # {product_id: quantity}

    if str(product.id) in cart:
        cart[str(product.id)] += 1
    else:
        cart[str(product.id)] = 1

    request.session['cart'] = cart  # save back to session
    request.session.modified = True  # important

    return redirect(request.META.get('HTTP_REFERER', '/'))

def get_cart_items_count(request):
    cart = request.session.get('cart', {})  # cart is a dict {product_id: quantity}
    return sum(cart.values())


def product_list(request, category_id=None):
    cart_items_count = get_cart_items_count(request)
    
    if category_id:
        # Show products for a specific category
        category = get_object_or_404(Category, id=category_id)
        products = Product.objects.filter(category=category)
        title = f"Products in {category.name}"
    else:
        # Show ALL products
        products = Product.objects.all()
        category = None
        title = "All Products"

    return render(request, 'product_list.html', {
        'category': category,
        'products': products,
        'cart_items_count': cart_items_count,
        'title': title # Use this in your template <h2>
    })

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart_items_count = get_cart_items_count(request)
    return render(request, 'product_detail.html', {
        'product': product,
        'cart_items_count': cart_items_count
    })

def cart_view(request):
    cart = request.session.get('cart', {})
    products = []
    total = 0

    for product_id, qty in cart.items():
        product = get_object_or_404(Product, id=product_id)
        subtotal = product.price * qty
        total += subtotal
        products.append({
            'id': product.id,
            'name': product.name,
            'image': product.image,
            'quantity': qty,
            'subtotal': subtotal
        })

    cart_items_count = sum(cart.values())

    return render(request, 'cart.html', {
        'products': products,
        'total': total,
        'cart_items_count': cart_items_count
    })



def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        cart[str(product_id)] += 1
    else:
        cart[str(product_id)] = 1

    request.session['cart'] = cart
    return redirect('cart_view')


def cart_view(request):
    cart = request.session.get('cart', {})
    products = []
    total = 0

    for product_id, quantity in cart.items():
        product = Product.objects.get(id=product_id)
        product.quantity = quantity
        product.subtotal = product.price * quantity
        total += product.subtotal
        products.append(product)

    return render(request, 'cart.html', {
        'products': products,
        'total': total
    })


def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        del cart[str(product_id)]

    request.session['cart'] = cart
    return redirect('cart_view')

    return render(request, 'home.html', {
    'categories': categories,
    'cart_items_count': sum(request.session.get('cart', {}).values())
})


def increment_cart(request, product_id):
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        cart[str(product_id)] += 1

    request.session['cart'] = cart
    return redirect('cart_view')


def decrement_cart(request, product_id):
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        cart[str(product_id)] -= 1

        if cart[str(product_id)] <= 0:
            del cart[str(product_id)]

    request.session['cart'] = cart
    return redirect('cart_view')

    

def register(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = CustomUserCreationForm()

    return render(request, 'register.html', {'form': form})


@login_required(login_url='/accounts/login/')
def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('cart_view')

    total = 0
    products = []
    for product_id, quantity in cart.items():
        product = Product.objects.get(id=product_id)
        subtotal = product.price * quantity
        total += subtotal
        products.append({'product': product, 'quantity': quantity, 'subtotal': subtotal})

    if request.method == "POST":
        # Capture form data
        full_name = request.POST.get('full_name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        city = request.POST.get('city')
        pincode = request.POST.get('pincode')
        payment_method = request.POST.get('payment_method')

        # Create the Order object
        order = Order.objects.create(
            user=request.user,  # CRITICAL: This links the order to the logged-in user
            full_name=full_name,
            phone=phone,
            address=address,
            city=city,
            pincode=pincode,
            total_amount=total,
            payment_method=payment_method,
            delivery_notes=request.POST.get('delivery_notes'), # Get this from the form
        )

        # Create OrderItems for each product in the cart
        for item in products:
                OrderItem.objects.create(
                order=order,
                product=item['product'],
                price=item['product'].price,
                quantity=item['quantity']
            )

        # Clear the cart after successful order
        request.session['cart'] = {}
        messages.success(request, "🎉 Order placed successfully!")
        return redirect('my_orders')

    return render(request, 'checkout.html', {'products': products, 'total': total})



def search_products(request):
    query = request.GET.get('q')
    results = []
    if query:
        # Filters products if the name or description contains the search term
        results = Product.objects.filter(name__icontains=query) | \
                  Product.objects.filter(description__icontains=query)
    
    cart_items_count = get_cart_items_count(request)
    
    return render(request, 'product_list.html', {
        'products': results,
        'query': query,
        'cart_items_count': cart_items_count,
        'title': f"Search results for '{query}'" if query else "Search"
    })

@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'my_orders.html', {'orders': orders})

@login_required
def track_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'track_order.html', {'order': order})


@login_required
def track_order(request, order_id):
    # We use get_object_or_404 for security so users can't see other people's orders
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'track_order.html', {'order': order})


@login_required
def delete_order(request, order_id):
    # Only allow deleting if the order belongs to the user and is still Pending
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    if order.status == 'Pending':
        order.delete()
        messages.success(request, f"Order #{order_id} has been cancelled.")
    else:
        messages.error(request, "This order cannot be cancelled as it is already being processed.")
        
    return redirect('my_orders')