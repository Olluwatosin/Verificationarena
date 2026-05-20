"""
Core Email Service for VeriFlow.
Handles professional email communications including reports and notifications.
"""

from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.conf import settings
from django.utils import timezone

class ClientReportEmail:
    """
    Service for sending final verification reports to clients.
    """

    @staticmethod
    def send(case, recipient_email, pdf_bytes, filename, executive_summary):
        """
        Sends an email with the verification report attached.
        """
        subject = f"Official Verification Report: {case.case_id} - {case.subject_name}"
        
        context = {
            'case': case,
            'executive_summary': executive_summary,
            'organization': case.requesting_organization.name,
            'year': timezone.now().year
        }
        
        # We can create a simple text body or a HTML template if needed.
        # For now, let's use a professional text body with HTML alternative.
        html_message = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <h2 style="color: #1a3a5a;">Verification Report Dispatched</h2>
                <p>Dear Client,</p>
                <p>We are pleased to inform you that the verification for <strong>{case.subject_name}</strong> (Ref: {case.case_id}) has been completed.</p>
                
                <div style="background-color: #f8f9fa; border-left: 5px solid #1a3a5a; padding: 15px; margin: 20px 0;">
                    <h3 style="margin-top: 0;">Executive Summary:</h3>
                    <p>{executive_summary}</p>
                </div>
                
                <p>Please find the official verification report attached to this email.</p>
                
                <p>Best Regards,<br>
                <strong>VeriFlow Operations Team</strong></p>
                
                <hr style="border: 0; border-top: 1px solid #eee; margin-top: 30px;">
                <p style="font-size: 0.8em; color: #777;">
                    This is an automated message from VeriFlow. Please do not reply directly to this email.
                    &copy; {timezone.now().year} VeriFlow Inc.
                </p>
            </body>
        </html>
        """
        
        email = EmailMessage(
            subject=subject,
            body=html_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[recipient_email],
        )
        email.content_subtype = "html"
        
        # Attach the PDF
        email.attach(filename, pdf_bytes, 'application/pdf')
        
        return email.send()
