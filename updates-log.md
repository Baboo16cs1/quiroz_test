# Updates Log

## v2.0.1 (17/dec/25) by Farrukh Shah
- Model corrections of order and order items.
- Changes made to the following files
    - admin/order/admin.py
    - admin/order/models.py
- Locked django version to 5.2 and updated Pipfile.loc

## v2.0.0 (08/dec/25) by Muzzamil Hussain
- Order Module & PDF Receipt Download Feature
- Created an Order model inside the admin app. When an order is created, Added a Download PDF button in the list_display of admin.py.
- When the admin clicks the Download PDF button, the order receipt is downloaded as a PDF file.
- Modified / Added and made changes to the following files:
- admin/order/models.py – Order model implementation.
- admin/order/views.py – Renders the invoice template with order data.
- admin/order/urls.py – Order-related URL routing.
- coreapp/urls.py – Included Order URLs in the main project routes.
- templates/admin/order/pdf-order-invoice.html – HTML template used to generate the downloadable PDF.

## v1.4.4 (08/dec/25) by Farrukh Shah
- Updated Mariadb|PyMysql versions by making changes to the below files:
    - settings.py (Line 18, Line 41-43, Line 58-60, Line 75-77)
    - docker-compose.yml (Line 05)

## v1.4.3 (12/nov/25) by Hafiz Aamir
- Allowed target _blank with anchor tag in texteditor fields
    - coreapp/setting.py

## v1.4.2 (19/sep/25) by Farrukh Shah
- Removed username restrictions and requirements by making changes to the folllowing files:
    - templates/userauth/register.html
	- userauth/admin.py
	- userauth/forms.py
	- userauth/models.py
	- userauth/views.py
- Updated site_configuration/views.py for custom login page bug redirection bug rectification.
- Increased number character limit in inquiry app. Changes done in below files:
    - admin/inquiry/forms.py
    - admin/inquiry/models.py

## v1.4.1 (12/sep/25)  by Farrukh Shah
- Added admin inquiry popup related scripts in static\assets\admin\js\custom.js
- Added custom session and cookie name in settings.py

## v1.4.0 (10/sep/25) by Shahzaib Khan
- Added chat app and made changes to the following files:
  - front_main/chat
  - added css and js files in utils/middleware.py
  - added url in coreapp/urls.py
  - added context 'pusher_keys' in utils/context_processor.py
  - loaded context in setting.py
  - added pusher variables in env-sample

## v1.3.2 (04/Sep/25)
- Updated CMS module by converting components to inline. Changes done in the below mentioned files:
    - admin/cms/admin.py
	- admin/cms/models.py
	- static/assets/admin/js/custom.js

## v1.3.1 (30/July/25)  by Farrukh Shah
- Added stats boxes in admin/index.html
- Updated settings.py by removing trailing slashes under Jazzmin settings custom_css and custom_js file paths.
- Updated piplock file.

## v1.3.0 (29/July/25) by Farrukh Shah
- Overriden default admin login view. Changes done in below mentioned files:
    - templates/admin/login.html
    - static/admin/login
    - admin/site_configuration/urls.py
    - admin/site_configuration/views.py
    - coreapp/urls.py
- Added SITE_NAME in .env-sample and updated settings.py accordingly.
- Overriden default admin dashboard page. Changes done in below mentioned files:
    - templates/admin/index.html
    - site_configuration/urls.py
    - site_configuration/views.py

## v1.2.0 (26/April/2025) by Farrukh Shah
- Updated admin color theme by adding custom styling. 

## v1.1.0 (26/April/2025) by Farrukh Shah
- Updated login/registration page.
- Added layout auth.html for default login/registration pages.
- Added new dashboard.
- Added logger configuration.
- Added context processor to get current_url.
- Added pre-loader for dashboard templates.