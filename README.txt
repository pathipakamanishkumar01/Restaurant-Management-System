Fancy Cafe - Python/Flask Version
==================================

SETUP (VS Code Terminal):
  1. Create virtual environment:
       python -m venv venv
  2. Activate it:
       Windows:   venv\Scripts\activate
       Mac/Linux: source venv/bin/activate
  3. Install dependencies:
       pip install -r requirements.txt
  4. Run:
       python app.py
  5. Open: http://localhost:5000

CREDENTIALS:
  Admin:    admin / admin123   or   manish / manish123
  Staff:    chef01, waiter01, waiter02  /  staff123
  Customer: anjali, rahul, priya, amit  /  cafe123  (+ select table)

NOTE: Data is stored in-memory and resets on server restart.
      Set your UPI ID in Admin -> Settings to enable QR payments.
