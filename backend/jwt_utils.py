import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt

from extensions import db
from models import TokenBlocklist

JWT_ALGORITHM = 'HS256'
ACCESS_TOKEN_MINUTES = int(os.getenv('JWT_ACCESS_EXPIRES_MINUTES', '15'))
REFRESH_TOKEN_DAYS = int(os.getenv('JWT_REFRESH_EXPIRES_DAYS', '7'))
ACCESS_TOKEN_EXPIRES = timedelta(minutes=ACCESS_TOKEN_MINUTES)
REFRESH_TOKEN_EXPIRES = timedelta(days=REFRESH_TOKEN_DAYS)


def get_jwt_secret() -> str:
    """Grąžina HS256 pasirašymo raktą (bent 32 baitų ilgio)."""
    secret = os.getenv('JWT_SECRET_KEY') or os.getenv('SECRET_KEY') or 'dev-secret-change-me-32-bytes-minimum-key!'
    if len(secret) < 32:
        secret = (secret * 4)[:64]
    return secret


def _build_token(user, token_type: str, expires_delta: timedelta) -> tuple[str, dict]:
    now = datetime.now(timezone.utc)
    exp = now + expires_delta
    payload = {
        'sub': str(user.id),
        'user_id': user.id,
        'username': user.username,
        'role': user.role,
        'type': token_type,
        'jti': secrets.token_hex(16),
        'iat': int(now.timestamp()),
        'exp': int(exp.timestamp()),
    }
    token = jwt.encode(payload, get_jwt_secret(), algorithm=JWT_ALGORITHM)
    return token, payload


def create_access_token(user) -> tuple[str, dict]:
    """Sukuria trumpai galiojantį (15 min) pasirašytą Access JWT žetoną su naudotojo ID ir role."""
    return _build_token(user, 'access', ACCESS_TOKEN_EXPIRES)


def create_refresh_token(user) -> tuple[str, dict]:
    """Sukuria ilgiau galiojantį (7 d.) pasirašytą Refresh JWT žetoną."""
    return _build_token(user, 'refresh', REFRESH_TOKEN_EXPIRES)


def is_jti_revoked(jti: str | None) -> bool:
    """Patikrina, ar žetono unikalus ID (jti) yra atšauktų žetonų sąraše."""
    if not jti:
        return True
    return TokenBlocklist.query.filter_by(jti=jti).first() is not None


def decode_and_verify_token(token_str: str, expected_type: str = 'access', verify_exp: bool = True) -> tuple[dict | None, str | None]:
    """Dekoduoja JWT žetoną, patikrina HS256 parašą, galiojimą, tipą ir atšaukimo sąrašą."""
    try:
        payload = jwt.decode(
            token_str,
            get_jwt_secret(),
            algorithms=[JWT_ALGORITHM],
            options={'verify_exp': verify_exp}
        )
    except jwt.ExpiredSignatureError:
        return None, 'Žetono galiojimo laikas pasibaigė'
    except jwt.InvalidTokenError:
        return None, 'Netinkamas arba sugadintas žetonas'

    if expected_type and payload.get('type') != expected_type:
        return None, f'Netinkamas žetono tipas (tikėtasi {expected_type})'

    if is_jti_revoked(payload.get('jti')):
        return None, 'Žetonas yra atšauktas (nebegalioja)'

    return payload, None


def revoke_token_payload(payload: dict) -> None:
    """Įtraukia JWT žetono jti į duomenų bazės TokenBlocklist lentelę."""
    jti = payload.get('jti')
    if not jti or is_jti_revoked(jti):
        return
    exp_ts = payload.get('exp')
    expires_at = datetime.utcfromtimestamp(exp_ts) if exp_ts else datetime.utcnow()
    entry = TokenBlocklist(
        jti=jti,
        token_type=payload.get('type', 'access'),
        user_id=int(payload['sub']),
        expires_at=expires_at,
    )
    db.session.add(entry)
    db.session.commit()


def set_auth_cookies(response, access_token: str, refresh_token: str) -> None:
    """Nustato HttpOnly ir Secure slapukus access ir refresh JWT žetonams."""
    response.set_cookie(
        'access_token',
        access_token,
        httponly=True,
        secure=True,
        samesite='Lax',
        max_age=int(ACCESS_TOKEN_EXPIRES.total_seconds()),
        path='/',
    )
    response.set_cookie(
        'refresh_token',
        refresh_token,
        httponly=True,
        secure=True,
        samesite='Lax',
        max_age=int(REFRESH_TOKEN_EXPIRES.total_seconds()),
        path='/api/auth',
    )


def clear_auth_cookies(response) -> None:
    """Išvalo autentifikacijos slapukus atsijungimo metu."""
    response.delete_cookie('access_token', path='/', httponly=True, secure=True, samesite='Lax')
    response.delete_cookie('refresh_token', path='/api/auth', httponly=True, secure=True, samesite='Lax')
    response.delete_cookie('session', path='/')
