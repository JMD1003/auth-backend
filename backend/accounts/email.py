from django.core.mail import send_mail
from django.conf import settings


def send_verification_email(user, token):
    verify_url = (
        f"{settings.FRONTEND_BASE_URL}/api/auth/verify-email/{token}/"
    )
    subject = "Verify your email address"
    plain_message = (
        f"Hi {user.first_name or user.email},\n\n"
        f"Please verify your email address by visiting:\n{verify_url}\n\n"
        f"This link expires in {settings.VERIFICATION_TOKEN_EXPIRY_HOURS} hours.\n\n"
        "If you did not create this account, ignore this email."
    )
    send_mail(
        subject=subject,
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )
