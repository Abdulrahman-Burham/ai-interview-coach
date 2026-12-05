import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "@/services/api";
import { useLanguage } from "@/i18n/LanguageContext";
import { AppLayout } from "@/components/layout/AppLayout";
import { ProgressTrendChart } from "@/components/charts/Charts";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { InterviewSessionSummary } from "@/types";

export const InterviewHistoryPage: React.FC = () => {
  const { t } = useLanguage();
  const [sessions, setSessions] = useState<InterviewSessionSummary[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const res = await api.get<InterviewSessionSummary[]>("/interviews/");
        setSessions(res.data);
      } finally {
        setLoading(false);
      }
    };
    void load();
  }, []);

  const trendData = sessions
    .filter((s) => s.overall_score != null)
    .reverse()
    .map((s, idx) => ({
      label: `#${idx + 1} ${s.job_role_name.slice(0, 12)}`,
      overall: s.overall_score || 0,
    }));

  return (
    <AppLayout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">{t.nav.history}</h1>
          <Link to="/setup">
            <Button size="sm">{t.dashboard.startInterview}</Button>
          </Link>
        </div>

        {trendData.length > 0 && (
          <Card>
            <CardHeader>
              <CardTitle className="text-base">{t.dashboard.performanceTrend}</CardTitle>
            </CardHeader>
            <CardContent>
              <ProgressTrendChart data={trendData} />
            </CardContent>
          </Card>
        )}

        <Card>
          <CardHeader>
            <CardTitle className="text-base">All Interview Sessions</CardTitle>
          </CardHeader>
          <CardContent>
            {loading ? (
              <p className="text-sm text-muted-foreground">{t.common.loading}</p>
            ) : sessions.length === 0 ? (
              <p className="text-sm text-muted-foreground">{t.dashboard.noInterviews}</p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-border text-xs text-muted-foreground text-start">
                      <th className="py-2 text-start">Session</th>
                      <th className="py-2 text-start">Language</th>
                      <th className="py-2 text-start">Difficulty</th>
                      <th className="py-2 text-start">Status</th>
                      <th className="py-2 text-start">Score</th>
                      <th className="py-2 text-end">Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {sessions.map((s) => (
                      <tr key={s.id} className="border-b border-border/50">
                        <td className="py-3 font-medium">{s.title}</td>
                        <td className="py-3 uppercase text-xs">{s.language}</td>
                        <td className="py-3 capitalize text-xs">{s.difficulty}</td>
                        <td className="py-3">
                          <Badge variant={s.status === "completed" ? "success" : "warning"}>
                            {s.status}
                          </Badge>
                        </td>
                        <td className="py-3 font-semibold">
                          {s.overall_score != null ? `${s.overall_score}/100` : "—"}
                        </td>
                        <td className="py-3 text-end">
                          <Link to={s.status === "completed" ? `/results/${s.id}` : `/interview/${s.id}`}>
                            <Button size="sm" variant="outline">
                              {s.status === "completed" ? t.common.viewReport : t.common.continueInterview}
                            </Button>
                          </Link>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </AppLayout>
  );
};
