import os
from django.conf import settings
# from django.http import HttpResponse

class FileScannerMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):        
        # LOADING FRONT MAIN FILES STARTS HERE
        #  TO SCAN FILES AUTOMATICALLY ENABLE BELOW CALLS AND COMMENT HARD CODED FILES
        front_main_css_dir = os.path.join(settings.BASE_DIR, 'static', 'assets', 'front_main' , 'css')
        # front_main_js_dir = os.path.join(settings.BASE_DIR, 'static', 'assets', 'front_main' , 'js')
        # request.front_main_css_files = self._get_files(front_main_css_dir)
        # request.front_main_js_files = self._get_files(front_main_js_dir)
        request.front_main_css_files = [
                                'stylesheet.css',
                                'responsive.css',
                                'bootstrap.min.css',
                                'slider.css',
                                'slick.css',
                                'slick-theme.css',
                                'fancybox.css'
                            ]
        request.front_main_js_files = [
                                'bootstrap.bundle.min.js',
                                'slider.js',
                                'slick.min.js',
                                'fancybox.js',
                                'custom.js',
                            ]
        # LOADING FRONT MAIN FILES ENDS HERE
        
        # LOADING FRONT DASHBOARD FILES STARTS HERE
        #  TO SCAN FILES AUTOMATICALLY ENABLE BELOW CALLS AND COMMENT HARD CODED FILES
        # request.front_dashboard_css_files = self._get_files(front_dashboard_css_dir)
        # request.front_dashboard_js_files = self._get_files(front_dashboard_js_dir)
        
        request.front_dashboard_css_files = [
                                'vendor/fonts/fontawesome.css',
                                'vendor/fonts/tabler-icons.css',
                                'vendor/fonts/flag-icons.css',
                                # 'vendor/css/rtl/core.css class="template-customizer-core-css"',
                                # 'vendor/css/rtl/theme-default.css class="template-customizer-theme-css"',
                                'css/demo.css',
                                'css/custom.css',
                                'vendor/libs/perfect-scrollbar/perfect-scrollbar.css',
                                'vendor/libs/node-waves/node-waves.css',
                                'vendor/libs/bs-stepper/bs-stepper.css',
                                'vendor/libs/typeahead-js/typeahead.css',                                
                                'vendor/libs/bootstrap-select/bootstrap-select.css',
                                'vendor/libs/select2/select2.css',
                                'vendor/libs/apex-charts/apex-charts.css',
                                'vendor/libs/swiper/swiper.css',
                                'vendor/libs/datatables-bs5/datatables.bootstrap5.css',
                                'vendor/libs/datatables-responsive-bs5/responsive.bootstrap5.css',
                                'vendor/libs/datatables-checkboxes-jquery/datatables.checkboxes.css',
                                'vendor/css/pages/cards-advance.css',
                                'vendor/libs/spinkit/spinkit.css',
                                # 'vendor/libs/fullcalendar/fullcalendar.css',
                                # 'vendor/css/pages/app-calendar.css',
                                
                                # CHAT RELATED CSS FILES
                                'vendor/css/rtl/core.css',
                                'vendor/css/pages/app-chat.css',
                                'vendor/css/rtl/theme-default.css',
                                'vendor/libs/apex-charts/apex-charts.css',
                                'vendor/libs/datatables-buttons-bs5/buttons.bootstrap5.css',
                                'vendor/libs/sweetalert2/sweetalert2.css',
                                'vendor/libs/flatpickr/flatpickr.css',
                            ]
        request.front_dashboard_header_js_files = [
                                'vendor/libs/jquery/jquery.js',
                                'vendor/js/helpers.js',
                                'vendor/js/template-customizer.js',
                                'js/config.js',
                                
                                # CHAT RELATED JS FILES
                                'vendor/libs/bootstrap-maxlength/bootstrap-maxlength.js',
                            ]
        request.front_dashboard_js_files = [
                                'vendor/libs/popper/popper.js',
                                'vendor/js/bootstrap.js',
                                'vendor/libs/perfect-scrollbar/perfect-scrollbar.js',
                                'vendor/libs/node-waves/node-waves.js',
                                'vendor/libs/hammer/hammer.js',
                                'vendor/libs/i18n/i18n.js',
                                'vendor/libs/typeahead-js/typeahead.js',
                                'vendor/js/menu.js',
                                'vendor/libs/bs-stepper/bs-stepper.js',
                                'vendor/libs/bootstrap-select/bootstrap-select.js',
                                'vendor/libs/select2/select2.js',
                                'vendor/libs/apex-charts/apexcharts.js',
                                'vendor/libs/swiper/swiper.js',
                                'vendor/libs/datatables-bs5/datatables-bootstrap5.js',
                                'vendor/libs/block-ui/block-ui.js',
                                # 'vendor/libs/fullcalendar/fullcalendar.js',
                                # 'js/app-calendar-events.js',
                                # 'js/app-calendar.js',
                                'js/main.js',
                                'js/dashboards-analytics.js',
                                'js/extended-ui-blockui.js',
                                # 'js/form-wizard-numbered.js',
                                # 'js/form-wizard-validation.js'

                                # CHAT RELATED JS FILES
                                'vendor/libs/sweetalert2/sweetalert2.js',
                                'vendor/libs/flatpickr/flatpickr.js',
                                'vendor/libs/perfect-scrollbar/perfect-scrollbar.js',
                                'js/app-chat.js',
                            ]
        # LOADING FRONT DASHBOARD FILES ENDS HERE

        return self.get_response(request)

    @staticmethod
    def _get_files(directory):
        try:
            return [f for f in os.listdir(directory) if os.path.isfile(os.path.join(directory, f))]
        except FileNotFoundError:
            return []

