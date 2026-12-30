# Authentication API Test Cases

Implemented automated authentication tests using **Pytest** and FastAPI TestClient.

### Test Coverage

1. **Web Login**
   - Verify successful login.
   - Check access token in response.
   - Verify refresh token is stored in an HTTP-only cookie.

2. **Mobile Login**
   - Verify successful mobile login using `X-Client: mobile`.
   - Check access and refresh tokens in the response body.
   - Ensure refresh token is not stored in cookies.

3. **Invalid Credentials**
   - Test incorrect passwords.
   - Test non-existing email addresses.
   - Verify HTTP 401 response.

4. **Missing Login Fields**
   - Test login without username and password.
   - Verify HTTP 422 validation response.

5. **Web Token Refresh**
   - Verify refresh using the cookie.
   - Check successful access token generation.

6. **Mobile Token Refresh**
   - Verify refresh token rotation.
   - Ensure the old refresh token cannot be reused.

7. **Missing Refresh Token**
   - Verify refresh request without a token.
   - Expect HTTP 401 response.

### Tools Used
- Python
- Pytest
- FastAPI TestClient
- HTTPX
- Pytest Parametrize