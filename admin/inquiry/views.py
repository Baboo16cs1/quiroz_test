from django.http import JsonResponse
from .forms import InquiryForm
from django.shortcuts import render, get_object_or_404
from .models import Inquiry

def inquiry_submit(request):
    if request.method == 'POST':
        form = InquiryForm(request.POST)

        if form.is_valid():
            form.save()
            return JsonResponse({'status': True, 'message': 'Inquiry submitted successfully.'})
        else:            
            errors = {
                field: f"{field.capitalize()} field: {', '.join(error_list)}"
                for field, error_list in form.errors.items()
            }
            print(errors)
            return JsonResponse({'status': False, 'message': 'Validation failed.', 'errors': errors})

    return JsonResponse({'status': False, 'message': 'Invalid request method.'})

def inquiry_popup(request, inquiry_id):
    inquiry = get_object_or_404(Inquiry, pk=inquiry_id)

    fields = [
        (field.verbose_name.title(), getattr(inquiry, field.name))
        for field in inquiry._meta.fields
    ]

    return render(request, 'admin/widgets/inquiry_popup.html', {'fields': fields , 'inquiry_id': inquiry_id})

def update_inquiry_status(request):
    inquiry = get_object_or_404(Inquiry, pk=request.POST.get('inquiry_id'))
    inquiry.status = 0
    inquiry.save()
    return JsonResponse({'status': True, 'message': 'Inquiry status updated successfully.'})