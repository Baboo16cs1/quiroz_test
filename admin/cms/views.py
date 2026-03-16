from django.shortcuts import render, get_object_or_404
from .models import Page

def dynamic_page_view(request, slug):
    page = get_object_or_404(Page, slug=slug)
    components = page.components.all()
    # return render(request, 'cms/dynamic_pages.html', {'page': page, 'components': components})
