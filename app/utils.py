from passlib.context import CryptContext

pwd_context = CryptContext(
    schemes=['bcrypt'],
    deprecated='auto',
    bcrypt__truncate_error=True
)


def _normalize_password(password: str) -> str:
    password_bytes = password.encode("utf-8")
    if len(password_bytes) > 72:
        password_bytes = password_bytes[:72]
    return password_bytes.decode("utf-8", errors="ignore")


def hash_password(password: str):
    return pwd_context.hash(_normalize_password(password))


def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(
        _normalize_password(plain_password),
        hashed_password
    )