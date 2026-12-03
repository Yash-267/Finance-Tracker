import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import api from "../api";

const EyeIcon = (props) => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" {...props}>
    <path d="M1 12s4-7 11-7 11 7 11 7-4 7-11 7-11-7-11-7z" />
    <circle cx="12" cy="12" r="3" />
  </svg>
);

const EyeOffIcon = (props) => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" {...props}>
    <path d="M17.94 17.94A10.94 10.94 0 0 1 12 19c-7 0-11-7-11-7a21.6 21.6 0 0 1 5.06-6.06" />
    <path d="M9.9 4.24A10.6 10.6 0 0 1 12 4c7 0 11 7 11 7a21.4 21.4 0 0 1-3.22 4.44" />
    <path d="M1 1l22 22" />
    <path d="M9.53 9.53a3 3 0 0 0 4.24 4.24" />
  </svg>
);

export default function Register({ verify = false }) {
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [sent, setSent] = useState(false);
  const [pending, setPending] = useState(false);
  const navigate = useNavigate();
  const { hash } = useLocation();
  const token = new URLSearchParams(hash.slice(1)).get("token");
  const invalidLink = verify && !/^[A-Za-z0-9_-]{43}$/.test(token ?? "");

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setPending(true);
    try {
      if (verify) {
        await api.post("/auth/verify-email", { token, username, password });
        navigate("/login", { replace: true, state: { accountCreated: true } });
      } else {
        await api.post("/auth/register", { email });
        setSent(true);
      }
    } catch (requestError) {
      const detail = requestError.response?.data?.detail;
      setError(typeof detail === "string" ? detail : "Couldn't complete signup. Please try again.");
    } finally {
      setPending(false);
    }
  }

  return (
    <div className="auth-page-split">
      <div className="auth-image-panel">
        <div className="auth-logo-mark">Ledger</div>
      </div>

      <div className="auth-form-panel">
        <div className="auth-form-inner">
          <div className="auth-animate" style={{ animationDelay: "0.05s" }}>
            <h1 className="auth-heading">{verify ? "Finish creating your account" : "Create your account"}</h1>
            {!verify && !sent && <p className="auth-subtitle-lg">Enter your email to get a verification link.</p>}
          </div>

          {sent && <p role="status">If this address is available, check your inbox for a link that expires in 30 minutes. Check spam if it doesn’t arrive, or try again after five minutes.</p>}
          {invalidLink && <p role="alert">This verification link is invalid.</p>}
          {!sent && !invalidLink && <form onSubmit={handleSubmit}>
            {verify && <div className="auth-field auth-animate" style={{ animationDelay: "0.12s" }}>
              <label htmlFor="username">Username</label>
              <input
                id="username"
                autoComplete="username"
                maxLength={225}
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
              />
            </div>}

            {!verify && <div className="auth-field auth-animate" style={{ animationDelay: "0.19s" }}>
              <label htmlFor="email">Email</label>
              <input
                id="email"
                type="email"
                autoComplete="email"
                maxLength={225}
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>}

            {verify && <div className="auth-field auth-animate" style={{ animationDelay: "0.26s" }}>
              <label htmlFor="password">Password</label>
              <div className="password-field-wrap">
                <input
                  id="password"
                  type={showPassword ? "text" : "password"}
                  autoComplete="new-password"
                  minLength={8}
                  pattern={".*[\\x21-\\x2f\\x3a-\\x40\\x5b-\\x60\\x7b-\\x7e].*"}
                  title="Include at least one special character, such as !, @, or #."
                  aria-describedby="signup-password-help"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />
                <button
                  type="button"
                  className="password-toggle-btn"
                  onClick={() => setShowPassword((v) => !v)}
                  aria-label={showPassword ? "Hide password" : "Show password"}
                >
                  {showPassword ? <EyeOffIcon /> : <EyeIcon />}
                </button>
              </div>
              <small id="signup-password-help">Use 8 to 128 characters and include a special character like !, @, or #.</small>
            </div>}

            {error && (
              <p role="alert" className="form-error auth-animate" style={{ animationDelay: "0.32s" }}>{error}</p>
            )}

            <button type="submit" disabled={pending} className="auth-submit-btn auth-animate" style={{ animationDelay: "0.34s" }}>
              {pending ? "Please wait…" : verify ? "Create account" : "Send verification link"}
            </button>
          </form>}

          {(sent || verify) && (
            <p className="auth-footer-text">
              {verify ? <Link to="/register">Request a new verification link</Link> : (
                <button type="button" className="auth-submit-btn" onClick={() => setSent(false)}>Back to email entry</button>
              )}
            </p>
          )}

          <p className="auth-footer-text auth-animate" style={{ animationDelay: "0.42s" }}>
            Already have an account? <Link to="/login">Sign in</Link>
          </p>
        </div>
      </div>
    </div>
  );
}
