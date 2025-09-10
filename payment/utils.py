# payment/utils.py
from io import BytesIO
from django.core.mail import EmailMessage
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

def send_invoice_pdf(user, books, total, transaction_id, timestamp):
    buffer = BytesIO()
# BytesIO comes from Python’s built-in io module (from io import BytesIO).
# It creates an in-memory binary stream — basically, a file-like object that exists only in RAM (not on disk).
# You can write to it and read from it just like a normal file, but nothing is saved permanently.

    p = canvas.Canvas(buffer, pagesize=A4) #canvas.Canvas() (from ReportLab) needs a file-like object to write the PDF data
    width, height = A4

    # Header

    p.setFont("Helvetica-Bold", 16)
    p.drawString(200, height - 50, "Invoice")

    # User Details
    p.setFont("Helvetica", 12)
    p.drawString(50, height - 100, f"Customer: {user.username} ({user.email})")
    p.drawString(50, height - 120, f"Transaction ID: {transaction_id}")
    p.drawString(50, height - 140, f"Date: {timestamp.strftime('%Y-%m-%d %H:%M:%S')}")

    # Books
    y = height - 180
    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y, "Purchased Books:")
    y -= 20
    p.setFont("Helvetica", 12)
    for book in books:
        p.drawString(70, y, f"- {book.title}")
        y -= 20

    # Total
    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y - 20, f"Total Amount: ₹{total}")

    p.showPage() #Ends the current page in the PDF.
    p.save()

    pdf = buffer.getvalue() #Reads the PDF bytes from memory.pdf now contains the full binary data of the PDF.
    buffer.close() #Frees the memory by closing the buffer.

    # Send Email
    email = EmailMessage(
        subject="Your Invoice - BuyBook",
        body="Thank you for your purchase. Please find attached your invoice.",
        from_email="no-reply@buybook.com",
        to=[user.email],
    )
    email.attach(f"invoice_{transaction_id}.pdf", pdf, "application/pdf")
    email.send()

# It tells the email client (like Gmail, Outlook, Thunderbird, etc.) what kind of file is attached, so the client knows how to handle it.


