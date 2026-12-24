import uuid
import razorpay
from django.conf import settings
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import ObjectDoesNotExist
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.template import loader
from django.views.decorators.csrf import csrf_exempt

from .models import (
    Product,
    NewsletterSubscriber,
    CartItem,
    Cart,
    ContactMessage,
    Register,
    Order,
    OrderItem,
)


def index(request):
    products = Product.objects.all()
    new_products = Product.objects.filter(is_new=True)
    sale_products = Product.objects.filter(is_sale=True)[:4]

    return render(
        request,
        'index.html',
        {
            'products': products,
            'new_products': new_products,
            'sale_products': sale_products,
        }
    )


@login_required(login_url='login')
def shop(request):
    query = request.GET.get('q')
    if query:
        products = Product.objects.filter(title__icontains=query)
    else:
        products = Product.objects.all()
    return render(request, 'shop.html', {'products': products})


@login_required(login_url='login')
def categories(request):
    template = loader.get_template('categories.html')
    return HttpResponse(template.render({}, request))


def newarrivals(request):
    template = loader.get_template('newarrivals.html')
    return HttpResponse(template.render({}, request))


def sale(request):
    template = loader.get_template('sale.html')
    return HttpResponse(template.render({}, request))


def about(request):
    template = loader.get_template('about.html')
    return HttpResponse(template.render({}, request))


def clothing(request):
    products = Product.objects.filter(category='Clothing')
    return render(request, 'clothing.html', {
        'products': products
    })


def accessories(request):
    products = Product.objects.filter(category='Accessories')
    return render(request, 'accessories.html', {
        'products': products
    })


def footwear(request):
    products = Product.objects.filter(category='Footwear')
    return render(request, 'footwear.html', {
        'products': products
    })


def bags(request):
    products = Product.objects.filter(category='Bags')
    return render(request, 'bags.html', {
        'products': products
    })


def jewellery(request):
    products = Product.objects.filter(category='Jewellery')
    return render(request, 'jewellery.html', {
        'products': products
    })


def watches(request):
    products = Product.objects.filter(category='Watches')
    return render(request, 'watches.html', {
        'products': products
    })


def subscribe_newsletter(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        if email:
            obj, created = NewsletterSubscriber.objects.get_or_create(email=email)
            if created:
                messages.success(request, "Successfully subscribed to our newsletter")
            else:
                messages.info(request, "You are already subscribed.")
        return redirect(request.META.get('HTTP_REFERER', '/'))
    return redirect('index')


def minimal_leather(request, id):
    product = get_object_or_404(Product, id=id)
    recommendations = Product.objects.filter(category=product.category).exclude(id=id)[:4]
    return render(request, 'minimal_leather.html', {
        'product': product,
        'recommendations': recommendations
    })


def _cart_id(request):
    if request.user.is_authenticated:
        return f"user_{request.user.id}"

    cart = request.session.session_key
    if not cart:
        request.session.create()
        cart = request.session.session_key
    return cart


@login_required(login_url='login')
def cart_view(request, total=0, quantity=0, cart_items=None):
    tax = 0
    grand_total = 0
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
        cart_items = CartItem.objects.filter(cart=cart, is_active=True)
        for cart_item in cart_items:
            total += (cart_item.product.price * cart_item.quantity)
            quantity += cart_item.quantity

        tax = round((8 * total) / 100, 2)
        grand_total = total + tax
    except ObjectDoesNotExist:
        pass

    context = {
        'cart_items': cart_items,
        'total': total,
        'quantity': quantity,
        'tax': tax,
        'grand_total': grand_total,
    }

    return render(request, 'cart.html', context)


@login_required(login_url='login')
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    cart, created = Cart.objects.get_or_create(cart_id=_cart_id(request))

    try:
        cart_item = CartItem.objects.get(product=product, cart=cart)
        cart_item.quantity += 1
        cart_item.save()
    except CartItem.DoesNotExist:
        CartItem.objects.create(
            product=product,
            quantity=1,
            cart=cart,
            is_active=True,
        )

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        cart_count = sum(
            item.quantity
            for item in CartItem.objects.filter(cart=cart, is_active=True)
        )
        return JsonResponse({'status': 'ok', 'cart_count': cart_count})

    return redirect(request.META.get('HTTP_REFERER', 'shop'))


@login_required(login_url='login')
def remove_cart(request, product_id):
    cart = get_object_or_404(Cart, cart_id=_cart_id(request))
    product = get_object_or_404(Product, id=product_id)
    cart_item = CartItem.objects.filter(product=product, cart=cart).first()

    if cart_item:
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            cart_item.delete()

    return redirect('cart')


@login_required(login_url='login')
def remove_cart_item(request, product_id):
    cart = Cart.objects.get(cart_id=_cart_id(request))
    product = get_object_or_404(Product, id=product_id)
    cart_item = CartItem.objects.get(product=product, cart=cart)
    cart_item.delete()
    return redirect('cart')


def contact(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        ContactMessage.objects.create(
            first_name=first_name,
            last_name=last_name,
            email=email,
            subject=subject,
            message=message,
        )

        return redirect('contact')

    return render(request, 'contact.html')


def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, "Password do not match")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken")
            return redirect('register')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered")
            return redirect('register')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
        )

        Register.objects.create(
            user=user,
            email=email,
            password=password,
        )

        messages.success(request, "Account created successfully please login")
        return redirect('login')
    return render(request, 'register.html')


def login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        old_session_key = request.session.session_key

        user = authenticate(request, username=username, password=password)
        if user is not None:
            user_cart_id = f"user_{user.id}"

            if old_session_key and old_session_key != user_cart_id:
                try:
                    guest_cart = Cart.objects.get(cart_id=old_session_key)
                    guest_items = CartItem.objects.filter(cart=guest_cart, is_active=True)

                    if guest_items.exists():
                        user_cart, _ = Cart.objects.get_or_create(cart_id=user_cart_id)
                        for item in guest_items:
                            existing_item = CartItem.objects.filter(
                                cart=user_cart,
                                product=item.product,
                                is_active=True
                            ).first()
                            if existing_item:
                                existing_item.quantity += item.quantity
                                existing_item.save()
                                item.delete()
                            else:
                                item.cart = user_cart
                                item.save()
                        guest_cart.delete()
                except Cart.DoesNotExist:
                    pass

            auth_login(request, user)
            next_url = request.POST.get('next') or request.GET.get('next')
            return redirect(next_url or 'index')
        else:
            messages.error(request, "Invalid username or password")
            return redirect('login')

    return render(request, 'login.html')


def logout(request):
    auth_logout(request)
    messages.info(request, "😢 You have been logged out.")
    return redirect('login')


@login_required(login_url='login')
def checkout(request):
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
        cart_items = CartItem.objects.filter(cart=cart, is_active=True)
    except Cart.DoesNotExist:
        cart_items = []

    if not cart_items:
        messages.warning(request, "Your cart is empty!")
        return redirect('shop')

    subtotal = sum(item.product.price * item.quantity for item in cart_items)
    tax = round((8 * subtotal) / 100, 2)
    total = subtotal + tax

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method', 'COD')

        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        city = request.POST.get('city')
        state = request.POST.get('state')
        pincode = request.POST.get('pincode')

        order = Order.objects.create(
            user=request.user,
            full_name=full_name,
            email=email,
            phone=phone,
            address=address,
            city=city,
            state=state,
            pincode=pincode,
            payment_method=payment_method,
            total_amount=total,
            status='Confirmed',
            payment_status='pending',
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price,
            )

        cart_items.delete()

        if payment_method in ['UPI', 'CARD']:
            return redirect('payment_page', order_id=order.id)

        return redirect('confirm_order', order_id=order.id)

    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'tax': tax,
        'total': total,
    }
    return render(request, 'checkout.html', context)


@login_required(login_url='login')
def payment_page(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if request.method == 'POST':
        order.payment_status = 'paid'
        order.transaction_id = f"TXN{uuid.uuid4().hex[:10].upper()}"
        order.status = 'Confirmed'
        order.save()
        return redirect('confirm_order', order_id=order.id)

    return render(request, 'payment.html', {'order': order})


@csrf_exempt
def payment_verify(request):
    if request.method == 'POST':
        payment_id = request.POST.get('razorpay_payment_id')
        razorpay_order_id = request.POST.get('razorpay_order_id')
        signature = request.POST.get('razorpay_signature')

        order = get_object_or_404(Order, razorpay_order_id=razorpay_order_id)
        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

        try:
            client.utility.verify_payment_signature({
                'razorpay_order_id': razorpay_order_id,
                'razorpay_payment_id': payment_id,
                'razorpay_signature': signature,
            })
            order.payment_status = 'paid'
            order.transaction_id = payment_id
            order.status = 'Confirmed'
            order.save()
            return redirect('confirm_order', order_id=order.id)
        except razorpay.errors.SignatureVerificationError:
            messages.error(request, "Payment verification failed! Please try again.")
            return redirect('payment_page', order_id=order.id)

    return redirect('my_orders')


@login_required(login_url='login')
def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'order_success.html', {'order': order})


@login_required(login_url='login')
def my_orders(request):
    orders = (Order.objects.filter(user=request.user)
              .exclude(status='Cancelled')
              .prefetch_related('items__product')
              .order_by('-created_at'))
    return render(request, 'my_orders.html', {'orders': orders})


@login_required(login_url='login')
def confirm_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'confirm_order.html', {'order': order})


@login_required(login_url='login')
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if request.method == 'POST':
        if order.status not in ['Delivered', 'Cancelled']:
            order.status = 'Cancelled'
            order.save()
            messages.success(request, f"Order #{order.id} has been cancelled.")
        else:
            messages.warning(request, f"Order #{order.id} cannot be cancelled.")

    return redirect('my_orders')


@login_required(login_url='login')
def track_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'track_order.html', {'order': order})