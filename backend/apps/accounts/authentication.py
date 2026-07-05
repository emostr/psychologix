from rest_framework.authentication import SessionAuthentication

from .models import Psychologist


class PsychologistSessionAuthentication(SessionAuthentication):
    def authenticate(self, request):
        psychologist_id = request._request.session.get("psychologist_id")
        if not psychologist_id:
            return None
        psychologist = Psychologist.objects.filter(pk=psychologist_id).first()
        if psychologist is None:
            return None
        self.enforce_csrf(request)
        return (psychologist, None)
