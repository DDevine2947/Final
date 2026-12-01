from django.shortcuts import render
from .models import Product, Category
from django.db.models import Q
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
    
    return render(request, 'home/products.html', {
        'products': product_list,
        'categories': categories,
        'search_query': search_query,
        'min_price': min_price,
        'max_price': max_price,
    })