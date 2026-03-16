from django.db import models

class SiteConfiguration(models.Model):
    logo = models.ImageField(upload_to='logos/', help_text="The logo of the site.", blank=True, null=True)
    favicon = models.ImageField(upload_to='favicons/', help_text="The favicon of the site.", blank=True, null=True)
    site_name = models.CharField(max_length=255, help_text="The name of the site.", blank=True, null=True)
    site_copyright = models.CharField(max_length=255, help_text="The copyright of the site.", blank=True, null=True)
    site_contact = models.IntegerField(help_text="The contact of the site.", blank=True, null=True)
    site_email = models.EmailField(help_text="The email of the site.", blank=True, null=True)

    class Meta:
        verbose_name = "Site Configuration"
        verbose_name_plural = "Site Configurations"
        
    def __str__(self):
        return self.site_name
                