from django.utils import translation


class LocaleMiddleware:
    """Activates the authenticated user's saved locale, or the session locale
    for guests -- mirrors the Laravel LocaleMiddleware."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            locale = request.user.locale or 'en'
        else:
            locale = request.session.get('locale', 'en')

        translation.activate(locale)
        request.LANGUAGE_CODE = translation.get_language()

        response = self.get_response(request)

        translation.deactivate()
        return response
