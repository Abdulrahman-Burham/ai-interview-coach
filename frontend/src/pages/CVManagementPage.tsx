import React, { useEffect, useState } from "react";
import { FileUp, Loader2, Trash2, CheckCircle2, AlertTriangle } from "lucide-react";
import api from "@/services/api";
import { useToast } from "@/contexts/ToastContext";
import { useLanguage } from "@/i18n/LanguageContext";
import { AppLayout } from "@/components/layout/AppLayout";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { CVAnalysis, CVListItem, JobRole } from "@/types";

export const CVManagementPage: React.FC = () => {
  const { t, language } = useLanguage();
  const { showToast } = useToast();

  const [cvs, setCvs] = useState<CVListItem[]>([]);
  const [roles, setRoles] = useState<JobRole[]>([]);
  const [selectedRoleSlug, setSelectedRoleSlug] = useState<string>("ai-ml-engineer");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [activeAnalysis, setActiveAnalysis] = useState<CVAnalysis | null>(null);

  const loadData = async () => {
    const [cvRes, roleRes] = await Promise.all([
      api.get<CVListItem[]>("/cv/"),
      api.get<JobRole[]>("/job-roles/"),
    ]);
    setCvs(cvRes.data);
    setRoles(roleRes.data);
    if (cvRes.data.length > 0 && !activeAnalysis) {
      const detail = await api.get<CVAnalysis>(`/cv/${cvRes.data[0].id}/analysis`);
      setActiveAnalysis(detail.data);
    }
  };

  useEffect(() => {
    void loadData();
  }, []);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedFile) {
      showToast("Please select a PDF file first.", "error");
      return;
    }
    setUploading(true);
    try {
      const formData = new FormData();
      formData.append("file", selectedFile);
      formData.append("target_role_slug", selectedRoleSlug);
      const res = await api.post<CVAnalysis>("/cv/upload", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setActiveAnalysis(res.data);
      setSelectedFile(null);
      showToast("CV parsed and analyzed successfully!", "success");
      await loadData();
    } catch (err: any) {
      showToast(err.response?.data?.detail || "CV upload failed", "error");
    } finally {
      setUploading(false);
    }
  };

  const handleSelectCV = async (cvId: number) => {
    const res = await api.get<CVAnalysis>(`/cv/${cvId}/analysis`);
    setActiveAnalysis(res.data);
  };

  const handleCompareRole = async (roleSlug: string) => {
    setSelectedRoleSlug(roleSlug);
    if (!activeAnalysis) return;
    const res = await api.post<CVAnalysis>(`/cv/${activeAnalysis.id}/compare`, {
      job_role_slug: roleSlug,
    });
    setActiveAnalysis(res.data);
    showToast("Updated skill gap comparison.", "info");
  };

  const handleDelete = async (cvId: number) => {
    await api.delete(`/cv/${cvId}`);
    showToast("CV deleted.", "info");
    if (activeAnalysis?.id === cvId) setActiveAnalysis(null);
    await loadData();
  };

  return (
    <AppLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold">{t.cv.title}</h1>
          <p className="text-sm text-muted-foreground mt-1">{t.cv.subtitle}</p>
        </div>

        <div className="grid gap-6 lg:grid-cols-3">
          {/* Upload Panel */}
          <Card className="lg:col-span-1">
            <CardHeader>
              <CardTitle className="text-base">{t.cv.uploadBtn}</CardTitle>
              <CardDescription>{t.cv.dropzone}</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <form onSubmit={handleUpload} className="space-y-4">
                <label className="flex flex-col items-center justify-center rounded-xl border-2 border-dashed border-border/80 p-6 text-center cursor-pointer hover:border-blue-500/60 transition-colors">
                  <FileUp className="h-8 w-8 text-blue-400 mb-2" />
                  <span className="text-xs font-medium">
                    {selectedFile ? selectedFile.name : "Choose .pdf CV file"}
                  </span>
                  <input
                    type="file"
                    accept="application/pdf,.pdf"
                    className="hidden"
                    onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
                  />
                </label>

                <div className="space-y-1.5">
                  <label className="text-xs font-medium">{t.cv.targetRole}</label>
                  <select
                    value={selectedRoleSlug}
                    onChange={(e) => void handleCompareRole(e.target.value)}
                    className="flex h-10 w-full rounded-lg border border-input bg-background px-3 text-sm"
                  >
                    {roles.map((r) => (
                      <option key={r.slug} value={r.slug}>
                        {language === "ar" ? r.title_ar : r.title_en}
                      </option>
                    ))}
                  </select>
                </div>

                <Button type="submit" className="w-full" disabled={uploading}>
                  {uploading && <Loader2 className="h-4 w-4 animate-spin" />}
                  <span>{t.cv.uploadBtn}</span>
                </Button>
              </form>

              {/* Saved CVs list */}
              <div className="pt-4 border-t border-border/60 space-y-2">
                <p className="text-xs font-semibold text-muted-foreground uppercase">
                  Saved CVs ({cvs.length})
                </p>
                {cvs.map((cv) => (
                  <div
                    key={cv.id}
                    className={`flex items-center justify-between rounded-lg border p-2.5 text-xs cursor-pointer ${
                      activeAnalysis?.id === cv.id ? "border-blue-500 bg-blue-500/10" : "border-border/60"
                    }`}
                    onClick={() => void handleSelectCV(cv.id)}
                  >
                    <div className="min-w-0">
                      <p className="truncate font-medium">{cv.filename}</p>
                      <p className="text-muted-foreground">{cv.skill_count} skills</p>
                    </div>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        void handleDelete(cv.id);
                      }}
                      className="text-muted-foreground hover:text-red-400 p-1"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Analysis Results Panel */}
          <div className="lg:col-span-2 space-y-6">
            {!activeAnalysis ? (
              <Card>
                <CardContent className="p-12 text-center text-sm text-muted-foreground">
                  Upload a PDF CV to inspect extracted skills, experience, and job role alignment.
                </CardContent>
              </Card>
            ) : (
              <>
                {/* Candidate Overview & Role Match */}
                <Card>
                  <CardHeader className="flex flex-row items-start justify-between">
                    <div>
                      <CardTitle>{activeAnalysis.candidate_name || activeAnalysis.filename}</CardTitle>
                      <CardDescription>{activeAnalysis.email || "Email not listed"}</CardDescription>
                    </div>
                    <Badge variant="purple">Mode: {activeAnalysis.analysis_mode}</Badge>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    {activeAnalysis.summary && (
                      <p className="text-sm text-muted-foreground">{activeAnalysis.summary}</p>
                    )}

                    {activeAnalysis.skill_match?.match_score != null && (
                      <div className="rounded-xl border border-border/70 p-4 space-y-3 bg-secondary/20">
                        <div className="flex items-center justify-between">
                          <span className="text-sm font-semibold">
                            {t.cv.roleMatch}: {activeAnalysis.skill_match.job_role_title}
                          </span>
                          <span className="text-lg font-bold text-blue-400">
                            {activeAnalysis.skill_match.match_score}%
                          </span>
                        </div>
                        <Progress value={activeAnalysis.skill_match.match_score} />
                        <div className="grid gap-3 sm:grid-cols-2 pt-1 text-xs">
                          <div>
                            <p className="font-medium text-emerald-400 mb-1 flex items-center gap-1">
                              <CheckCircle2 className="h-3.5 w-3.5" /> Matched Required Skills
                            </p>
                            <div className="flex flex-wrap gap-1.5">
                              {(activeAnalysis.skill_match.matched_required_skills || []).map((s) => (
                                <Badge key={s} variant="success">{s}</Badge>
                              ))}
                            </div>
                          </div>
                          <div>
                            <p className="font-medium text-amber-400 mb-1 flex items-center gap-1">
                              <AlertTriangle className="h-3.5 w-3.5" /> {t.cv.missingSkills}
                            </p>
                            <div className="flex flex-wrap gap-1.5">
                              {(activeAnalysis.skill_match.missing_required_skills || []).map((s) => (
                                <Badge key={s} variant="warning">{s}</Badge>
                              ))}
                            </div>
                          </div>
                        </div>
                      </div>
                    )}
                  </CardContent>
                </Card>

                {/* Extracted Skills */}
                <Card>
                  <CardHeader>
                    <CardTitle className="text-base">{t.cv.extractedSkills}</CardTitle>
                  </CardHeader>
                  <CardContent className="flex flex-wrap gap-2">
                    {activeAnalysis.skills.map((sk) => (
                      <Badge key={sk.id} variant="default">
                        {sk.skill_name}
                      </Badge>
                    ))}
                  </CardContent>
                </Card>

                {/* Education, Experience, Projects */}
                <div className="grid gap-4 md:grid-cols-2">
                  <Card>
                    <CardHeader>
                      <CardTitle className="text-base">{t.cv.education}</CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-2 text-sm">
                      {activeAnalysis.education.length === 0 ? (
                        <p className="text-muted-foreground">None detected</p>
                      ) : (
                        activeAnalysis.education.map((edu, i) => (
                          <div key={i} className="border-b border-border/40 pb-2 last:border-none">
                            <p className="font-medium">{edu.institution_or_degree}</p>
                            {edu.years && <p className="text-xs text-muted-foreground">{edu.years}</p>}
                          </div>
                        ))
                      )}
                    </CardContent>
                  </Card>

                  <Card>
                    <CardHeader>
                      <CardTitle className="text-base">{t.cv.experience}</CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-3 text-sm">
                      {activeAnalysis.experience.length === 0 ? (
                        <p className="text-muted-foreground">None detected</p>
                      ) : (
                        activeAnalysis.experience.map((exp, i) => (
                          <div key={i}>
                            <p className="font-medium">{exp.role_and_org}</p>
                            <ul className="list-disc ps-4 text-xs text-muted-foreground mt-1 space-y-0.5">
                              {(exp.highlights || []).slice(0, 3).map((h, j) => (
                                <li key={j}>{h}</li>
                              ))}
                            </ul>
                          </div>
                        ))
                      )}
                    </CardContent>
                  </Card>
                </div>

                <Card>
                  <CardHeader>
                    <CardTitle className="text-base">{t.cv.projects}</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-2 text-sm">
                    {activeAnalysis.projects.length === 0 ? (
                      <p className="text-muted-foreground">None detected</p>
                    ) : (
                      activeAnalysis.projects.map((p, i) => (
                        <div key={i} className="rounded-lg bg-secondary/30 p-3">
                          <p className="font-semibold">{p.name}</p>
                          <p className="text-xs text-muted-foreground mt-0.5">{p.description}</p>
                        </div>
                      ))
                    )}
                  </CardContent>
                </Card>
              </>
            )}
          </div>
        </div>
      </div>
    </AppLayout>
  );
};
