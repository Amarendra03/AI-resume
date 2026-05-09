# File: auth/emailer.py
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from .config import settings

class EmailService:
    def __init__(self):
        # Get email config from settings (which loads from .env)
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.smtp_tls = settings.SMTP_TLS
        self.from_email = settings.FROM_EMAIL
        self.frontend_url = settings.FRONTEND_URL
    
    def send_verification_email(self, email: str, token: str, user_type: str) -> bool:
        """Send email verification link"""
        try:
            verification_url = f"{self.frontend_url}/verify-email?token={token}&type={user_type}"
            
            subject = "Verify Your Email Address"
            body = f"""
            <html>
            <body>
                <h2>Email Verification</h2>
                <p>Please click the link below to verify your email address:</p>
                <p><a href="{verification_url}" style="background-color: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Verify Email</a></p>
                <p>Or copy and paste this link in your browser:</p>
                <p>{verification_url}</p>
                <p>This link will expire in 5 minutes.</p>
                <p>If you didn't create an account, please ignore this email.</p>
            </body>
            </html>
            """
            
            return self._send_email(email, subject, body)
            
        except Exception as e:
            print(f"Error sending verification email: {e}")
            return False
    
    def _send_email(self, to_email: str, subject: str, body: str) -> bool:
        """Send email via SMTP or console fallback"""
        try:
            if self.smtp_user and self.smtp_password and self.smtp_user != "your-email@gmail.com":
                # Send via SMTP
                msg = MIMEMultipart('alternative')
                msg['Subject'] = subject
                msg['From'] = self.from_email
                msg['To'] = to_email
                
                html_part = MIMEText(body, 'html')
                msg.attach(html_part)
                
                server = smtplib.SMTP(self.smtp_host, self.smtp_port)
                if self.smtp_tls:
                    server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
                server.quit()
                
                print(f"✅ Email sent successfully to {to_email}")
                return True
            else:
                # Show setup instructions and console fallback
                self._print_email_setup_instructions()
                print(f"\n{'='*50}")
                print(f"📧 EMAIL VERIFICATION (Console Fallback)")
                print(f"{'='*50}")
                print(f"To: {to_email}")
                print(f"Subject: {subject}")
                print(f"Body: {body}")
                print(f"{'='*50}\n")
                return True
                
        except Exception as e:
            print(f"❌ Failed to send email: {e}")
            self._print_email_setup_instructions()
            # Console fallback on error
            print(f"\n{'='*50}")
            print(f"📧 EMAIL VERIFICATION (Console Fallback)")
            print(f"{'='*50}")
            print(f"To: {to_email}")
            print(f"Subject: {subject}")
            print(f"Body: {body}")
            print(f"{'='*50}\n")
            return True
    
    def _print_email_setup_instructions(self):
        """Print instructions for setting up email"""
        print("\n" + "="*60)
        print("📧 EMAIL SETUP INSTRUCTIONS")
        print("="*60)
        print("\n1. Create a .env file in the backend directory with:")
        print("   SMTP_HOST=smtp.gmail.com")
        print("   SMTP_PORT=587")
        print("   SMTP_USER=your-email@gmail.com")
        print("   SMTP_PASSWORD=your-app-password")
        print("   SMTP_TLS=true")
        print("   FROM_EMAIL=your-email@gmail.com")
        print("\n2. Gmail Setup:")
        print("   - Go to Google Account Settings")
        print("   - Enable 2-Factor Authentication")
        print("   - Generate App Password")
        print("   - Use App Password (not your regular password)")
        print("\n3. Alternative Email Providers:")
        print("   - Outlook: smtp-mail.outlook.com:587")
        print("   - Yahoo: smtp.mail.yahoo.com:587")
        print("="*60)

email_service = EmailService()
