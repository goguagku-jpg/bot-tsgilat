import db

def test_insert_and_get():
    user = {
        'telegram_id': '123',
        'first_name': 'Test',
        'last_name': 'User',
        'dob': '2000-01-01',
        'nationality': 'Testland',
        'passport_no': 'T1234567',
        'passport_expiry': '2030-01-01',
        'phone': '1234567890',
        'destination_country': 'TestCountry'
    }
    user_id = db.insert_user(user)
    fetched = db.get_user(user_id)
    assert fetched[2] == 'Test'
    assert fetched[3] == 'User'
    print("DB insert/get test passed.")
