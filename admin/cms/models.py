from django.db import models
from django.utils.text import slugify
from django_ckeditor_5.fields import CKEditor5Field
class Page(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    # description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)


class CMSComponent(models.Model):
    COMPONENT_TYPES = [
        ('text_editor', 'Rich Text Editor'),
        ('textarea', 'Text Area'),
        ('image', 'Image'),
        ('video', 'Video URL'),
        ('file', 'File Upload'),
    ]
    page = models.ForeignKey(Page, related_name='components', on_delete=models.CASCADE, null=True)
    detail = models.CharField(max_length=50, blank=True, null=True, help_text='Enter summary/placement location/identification/etc here')
    type = models.CharField(max_length=50, choices=COMPONENT_TYPES)
    text_editor = CKEditor5Field(blank=True, null=True)
    textarea = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='cms_images/', blank=True, null=True)
    video_url = models.URLField(blank=True, null=True)
    file = models.FileField(upload_to='cms_files/', blank=True, null=True)  # File upload field
    # order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = 'Page Component'

    def __str__(self):
        return f"ID:{self.id} - Page:{self.page.title} - Detail:{self.detail}"
