import React, { useEffect, useState } from "react";
import { Save, Trash2 } from "lucide-react";
import api from "@/services/api";
import { useAuth } from "@/contexts/AuthContext";
import { useToast } from "@/contexts/ToastContext";
import { useLanguage } from "@/i18n/LanguageContext";
import { AppLayout } from "@/components/layout/AppLayout";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Textarea } from "@/components/ui/input";

export const ProfileSettingsPage: React.FC = () => {
  const { user, refreshUser } = useAuth();
  const { setLanguage } = useLanguage();
  const { showToast } = useToast();

  const [fullName, setFullName] = useState("");
  const [headline, setHeadline] = useState("");
  const [university, setUniversity] = useState("");
  const [targetRole, setTargetRole] = useState("");
  const [bio, setBio] = useState("");
  const [prefLang, setPrefLang] = useState<"en" | "ar">("en");
  const [retentionDays, setRetentionDays] = useState(30);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (user) {
      setFullName(user.full_name);
      setPrefLang(user.preferred_language);
      setHeadline(user.profile?.headline || "");
      setUniversity(user.profile?.university || "");
      setTargetRole(user.profile?.target_role || "");
      setBio(user.profile?.bio || "");
      setRetentionDays(user.profile?.data_retention_days || 30);
    }
  }, [user]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await api.put("/users/profile", {
        full_name: fullName,
        preferred_language: prefLang,
        headline,
        university,
        target_role: targetRole,
        bio,
        data_retention_days: retentionDays,
      });
      setLanguage(prefLang);
      await refreshUser();
      showToast("Settings saved!", "success");
    } catch {
      showToast("Failed to save settings", "error");
    } finally {
      setSaving(false);
    }
  };

  const handlePurgeData = async () => {
    await api.delete("/users/data");
    showToast("All uploaded CVs and interview history deleted.", "info");
  };

  return (
    <AppLayout>
      <div className="max-w-3xl mx-auto space-y-6">
        <h1 className="text-2xl font-bold">Profile & Privacy Settings</h1>

        <Card>
          <CardHeader>
            <CardTitle className="text-base">Candidate Profile</CardTitle>
            <CardDescription>Manage your personal details, language, and retention preferences.</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSave} className="space-y-4">
              <div className="grid gap-4 sm:grid-cols-2">
                <div className="space-y-1.5">
                  <label className="text-xs font-medium">Full Name</label>
                  <Input value={fullName} onChange={(e) => setFullName(e.target.value)} required />
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs font-medium">Preferred Language</label>
                  <select
                    value={prefLang}
                    onChange={(e) => setPrefLang(e.target.value as "en" | "ar")}
                    className="flex h-10 w-full rounded-lg border border-input bg-background px-3 text-sm"
                  >
                    <option value="en">English</option>
                    <option value="ar">العربية (Arabic)</option>
                  </select>
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs font-medium">Headline</label>
                  <Input value={headline} onChange={(e) => setHeadline(e.target.value)} placeholder="Senior AI Student" />
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs font-medium">University</label>
                  <Input value={university} onChange={(e) => setUniversity(e.target.value)} placeholder="University Name" />
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs font-medium">Target Role Slug</label>
                  <Input value={targetRole} onChange={(e) => setTargetRole(e.target.value)} placeholder="ai-ml-engineer" />
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs font-medium">Data Retention Window (days)</label>
                  <Input
                    type="number"
                    min={1}
                    max={365}
                    value={retentionDays}
                    onChange={(e) => setRetentionDays(Number(e.target.value))}
                  />
                </div>
              </div>
              <div className="space-y-1.5">
                <label className="text-xs font-medium">Bio</label>
                <Textarea value={bio} onChange={(e) => setBio(e.target.value)} placeholder="Short career bio..." />
              </div>
              <Button type="submit" disabled={saving}>
                <Save className="h-4 w-4" />
                <span>Save Settings</span>
              </Button>
            </form>
          </CardContent>
        </Card>

        <Card className="border-red-500/30">
          <CardHeader>
            <CardTitle className="text-base text-red-400">Data Privacy & Deletion</CardTitle>
            <CardDescription>
              Permanently remove all your uploaded CV PDFs, extracted skills, and interview reports.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button variant="destructive" size="sm" onClick={() => void handlePurgeData()}>
              <Trash2 className="h-4 w-4" />
              <span>Delete My CVs & Interview Data</span>
            </Button>
          </CardContent>
        </Card>
      </div>
    </AppLayout>
  );
};
