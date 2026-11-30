from django.conf import settings
from django.core.mail import send_mail


def send_email(to_email, subject, body):
    if settings.DEBUG:
        return send_mail(
            subject=subject,
            message=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[to_email],
            fail_silently=False,
        )

    import resend

    resend.api_key = settings.RESEND_API_KEY

    return resend.Emails.send({
        "from": settings.RESEND_FROM_EMAIL,
        "to": [to_email],
        "subject": subject,
        "text": body,
    })