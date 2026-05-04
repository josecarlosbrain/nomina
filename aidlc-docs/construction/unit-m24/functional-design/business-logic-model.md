# Unit-M24 — Business Logic Model

## Use Case 1: User Login (BR-AUTH-01, BR-AUTH-02)

```
Input: email, password
Output: TokenPair (access_token, refresh_token) | error

Algorithm:
1. user = repo.find_by_email(email)
2. if not user: log_failed_attempt(email); return INVALID_CREDENTIALS
3. if user.locked_until > now(): return ACCOUNT_LOCKED
4. if not bcrypt.verify(password, user.password_hash):
     user.failed_login_attempts += 1
     if user.failed_login_attempts >= 5:
       user.locked_until = now() + 15min
     audit.log(user.id, LOGIN_FAILED, metadata={ip, ua})
     return INVALID_CREDENTIALS
5. user.failed_login_attempts = 0
6. user.last_login_at = now()
7. claims = build_jwt_claims(user, mfa_verified=False)
8. access_token = jwt.encode(claims, RS256, expires=1h)
9. refresh_token = generate_random_token()
10. repo.save_refresh_token(user.id, sha256(refresh_token), expires=7d)
11. audit.log(user.id, LOGIN_SUCCESS)
12. return TokenPair(access_token, refresh_token)
```

## Use Case 2: 2FA Verification (BR-AUTH-04)

```
Input: jwt (mfa_verified=False), totp_code
Output: new jwt (mfa_verified=True) | error

Algorithm:
1. user = current_user_from_jwt()
2. mfa_secret = repo.get_mfa_secret(user.id)
3. if not mfa_secret or not mfa_secret.verified: return MFA_NOT_CONFIGURED
4. expected_code = totp.generate(decrypt(mfa_secret.secret_encrypted))
5. if not constant_time_equals(totp_code, expected_code):
     audit.log(user.id, MFA_FAILED)
     return INVALID_TOTP
6. claims = build_jwt_claims(user, mfa_verified=True)
7. new_access_token = jwt.encode(claims, RS256, expires=1h)
8. audit.log(user.id, MFA_VERIFIED)
9. return new_access_token
```

## Use Case 3: Confirmation Window (BR-AUTH-04, INV-CT-01)

```
Step A — Issue token (called when user clicks "Solicitar confirmación"):
Input: user_id, operation
Output: confirmation_token

1. token = ConfirmationToken(
     id=uuid4(),
     user_id=user_id,
     operation=operation,
     issued_at=now(),
     expires_at=now() + 5min,
   )
2. repo.save(token)
3. return token.id

Step B — Consume token (called when user clicks "Confirmar"):
Input: token_id
Output: success | HTTP 429

1. token = repo.find(token_id)
2. if not token: return NOT_FOUND
3. if token.consumed_at: return ALREADY_USED
4. if now() > token.expires_at: return EXPIRED
5. age = now() - token.issued_at
6. if age < 5 seconds: return HTTP 429 "Confirmación demasiado rápida"
7. token.consumed_at = now()
8. repo.save(token)
9. audit.log(token.user_id, CONFIRM, metadata={operation})
10. return success
```

## Use Case 4: Tenant Context Setup (BR-TENANT-01)

```
TenantMiddleware.dispatch():
1. token = extract_jwt_from_header()
2. claims = jwt.decode(token, public_key)
3. if not claims: return 401
4. user = repo.get_user(claims.sub)
5. if not user.activo: return 403
6. if user.rol != SUPER_ADMIN and not claims.tenant_id: return 401
7. # Set RLS context for this connection
8. async with db.transaction():
     await db.execute(
       "SET LOCAL app.tenant_id = $1",
       claims.tenant_id or sentinel_uuid
     )
     await db.execute(
       "SET LOCAL app.user_id = $1",
       claims.sub
     )
     # TenantContext.set() para acceso desde código aplicación
     TenantContext.set(
       tenant_id=claims.tenant_id,
       user_id=claims.sub,
       rol=claims.rol,
       mfa_verified=claims.mfa_verified,
     )
     response = await call_next(request)
9. return response
```

## Use Case 5: Audit Log Capture (BR-AUDIT-01)

```
SQLAlchemy event hook on session.before_flush():
1. for obj in session.new:
     audit.log_insert(table=obj.__tablename__, id=obj.id, after=to_dict(obj))
2. for obj in session.dirty:
     before = get_history(obj)  # SQLAlchemy attribute history
     audit.log_update(table=obj.__tablename__, id=obj.id, before=before, after=to_dict(obj))
3. for obj in session.deleted:
     audit.log_delete(table=obj.__tablename__, id=obj.id, before=to_dict(obj))

Note: Audit entries written to SAME transaction (outbox pattern lite).
If the main transaction rolls back, audit entries also roll back.
```

## Use Case 6: Cross-tenant Detection (BR-TENANT-02)

```
Test scenario (executed in CI):
1. user_a = create_user(tenant=tenant_a)
2. user_b_data = create_data_in_tenant_b()
3. login as user_a
4. attempt: GET /personas/{user_b_data.persona_id}
5. assert response.status == 404 (RLS hides the row, not 403)
6. assert audit_log entry with tipo=RLS_BLOCKED exists
7. assert metric rls_violation_attempts incremented
```

## Error Scenarios

| Scenario | Response | Audit |
|---|---|---|
| Invalid credentials | 401 INVALID_CREDENTIALS | LOGIN_FAILED |
| Account locked | 423 ACCOUNT_LOCKED | (already logged when locked) |
| Token expired | 401 TOKEN_EXPIRED | TOKEN_EXPIRED |
| Token revoked | 401 TOKEN_REVOKED | TOKEN_REVOKED |
| MFA required | 403 MFA_REQUIRED | MFA_REQUIRED |
| Confirmation too fast (< 5s) | 429 CONFIRMATION_TOO_FAST | CONFIRMATION_REJECTED |
| Cross-tenant access attempt | 404 NOT_FOUND (silent) | RLS_BLOCKED |
| Audit log UPDATE attempt | 500 IMMUTABLE_VIOLATION | (not logged — would be circular) |
