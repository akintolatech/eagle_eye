import secrets
import string


def generate_access_code(length=6):
    characters = string.ascii_uppercase + string.digits

    return ''.join(
        secrets.choice(characters)
        for _ in range(length)
    )