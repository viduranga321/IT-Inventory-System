from fastapi import Depends, HTTPException, Request
import jwt

SECRET_KEY = "my_super_secret_key_that_is_at_least_32_chars!"
ALGORITHM = "HS256"

def require_roles(*allowed_roles):
    async def role_checker(request: Request):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            raise HTTPException(status_code=401, detail="Missing Authorization header")

        try:
            scheme, token = auth_header.split()
            if scheme.lower() != "bearer":
                raise HTTPException(status_code=401, detail="Invalid authentication scheme")
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Token expired")
        except jwt.InvalidTokenError:
            raise HTTPException(status_code=401, detail="Invalid token")

        user_role = payload.get("role")
        if allowed_roles and user_role not in allowed_roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")

        return payload

    return role_checker