import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Loader2, ShieldAlert, Sparkles } from "lucide-react";
import api from "@/services/api";
import { useToast } from "@/contexts/ToastContext";
import { useLanguage } from "@/i18n/LanguageContext";
import { AppLayout } from "@/components/layout/AppLayout";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { CVListItem, InterviewSessionDetail, JobRole, Language } from "@/types";

export const InterviewSetupPage: React.FC = () => {
  const { t, language } = useLanguage();
  const { showToast } = useToast();
  const navigate = useNavigate();

  const [roles, setRoles] = useState<JobRole[]>([]);
  const [cvs, setCvs] = useState<CVListItem[]>([]);
  const [roleSlug, setRoleSlug] = useState("ai-ml-engineer");
  const [cvId, setCvId] = useState<string>("");
  const [interviewLang, setInterviewLang] = useState<Language>(language);
  const [difficulty, setDifficulty] = useState<"easy" | "medium" | "hard">("medium");
  const [interviewType, setInterviewType] = useState<string>("mixed");
  const [numQuestions, setNumQuestions] = useState<number>(5);
  const [cameraConsent, setCameraConsent] = useState<boolean>(false);
  const [micConsent, setMicConsent] = useState<boolean>(false);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    const load = async () => {
      const [rRes, cRes] = await Promise.all([
        api.get<JobRole[]>("/job-roles/"),
        api.get<CVListItem[]>("/cv/"),
      ]);
      setRoles(rRes.data);
      setCvs(cRes.data);
      if (cRes.data.length > 0) setCvId(String(cRes.data[0].id));
    };
    void load();
  }, []);

  const handleLaunch = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      const res = await api.post<InterviewSessionDetail>("/interviews/", {
        job_role_slug: roleSlug,
        cv_id: cvId ? Number(cvId) : null,
        language: interviewLang,
        difficulty,
        interview_type: interviewType,
        num_questions: numQuestions,
        camera_enabled: cameraConsent,
        microphone_enabled: micConsent,
      });
      await api.post(`/interviews/${res.data.id}/start`, {
        camera_consent: cameraConsent,
        microphone_consent: micConsent,
      });
      showToast("Interview questions generated!", "success");
      navigate(`/interview/${res.data.id}`);
    } catch (err: any) {
      showToast(err.response?.data?.detail || "Could not create interview", "error");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AppLayout>
      <div className="max-w-3xl mx-auto space-y-6">
        <div>
          <h1 className="text-2xl font-bold">{t.setup.title}</h1>
          <p className="text-sm text-muted-foreground mt-1">{t.setup.subtitle}</p>
        </div>

        <Card className="glass-panel">
          <CardHeader>
            <CardTitle className="text-base flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-blue-400" />
              <span>Simulation Parameters</span>
            </CardTitle>
            <CardDescription>
              Questions are dynamically personalized to your selected role and CV skills.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleLaunch} className="space-y-5">
              <div className="grid gap-4 sm:grid-cols-2">
                <div className="space-y-1.5">
                  <label className="text-xs font-medium">{t.setup.roleLabel}</label>
                  <select
                    value={roleSlug}
                    onChange={(e) => setRoleSlug(e.target.value)}
                    className="flex h-10 w-full rounded-lg border border-input bg-background px-3 text-sm"
                  >
                    {roles.map((r) => (
                      <option key={r.slug} value={r.slug}>
                        {language === "ar" ? r.title_ar : r.title_en}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="space-y-1.5">
                  <label className="text-xs font-medium">{t.setup.cvLabel}</label>
                  <select
                    value={cvId}
                    onChange={(e) => setCvId(e.target.value)}
                    className="flex h-10 w-full rounded-lg border border-input bg-background px-3 text-sm"
                  >
                    <option value="">No CV (Role-based only)</option>
                    {cvs.map((c) => (
                      <option key={c.id} value={c.id}>
                        {c.filename} ({c.skill_count} skills)
                      </option>
                    ))}
                  </select>
                </div>

                <div className="space-y-1.5">
                  <label className="text-xs font-medium">{t.setup.langLabel}</label>
                  <select
                    value={interviewLang}
                    onChange={(e) => setInterviewLang(e.target.value as Language)}
                    className="flex h-10 w-full rounded-lg border border-input bg-background px-3 text-sm"
                  >
                    <option value="en">English</option>
                    <option value="ar">العربية (Arabic)</option>
                  </select>
                </div>

                <div className="space-y-1.5">
                  <label className="text-xs font-medium">{t.setup.diffLabel}</label>
                  <select
                    value={difficulty}
                    onChange={(e) => setDifficulty(e.target.value as "easy" | "medium" | "hard")}
                    className="flex h-10 w-full rounded-lg border border-input bg-background px-3 text-sm"
                  >
                    <option value="easy">Easy / Junior</option>
                    <option value="medium">Medium / Standard</option>
                    <option value="hard">Hard / Senior Architecture</option>
                  </select>
                </div>

                <div className="space-y-1.5">
                  <label className="text-xs font-medium">{t.setup.typeLabel}</label>
                  <select
                    value={interviewType}
                    onChange={(e) => setInterviewType(e.target.value)}
                    className="flex h-10 w-full rounded-lg border border-input bg-background px-3 text-sm"
                  >
                    <option value="mixed">Mixed (Technical + Behavioral + Situational + HR)</option>
                    <option value="technical">Technical Only</option>
                    <option value="behavioral">Behavioral (STAR)</option>
                    <option value="situational">Situational Scenarios</option>
                    <option value="hr">HR & Motivation</option>
                  </select>
                </div>

                <div className="space-y-1.5">
                  <label className="text-xs font-medium">{t.setup.countLabel}: {numQuestions}</label>
                  <input
                    type="range"
                    min={2}
                    max={10}
                    value={numQuestions}
                    onChange={(e) => setNumQuestions(Number(e.target.value))}
                    className="w-full accent-blue-500 mt-2"
                  />
                </div>
              </div>

              {/* Privacy & Consent Section */}
              <div className="rounded-xl border border-amber-500/30 bg-amber-500/5 p-4 space-y-3">
                <div className="flex items-center gap-2 text-sm font-semibold text-amber-400">
                  <ShieldAlert className="h-4 w-4" />
                  <span>{t.setup.consentTitle}</span>
                </div>
                <label className="flex items-start gap-3 text-xs leading-relaxed cursor-pointer">
                  <input
                    type="checkbox"
                    checked={cameraConsent}
                    onChange={(e) => setCameraConsent(e.target.checked)}
                    className="mt-0.5 rounded"
                  />
                  <span>{t.setup.cameraConsent}</span>
                </label>
                <label className="flex items-start gap-3 text-xs leading-relaxed cursor-pointer">
                  <input
                    type="checkbox"
                    checked={micConsent}
                    onChange={(e) => setMicConsent(e.target.checked)}
                    className="mt-0.5 rounded"
                  />
                  <span>{t.setup.micConsent}</span>
                </label>
              </div>

              <Button type="submit" size="lg" className="w-full" disabled={submitting}>
                {submitting && <Loader2 className="h-4 w-4 animate-spin" />}
                <span>{t.setup.launchBtn}</span>
              </Button>
            </form>
          </CardContent>
        </Card>
      </div>
    </AppLayout>
  );
};
