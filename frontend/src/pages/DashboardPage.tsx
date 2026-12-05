import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Award, CheckCircle2, FileText, PlayCircle, TrendingUp } from "lucide-react";
import api from "@/services/api";
import { useAuth } from "@/contexts/AuthContext";
import { useLanguage } from "@/i18n/LanguageContext";
import { AppLayout } from "@/components/layout/AppLayout";
import { ProgressTrendChart } from "@/components/charts/Charts";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { CVListItem, InterviewSessionSummary } from "@/types";

export const DashboardPage: React.FC = () => {
  const { user } = useAuth();
  const { t } = useLanguage();
  const [sessions, setSessions] = useState<InterviewSessionSummary[]>([]);
  const [cvs, setCvs] = useState<CVListItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const [sRes, cRes] = await Promise.all([
          api.get<InterviewSessionSummary[]>("/interviews/"),
          api.get<CVListItem[]>("/cv/"),
        ]);
        setSessions(sRes.data);
        setCvs(cRes.data);
      } finally {
        setLoading(false);
      }
    };
    void load();
  }, []);

  const completed = sessions.filter((s) => s.status === "completed" && s.overall_score != null);
  const avgScore =
    completed.length > 0
      ? (completed.reduce((acc, s) => acc + (s.overall_score || 0), 0) / completed.length).toFixed(1)
      : "—";

  const chartData = [...completed]
    .reverse()
    .map((s, idx) => ({
      label: `#${idx + 1} ${s.job_role_name.slice(0, 14)}`,
      overall: s.overall_score || 0,
    }));

  return (
    <AppLayout>
      <div className="space-y-6">
        {/* Welcome Banner */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl sm:text-3xl font-bold">
              {t.dashboard.welcome}, {user?.full_name}
            </h1>
            <p className="text-sm text-muted-foreground mt-1">{t.dashboard.subtitle}</p>
          </div>
          <div className="flex gap-3">
            <Link to="/cv">
              <Button variant="outline">{t.dashboard.uploadCv}</Button>
            </Link>
            <Link to="/setup">
              <Button>
                <PlayCircle className="h-4 w-4" />
                <span>{t.dashboard.startInterview}</span>
              </Button>
            </Link>
          </div>
        </div>

        {/* KPI Grid */}
        {loading ? (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {[1, 2, 3, 4].map((i) => (
              <Skeleton key={i} className="h-28" />
            ))}
          </div>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <Card>
              <CardContent className="p-5 flex items-center justify-between">
                <div>
                  <p className="text-xs text-muted-foreground">{t.dashboard.totalSessions}</p>
                  <p className="text-2xl font-bold mt-1">{sessions.length}</p>
                </div>
                <PlayCircle className="h-8 w-8 text-blue-400/80" />
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-5 flex items-center justify-between">
                <div>
                  <p className="text-xs text-muted-foreground">{t.dashboard.completedSessions}</p>
                  <p className="text-2xl font-bold mt-1">{completed.length}</p>
                </div>
                <CheckCircle2 className="h-8 w-8 text-emerald-400/80" />
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-5 flex items-center justify-between">
                <div>
                  <p className="text-xs text-muted-foreground">{t.dashboard.averageScore}</p>
                  <p className="text-2xl font-bold mt-1">{avgScore}</p>
                </div>
                <Award className="h-8 w-8 text-purple-400/80" />
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-5 flex items-center justify-between">
                <div>
                  <p className="text-xs text-muted-foreground">{t.dashboard.uploadedCvs}</p>
                  <p className="text-2xl font-bold mt-1">{cvs.length}</p>
                </div>
                <FileText className="h-8 w-8 text-indigo-400/80" />
              </CardContent>
            </Card>
          </div>
        )}

        {/* Charts + Recent Sessions */}
        <div className="grid gap-6 lg:grid-cols-5">
          <Card className="lg:col-span-3">
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <TrendingUp className="h-4 w-4 text-blue-400" />
                <span>{t.dashboard.performanceTrend}</span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              {chartData.length > 0 ? (
                <ProgressTrendChart data={chartData} />
              ) : (
                <div className="h-64 flex items-center justify-center text-sm text-muted-foreground">
                  {t.dashboard.noInterviews}
                </div>
              )}
            </CardContent>
          </Card>

          <Card className="lg:col-span-2">
            <CardHeader>
              <CardTitle className="text-base">{t.dashboard.recentInterviews}</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {sessions.length === 0 ? (
                <p className="text-sm text-muted-foreground">{t.dashboard.noInterviews}</p>
              ) : (
                sessions.slice(0, 5).map((s) => (
                  <div
                    key={s.id}
                    className="flex items-center justify-between rounded-lg border border-border/60 p-3"
                  >
                    <div className="min-w-0">
                      <p className="truncate text-sm font-medium">{s.job_role_name}</p>
                      <p className="text-xs text-muted-foreground">
                        {s.difficulty} · {s.language.toUpperCase()}
                      </p>
                    </div>
                    <div className="flex items-center gap-2">
                      {s.overall_score != null && (
                        <Badge variant="success">{s.overall_score}/100</Badge>
                      )}
                      <Link
                        to={s.status === "completed" ? `/results/${s.id}` : `/interview/${s.id}`}
                      >
                        <Button size="sm" variant="ghost">
                          {s.status === "completed" ? t.common.viewReport : t.common.continueInterview}
                        </Button>
                      </Link>
                    </div>
                  </div>
                ))
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </AppLayout>
  );
};
