from django.shortcuts import render
from .models import Product, Category, Subcategory, shoppingCart, cartItem, Order, OrderItem, Review, searchHistory 
from django.db.models import Q, Count, Sum, Avg
from django.shortcuts import render, redirect
from .forms import signUpForm, ProfileForm
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import permission_required, login_required, user_passes_test
from django.http import JsonResponse
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.models import User
from django.db.models.functions import TruncDate
from django.utils.dateparse import parse_date

# Create your views here.

def home(request):
    return render(request, 'home/index.html')

def products(request):
    product_list = Product.objects.select_related('category', 'subcategory').all()

    categories = Category.objects.all()

    category_id = request.GET.get('category')
    subcategory_id = request.GET.get('subcategory')

    if category_id:
        product_list = product_list.filter(category_id=category_id)
    
    if subcategory_id:
        product_list = product_list.filter(subcategory_id=subcategory_id)

    search_query = request.GET.get('search')

    if request.user.is_authenticated and search_query:
        search = searchHistory(
            user=request.user,
            search_query=search_query
        )
        search.save()

    if search_query:
        product_list = product_list.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    if min_price:
        product_list = product_list.filter(price__gte=min_price)

    if max_price:
        product_list = product_list.filter(price__lte=max_price)
    
    recommended_products = Product.objects.none()

    if request.user.is_authenticated:
        searches = searchHistory.objects.filter(user=request.user)
        searched_products = Product.objects.none()
        for search in searches:
            matching_products = Product.objects.filter(
                Q(name__icontains=search.search_query) |
                Q(description__icontains=search.search_query)
            )

            searched_products = searched_products | matching_products
        

        highly_rated_products = Product.objects.filter(
            review__user=request.user,
            review__rating__gte=4
        )

        recommended_products = (
            searched_products | highly_rated_products
        ).distinct()[:5]
    
    return render(request, 'home/products.html', {
        'products': product_list,
        'categories': categories,
        'search_query': search_query,
        'min_price': min_price,
        'max_price': max_price,
        'recommended_products': recommended_products,
    })



def signUp(request):
    if request.method == "POST":
        form = signUpForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('home:index')
        
    else:
        form = signUpForm()

    return render(request, 'home/signUp.html', {
        'form': form
        })
    
def user_login(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('home:index')
    return render(request, 'home/login.html')

def user_logout(request):
    if request.method == "POST":
        logout(request)
        return redirect('home:index')

@login_required
def dashboard(request):
    return render(request, 'home/dashboard.html')
def is_admin(user):
    return user.is_authenticated and user.is_staff

@login_required
@user_passes_test(is_admin)
def analytics_data(request):

    start_date = parse_date(request.GET.get('start_date', ''))
    end_date = parse_date(request.GET.get('end_date', ''))
    category_id = request.GET.get('category')
    
    total_orders = Order.objects.filter(completed=True).count()
    total_revenue = Order.objects.filter(completed=True).aggregate(Sum('total'))['total__sum'] or 0
    top_products = OrderItem.objects.filter(order__completed=True)
    
    if category_id:
        top_products = top_products.filter(product__category_id=category_id)
    
    top_products = top_products.values('product__name').annotate(total_sold=Sum('quantity')).order_by('-total_sold')[:5]


    top_rated = Review.objects.all()

    if category_id:
        top_rated = top_rated.filter(product__category_id=category_id)

    top_rated = top_rated.values('product__name').annotate(average_rating=Avg('rating'), total_reviews=Count('id')).order_by('-average_rating')[:5]

    top_searches = searchHistory.objects.values('search_query').annotate(total_searches=Count('id')).order_by('-total_searches')[:5]

    no_sales = Product.objects.all()

    if category_id:
        no_sales = no_sales.filter(category_id=category_id)

    no_sales = no_sales.annotate(total_sold=Sum('orderitem__quantity',filter=Q(orderitem__order__completed=True))).filter(total_sold__isnull=True).values('name')

    new_users = User.objects.values('date_joined__date').annotate(total_users=Count('id')).order_by('date_joined__date')

    last_30_days = timezone.now() - timedelta(days=30)

    daily_orders = Order.objects.filter(completed=True)

    if start_date:
        daily_orders = daily_orders.filter(date_ordered__date__gte=start_date)
    
    if end_date:
        daily_orders = daily_orders.filter(date_ordered__date__lte=end_date)

    if not start_date and not end_date:
        daily_orders = daily_orders.filter(date_ordered__gte=last_30_days)

    daily_orders = daily_orders.annotate(order_date=TruncDate('date_ordered')).values('order_date').annotate(total_orders=Count('id'), total_revenue=Sum('total')).order_by('order_date')

    return JsonResponse({
        'total_orders': total_orders,
        'total_revenue': float(total_revenue),
        'top_products': list(top_products),
        'top_rated': list(top_rated),
        'top_searches': list(top_searches),
        'no_sales': list(no_sales),
        'new_users': list(new_users),
        'daily_orders': list(daily_orders),
        
    })

@login_required
@user_passes_test(is_admin)
def analytics_page(request):
    categories = Category.objects.all()

    return render(request, 'home/analyticsData.html', {
        'categories': categories
    })

@login_required
@permission_required('home.view_product', raise_exception=True)
def manage_products(request):
    products = Product.objects.all()

    return render(request, 'home/manage.html', {
        'products': products
    })

@login_required
@permission_required('home.view_category', raise_exception=True)
def manage_categories(request):
    categories = Category.objects.all()

    return render(request, 'home/categories.html', {
        'categories': categories
    })

@login_required
@permission_required('home.add_category', raise_exception=True)
def add_category(request):
    if request.method == "POST":
        name = request.POST.get('name')
        description = request.POST.get('description')
        category = Category(
            name=name,
            description=description
        )

        category.save()

        return redirect('home:manage_categories')
    return render(request, 'home/addCategory.html')

@login_required
@permission_required('home.change_category', raise_exception=True)
def edit_category(request, category_id):
    category = Category.objects.get(id=category_id)

    if request.method == "POST":
        category.name = request.POST.get('name')
        category.description = request.POST.get('description')

        category.save()

        return redirect('home:manage_categories')
    return render(request, 'home/editCategory.html', {
        'category': category
    })

@login_required
@permission_required('home.delete_category', raise_exception=True)
def delete_category(request, category_id):
    category = Category.objects.get(id=category_id)

    if request.method == "POST":
        category.delete()
        return redirect('home:manage_categories')
    return render(request, 'home/deleteCategory.html', {
        'category': category
    })

@login_required
@permission_required('home.add_product', raise_exception=True)
def add_product(request):
    categories = Category.objects.all()
    subcategories = Subcategory.objects.all()

    if request.method == "POST":
        name = request.POST.get('name')
        description = request.POST.get('description')
        price = request.POST.get('price')
        category_id = request.POST.get('category')
        subcategory_id = request.POST.get('subcategory')
        stock = request.POST.get('stock')
        image = request.FILES.get('image')

        product = Product(
            name=name,
            description=description,
            price=price,
            category_id=category_id,
            subcategory_id=subcategory_id if subcategory_id else None,
            stock=stock,
            image=image

        )

        product.save()
        return redirect('home:manage_products')

    return render(request, 'home/addProduct.html', {
        'categories': categories,
        'subcategories': subcategories
    
    })

@login_required
@permission_required('home.change_product', raise_exception=True)
def edit_product(request, product_id):
    product = Product.objects.get(id=product_id)
    categories = Category.objects.all()
    subcategories = Subcategory.objects.all()

    if request.method == "POST":
        product.name = request.POST.get('name')
        product.description = request.POST.get('description')
        product.price = request.POST.get('price')
        product.category_id = request.POST.get('category')
        subcategory_id = request.POST.get('subcategory')
        product.subcategory_id = subcategory_id if subcategory_id else None
        product.stock = request.POST.get('stock')
        image = request.FILES.get('image')
        if image:
            product.image = image

        product.save()

        return redirect('home:manage_products')
    
    return render(request, 'home/editProduct.html', {
        'product': product,
        'categories': categories,
        'subcategories': subcategories
    })

@login_required
@permission_required('home.delete_product', raise_exception=True)
def delete_product(request, product_id):
    product = Product.objects.get(id=product_id)

    if request.method == "POST":
        product.delete()
        return redirect('home:manage_products')
    return render(request, 'home/delete.html', {
        'product': product
    })

@login_required
def profile(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('home:dashboard')
        
    else:
        form = ProfileForm(instance=request.user)

    return render(request, 'home/profile.html', {'form': form})

@login_required
def view_cart(request):
    cart, created = shoppingCart.objects.get_or_create(
        user=request.user
    )

    cart_items = cartItem.objects.filter(cart=cart)

    total = 0 

    for item in cart_items:
        total += item.product.price * item.quantity
    
    return render(request, 'home/cart.html', {
        'cart_items': cart_items,
        'total': total
    })

@login_required
def add_to_cart(request, product_id):
    if request.method == "POST":
        
        product = Product.objects.get(id=product_id)
        cart, created = shoppingCart.objects.get_or_create(
            user=request.user
        )

        cart_item, created = cartItem.objects.get_or_create(
            cart=cart,
            product=product
        )

        if not created:
            cart_item.quantity += 1
            cart_item.save()

    return redirect('home:products')

@login_required
def remove_from_cart(request, item_id):
    if request.method == "POST":
        cart_item = cartItem.objects.get(
            id=item_id,
            cart__user=request.user
        )
        cart_item.delete()
    return redirect('home:cart')

@login_required
def update_cart(request, item_id):
    if request.method == "POST":
        cart_item = cartItem.objects.get(
            id=item_id,
            cart__user=request.user
        )
        quantity = int(request.POST.get('quantity'))
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
    return redirect('home:cart')

@login_required
def checkout(request):
    if request.method == "POST":
        cart = shoppingCart.objects.get(user=request.user)
        cart_items = cartItem.objects.filter(cart=cart)

        if cart_items.exists():
            total = 0
            for item in cart_items:
                total += item.product.price * item.quantity

            order = Order.objects.create(
                user=request.user,
                total=total
            )

            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity
                )
            cart_items.delete()

            return redirect('home:order_history')
    return redirect('home:cart')

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-date_ordered')

    return render(request, 'home/orderHistory.html', {
        'orders': orders
    })

@login_required
def add_review(request, product_id):
    if request.method == "POST":
        product = Product.objects.get(id=product_id)
        rating = request.POST.get('rating')
        comment = request.POST.get('comment')

        if not rating or not comment:
            return JsonResponse({'error': "Complete all fields"}, status=400)
        
        rating = int(rating)

        if rating < 1 or rating > 5:
            return JsonResponse({'error': "Please rate between 1 and 5"}, status=400)
        
        review = Review(
            user=request.user,
            product=product,
            rating=rating,
            comment=comment
        )

        review.save()

        return JsonResponse({'message': "Review submitted!"})
    return JsonResponse({'error': 'Invalid Request'}, status=405)

def contact(request):
    return render(request, 'home/contact.html')

def custom_404(request, exception):
    return render(request, 'home/404.html', status=404)

def custom_500(request):
    return render(request, 'home/500.html', status=500)