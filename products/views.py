from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models.deletion import ProtectedError
from django.db.models import Q
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import CategoryForm, ProductForm, ReviewForm, SupplierForm
from .models import Category, Product, Review, Supplier


class ProductListView(ListView):
    model = Product
    template_name = 'products/product_list.html'
    context_object_name = 'products'
    paginate_by = 12

    def get_queryset(self):
        queryset = Product.objects.select_related('category', 'supplier')

        search_query = self.request.GET.get('q', '').strip()
        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query)
                | Q(description__icontains=search_query)
                | Q(category__name__icontains=search_query)
                | Q(supplier__name__icontains=search_query)
            )

        category_id = self.request.GET.get('category', '')
        if category_id:
            queryset = queryset.filter(category_id=category_id)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.prefetch_related('products')
        context['search_query'] = self.request.GET.get('q', '').strip()
        return context


class ProductDetailView(DetailView):
    model = Product
    template_name = 'products/product_detail.html'
    context_object_name = 'product'

    def get_queryset(self):
        return Product.objects.select_related('category', 'supplier').prefetch_related('reviews')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['average_rating'] = self.object.get_average_rating()
        return context


class ProductCreateView(SuccessMessageMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'products/product_form.html'
    success_url = reverse_lazy('products:product_list')
    success_message = 'Product "%(name)s" created successfully.'


class ProductUpdateView(SuccessMessageMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'products/product_form.html'
    success_message = 'Product "%(name)s" updated successfully.'

    def get_success_url(self):
        return reverse_lazy('products:product_detail', kwargs={'pk': self.object.pk})


class ProductDeleteView(SuccessMessageMixin, DeleteView):
    model = Product
    template_name = 'products/product_confirm_delete.html'
    success_url = reverse_lazy('products:product_list')
    success_message = 'Product deleted successfully.'


class CategoryListView(ListView):
    model = Category
    template_name = 'products/category_list.html'
    context_object_name = 'categories'
    paginate_by = 20

    def get_queryset(self):
        return Category.objects.prefetch_related('products')


class CategoryDetailView(DetailView):
    model = Category
    template_name = 'products/category_detail.html'
    context_object_name = 'category'

    def get_queryset(self):
        return Category.objects.prefetch_related('products__supplier')


class CategoryCreateView(SuccessMessageMixin, CreateView):
    model = Category
    form_class = CategoryForm
    template_name = 'products/category_form.html'
    success_url = reverse_lazy('products:category_list')
    success_message = 'Category "%(name)s" created successfully.'


class CategoryUpdateView(SuccessMessageMixin, UpdateView):
    model = Category
    form_class = CategoryForm
    template_name = 'products/category_form.html'
    success_message = 'Category "%(name)s" updated successfully.'

    def get_success_url(self):
        return reverse_lazy('products:category_detail', kwargs={'pk': self.object.pk})


class CategoryDeleteView(SuccessMessageMixin, DeleteView):
    model = Category
    template_name = 'products/category_confirm_delete.html'
    success_url = reverse_lazy('products:category_list')
    success_message = 'Category deleted successfully.'

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        try:
            return super().post(request, *args, **kwargs)
        except ProtectedError:
            messages.error(
                request,
                'This category cannot be deleted because it still has products. Move or delete those products first.',
            )
            return redirect('products:category_detail', pk=self.object.pk)


class SupplierListView(ListView):
    model = Supplier
    template_name = 'products/supplier_list.html'
    context_object_name = 'suppliers'
    paginate_by = 20

    def get_queryset(self):
        return Supplier.objects.prefetch_related('products')


class SupplierDetailView(DetailView):
    model = Supplier
    template_name = 'products/supplier_detail.html'
    context_object_name = 'supplier'

    def get_queryset(self):
        return Supplier.objects.prefetch_related('products__category')


class SupplierCreateView(SuccessMessageMixin, CreateView):
    model = Supplier
    form_class = SupplierForm
    template_name = 'products/supplier_form.html'
    success_url = reverse_lazy('products:supplier_list')
    success_message = 'Supplier "%(name)s" created successfully.'


class SupplierUpdateView(SuccessMessageMixin, UpdateView):
    model = Supplier
    form_class = SupplierForm
    template_name = 'products/supplier_form.html'
    success_message = 'Supplier "%(name)s" updated successfully.'

    def get_success_url(self):
        return reverse_lazy('products:supplier_detail', kwargs={'pk': self.object.pk})


class SupplierDeleteView(SuccessMessageMixin, DeleteView):
    model = Supplier
    template_name = 'products/supplier_confirm_delete.html'
    success_url = reverse_lazy('products:supplier_list')
    success_message = 'Supplier deleted successfully.'

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        try:
            return super().post(request, *args, **kwargs)
        except ProtectedError:
            messages.error(
                request,
                'This supplier cannot be deleted because it still has products. Move those products to another supplier first.',
            )
            return redirect('products:supplier_detail', pk=self.object.pk)


class ReviewCreateView(SuccessMessageMixin, CreateView):
    model = Review
    form_class = ReviewForm
    template_name = 'products/review_form.html'
    success_message = 'Your review has been posted successfully.'

    def get_product(self):
        return Product.objects.get(pk=self.kwargs['product_pk'])

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['product'] = self.get_product()
        return kwargs

    def form_valid(self, form):
        form.instance.product = self.get_product()
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('products:product_detail', kwargs={'pk': self.kwargs['product_pk']})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['product'] = self.get_product()
        return context


class ReviewUpdateView(SuccessMessageMixin, UpdateView):
    model = Review
    form_class = ReviewForm
    template_name = 'products/review_form.html'
    success_message = 'Your review has been updated successfully.'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['product'] = self.object.product
        return kwargs

    def get_success_url(self):
        return reverse_lazy('products:product_detail', kwargs={'pk': self.object.product.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['product'] = self.object.product
        return context


class ReviewDeleteView(SuccessMessageMixin, DeleteView):
    model = Review
    template_name = 'products/review_confirm_delete.html'
    success_message = 'Your review has been deleted successfully.'

    def get_success_url(self):
        return reverse_lazy('products:product_detail', kwargs={'pk': self.object.product.pk})
