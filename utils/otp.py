import secrets

def generate_otp() -> str:
    return ''.join(str(secrets.randbelow(10)) for _ in range(4))