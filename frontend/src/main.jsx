import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import { ClerkProvider } from "@clerk/react";
import App from "./App.jsx";
import "./index.css";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    {import.meta.env.VITE_CLERK_PUBLISHABLE_KEY ? (
      <ClerkProvider
        publishableKey={import.meta.env.VITE_CLERK_PUBLISHABLE_KEY}
        signInUrl="/login"
        signUpUrl="/register"
        afterSignOutUrl="/login"
      >
        <BrowserRouter>
          <App />
        </BrowserRouter>
      </ClerkProvider>
    ) : (
      <p role="alert">Set VITE_CLERK_PUBLISHABLE_KEY to enable sign-in.</p>
    )}
  </StrictMode>
);
