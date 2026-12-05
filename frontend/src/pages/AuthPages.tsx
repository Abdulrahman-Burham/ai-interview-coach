import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { BrainCircuit, Loader2 } from "lucide-react";
import { useAuth } from "@/contexts/AuthContext";
import { useToast } from "@/contexts/ToastContext";
import { useLanguage } from "@/i18n/LanguageContext";
import { PublicNavbar } from "@/components/layout/AppLayout";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import api from "@/services/api";

export const LoginPage: React.FC = () => {
  const { t } = useLanguage();
  const { login } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await login(email, password);
      showToast("Signed in successfully!", "success");
      navigate("/dashboard");
    } catch (err: any) {
      showToast(err.response?.data?.detail || "Invalid credentials", "error");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-background">
      <PublicNavbar />
      <div className="flex items-center justify-center px-4 py-16">
        <Card className="w-full max-w-md glass-panel">
          <CardHeader className="text-center">
            <div className="mx-auto mb-2 flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-br from-blue-600 to-purple-600 text-white">
              <BrainCircuit className="h-6 w-6" />
            </div>
            <CardTitle>{t.auth.loginTitle}</CardTitle>
            <CardDescription>{t.auth.loginSubtitle}</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="space-y-1.5">
                <label className="text-xs font-medium">{t.auth.email}</label>
                <Input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="student@university.edu"
                />
              </div>
              <div className="space-y-1.5">
                <label className="text-xs font-medium">{t.auth.password}</label>
                <Input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                />
              </div>
              <div className="flex justify-end">
                <Link to="/forgot-password" className="text-xs text-blue-400 hover:underline">
                  {t.auth.forgotLink}
                </Link>
              </div>
              <Button type="submit" className="w-full" disabled={submitting}>
                {submitting && <Loader2 className="h-4 w-4 animate-spin" />}
                <span>{t.auth.signIn}</span>
              </Button>
              <p className="text-center text-xs text-muted-foreground">
                Don&apos;t have an account?{" "}
                <Link to="/register" className="text-blue-400 hover:underline">
                  {t.auth.signUp}
                </Link>
              </p>
            </form>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export const RegisterPage: React.FC = () => {
  const { t, language } = useLanguage();
  const { register } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();

  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [prefLang, setPrefLang] = useState<"en" | "ar">(language);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await register({
        full_name: fullName,
        email,
        password,
        preferred_language: prefLang,
      });
      showToast("Account created!", "success");
      navigate("/dashboard");
    } catch (err: any) {
      showToast(err.response?.data?.detail || "Registration failed", "error");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-background">
      <PublicNavbar />
      <div className="flex items-center justify-center px-4 py-16">
        <Card className="w-full max-w-md glass-panel">
          <CardHeader className="text-center">
            <CardTitle>{t.auth.registerTitle}</CardTitle>
            <CardDescription>{t.auth.registerSubtitle}</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="space-y-1.5">
                <label className="text-xs font-medium">{t.auth.fullName}</label>
                <Input
                  required
                  minLength={2}
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="Sara Al-Mansoor"
                />
              </div>
              <div className="space-y-1.5">
                <label className="text-xs font-medium">{t.auth.email}</label>
                <Input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="sara@university.edu"
                />
              </div>
              <div className="space-y-1.5">
                <label className="text-xs font-medium">{t.auth.password}</label>
                <Input
                  type="password"
                  required
                  minLength={8}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Minimum 8 characters"
                />
              </div>
              <div className="space-y-1.5">
                <label className="text-xs font-medium">{t.auth.language}</label>
                <select
                  value={prefLang}
                  onChange={(e) => setPrefLang(e.target.value as "en" | "ar")}
                  className="flex h-10 w-full rounded-lg border border-input bg-background px-3 text-sm"
                >
                  <option value="en">English</option>
                  <option value="ar">العربية (Arabic)</option>
                </select>
              </div>
              <Button type="submit" className="w-full" disabled={submitting}>
                {submitting && <Loader2 className="h-4 w-4 animate-spin" />}
                <span>{t.auth.signUp}</span>
              </Button>
              <p className="text-center text-xs text-muted-foreground">
                Already registered?{" "}
                <Link to="/login" className="text-blue-400 hover:underline">
                  {t.auth.signIn}
                </Link>
              </p>
            </form>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export const ForgotPasswordPage: React.FC = () => {
  const { t } = useLanguage();
  const { showToast } = useToast();
  const [email, setEmail] = useState("");
  const [sent, setSent] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await api.post<{ message: string }>("/auth/forgot-password", { email });
      setSent(true);
      showToast(res.data.message, "info");
    } catch {
      showToast("Could not process request", "error");
    }
  };

  return (
    <div className="min-h-screen bg-background">
      <PublicNavbar />
      <div className="flex items-center justify-center px-4 py-16">
        <Card className="w-full max-w-md glass-panel">
          <CardHeader>
            <CardTitle>{t.auth.forgotTitle}</CardTitle>
            <CardDescription>Enter your email to receive reset guidance.</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4">
              <Input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="student@university.edu"
              />
              <Button type="submit" className="w-full">
                {t.auth.sendReset}
              </Button>
              {sent && (
                <p className="text-xs text-emerald-400">
                  Request logged. In local academic deployments, update password or contact lab admin.
                </p>
              )}
              <div className="text-center">
                <Link to="/login" className="text-xs text-blue-400 hover:underline">
                  Back to {t.auth.signIn}
                </Link>
              </div>
            </form>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};
