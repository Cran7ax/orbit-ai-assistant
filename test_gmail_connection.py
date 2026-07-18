"""
Direct IMAP connection test
"""
import imaplib
import sys

email = "craniax1143@gmail.com"
password = "ygaqmtanbymyvpsm"
imap_server = "imap.gmail.com"
imap_port = 993

print("=" * 60)
print("DIRECT GMAIL IMAP CONNECTION TEST")
print("=" * 60)
print(f"\n📧 Email: {email}")
print(f"🔒 Password: {'*' * len(password)} ({len(password)} chars)")
print(f"🌐 Server: {imap_server}:{imap_port}")
print("\n🔐 Attempting connection...")

try:
    # Connect to IMAP server
    mail = imaplib.IMAP4_SSL(imap_server, imap_port)
    print("✅ SSL connection established")
    
    # Attempt login
    mail.login(email, password)
    print("✅ Authentication successful!")
    
    # Select inbox
    mail.select('INBOX')
    print("✅ Inbox accessed")
    
    # Get email count
    status, messages = mail.search(None, 'ALL')
    email_ids = messages[0].split()
    print(f"✅ Found {len(email_ids)} total emails")
    
    # Get unread count
    status, messages = mail.search(None, 'UNSEEN')
    unread_ids = messages[0].split()
    print(f"✅ Found {len(unread_ids)} unread emails")
    
    mail.close()
    mail.logout()
    
    print("\n" + "=" * 60)
    print("🎉 SUCCESS! Gmail IMAP connection works perfectly!")
    print("=" * 60)
    print("\n✅ Your email configuration is correct.")
    print("✅ The authentication fix is working.")
    print("\nYou can now use Orbit to check your emails! 📧")
    
except imaplib.IMAP4.error as e:
    print(f"\n❌ IMAP Error: {e}")
    print("\n⚠️  This means Gmail rejected the credentials.")
    print("\nPossible issues:")
    print("1. IMAP is not enabled in Gmail settings")
    print("   → Go to Gmail → Settings → Forwarding and POP/IMAP → Enable IMAP")
    print("\n2. 2-Factor Authentication not enabled")
    print("   → Go to Google Account → Security → 2-Step Verification")
    print("\n3. App Password is incorrect or revoked")
    print("   → Go to Google Account → Security → App Passwords")
    print("   → Generate new 16-digit password for 'Mail' app")
    print(f"\n4. Email address typo: {email}")
    print("   → Verify this is your correct Gmail address")
    
except Exception as e:
    print(f"\n❌ Connection Error: {e}")
    print("\n⚠️  This might be a network or firewall issue.")

print("\n" + "=" * 60)
