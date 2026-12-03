import { SignIn, SignUp } from "@clerk/react";

export default function AuthPage({ signUp = false }) {
  return (
    <div className="auth-page-split">
      <div className="auth-image-panel">
        <div className="auth-logo-mark">Ledger</div>
      </div>
      <main className="auth-form-panel">
        {signUp
          ? <SignUp routing="hash" signInUrl="/login" />
          : <SignIn routing="hash" signUpUrl="/register" />}
      </main>
    </div>
  );
}
