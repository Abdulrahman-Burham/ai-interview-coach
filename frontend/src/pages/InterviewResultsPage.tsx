import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { BookOpen, CheckCircle2, Download, Info, Lightbulb, AlertCircle } from "lucide-react";
import api from "@/services/api";
import { useLanguage } from "@/i18n/LanguageContext";
import { AppLayout } from "@/components/layout/AppLayout";
import { RadarScoreChart, ProgressTrendChart } from "@/components/charts/Charts";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { InterviewReport } from "@/types";

export const InterviewResultsPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const { t } = useLanguage();
  const [report, setReport] = useState<InterviewReport | null>(null);

  useEffect(() => {
    const load = async () => {
      const res = await api.get<InterviewReport>(`/reports/${id}`);
      setReport(res.data);
    };
    void load();
  }, [id]);

  const handleExport = async (format: "json" | "markdown") => {
    const res = await api.get(`/reports/${id}/export?format=${format}`, {
      responseType: "blob",
    });
    const url = window.URL.createObjectURL(new Blob([res.data]));
    const a = document.createElement("a");
    a.href = url;
    a.download = `interview_report_${id}.${format === "markdown" ? "md" : "json"}`;
    a.click();
    window.URL.revokeObjectURL(url);
  };

  if (!report) {
    return (
      <AppLayout>
        <div className="p-12 text-center text-muted-foreground">{t.common.loading}</div>
      </AppLayout>
    );
  }

  const radarData = [
    { metric: t.results.technicalScore, score: report.technical_score },
    { metric: t.results.relevanceScore, score: report.relevance_score },
    { metric: t.results.commScore, score: report.communication_score },
    { metric: t.results.speechScore, score: report.speech_score || report.communication_score },
    { metric: t.results.visualScore, score: report.visual_score || 70 },
  ];

  const comparisonData = [...report.previous_sessions_comparison]
    .reverse()
    .map((s, idx) => ({
      label: `#${idx + 1} (${s.overall_score})`,
      overall: s.overall_score,
    }));

  return (
    <AppLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-2xl font-bold">{t.results.title}</h1>
              <Badge variant={report.is_demo_mode ? "warning" : "success"}>
                {report.is_demo_mode ? t.common.demoModeBadge : t.common.llmModeBadge}
              </Badge>
            </div>
            <p className="text-sm text-muted-foreground mt-1">
              {report.job_role_name} · {report.difficulty} · {report.language.toUpperCase()}
            </p>
          </div>
          <div className="flex gap-2">
            <Button variant="outline" size="sm" onClick={() => void handleExport("json")}>
              <Download className="h-4 w-4" />
              <span>{t.results.exportJson}</span>
            </Button>
            <Button variant="outline" size="sm" onClick={() => void handleExport("markdown")}>
              <Download className="h-4 w-4" />
              <span>{t.results.exportMd}</span>
            </Button>
          </div>
        </div>

        {/* Top Scores */}
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-6">
          <Card className="lg:col-span-2 bg-gradient-to-br from-blue-600/20 to-purple-600/20 border-blue-500/30">
            <CardContent className="p-6">
              <p className="text-xs font-medium text-blue-300">{t.results.overallScore}</p>
              <p className="text-4xl font-extrabold mt-2">{report.overall_score}<span className="text-lg text-muted-foreground">/100</span></p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-5">
              <p className="text-xs text-muted-foreground">{t.results.technicalScore}</p>
              <p className="text-2xl font-bold mt-1">{report.technical_score}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-5">
              <p className="text-xs text-muted-foreground">{t.results.relevanceScore}</p>
              <p className="text-2xl font-bold mt-1">{report.relevance_score}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-5">
              <p className="text-xs text-muted-foreground">{t.results.commScore}</p>
              <p className="text-2xl font-bold mt-1">{report.communication_score}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-5">
              <p className="text-xs text-muted-foreground">{t.results.speechScore}</p>
              <p className="text-2xl font-bold mt-1">{report.speech_score}</p>
            </CardContent>
          </Card>
        </div>

        {/* Charts */}
        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Multimodal Competency Radar</CardTitle>
            </CardHeader>
            <CardContent>
              <RadarScoreChart data={radarData} />
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Session Comparison</CardTitle>
            </CardHeader>
            <CardContent>
              <ProgressTrendChart data={comparisonData} />
            </CardContent>
          </Card>
        </div>

        {/* Measured Metrics vs AI Subjective Assessment */}
        <Card className="border-blue-500/30">
          <CardHeader>
            <CardTitle className="text-base flex items-center gap-2">
              <Info className="h-4 w-4 text-blue-400" />
              <span>{t.results.measuredVsAi}</span>
            </CardTitle>
            <CardDescription>
              Direct sensor/text counts are strictly separated from AI coaching estimates.
            </CardDescription>
          </CardHeader>
          <CardContent className="grid gap-6 md:grid-cols-2 text-sm">
            <div className="rounded-xl bg-secondary/30 p-4 space-y-2">
              <p className="font-semibold text-blue-400">Directly Measured Metrics</p>
              <ul className="space-y-1 text-xs">
                <li>Questions Answered: <strong>{String(report.measured_metrics_summary.questions_answered ?? 0)}</strong> / {String(report.measured_metrics_summary.total_questions ?? 0)}</li>
                <li>Total Words: <strong>{String(report.measured_metrics_summary.total_words_written_or_spoken ?? 0)}</strong></li>
                <li>Avg Speaking Rate: <strong>{String(report.measured_metrics_summary.avg_speaking_rate_wpm ?? 0)} WPM</strong></li>
                <li>Filler Words Detected: <strong>{String(report.measured_metrics_summary.total_filler_words ?? 0)}</strong></li>
                <li>Avg Face Presence Ratio: <strong>{String(report.measured_metrics_summary.avg_face_presence_ratio ?? 0)}</strong></li>
              </ul>
            </div>
            <div className="rounded-xl bg-secondary/30 p-4 space-y-2">
              <p className="font-semibold text-purple-400">AI Subjective Coaching Assessment</p>
              <p className="text-xs text-muted-foreground leading-relaxed">
                {report.subjective_assessment_summary}
              </p>
            </div>
          </CardContent>
        </Card>

        {/* Strengths, Weaknesses, Recommendations */}
        <div className="grid gap-6 md:grid-cols-3">
          <Card>
            <CardHeader>
              <CardTitle className="text-base flex items-center gap-2 text-emerald-400">
                <CheckCircle2 className="h-4 w-4" />
                <span>{t.results.strengths}</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-xs">
              {report.strengths.map((s, i) => (
                <p key={i} className="rounded-lg bg-emerald-500/10 p-2.5">{s}</p>
              ))}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-base flex items-center gap-2 text-amber-400">
                <AlertCircle className="h-4 w-4" />
                <span>{t.results.weaknesses}</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-xs">
              {report.weaknesses.map((w, i) => (
                <p key={i} className="rounded-lg bg-amber-500/10 p-2.5">{w}</p>
              ))}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-base flex items-center gap-2 text-blue-400">
                <Lightbulb className="h-4 w-4" />
                <span>{t.results.recommendations}</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-xs">
              {report.recommendations.map((r, i) => (
                <p key={i} className="rounded-lg bg-blue-500/10 p-2.5">{r}</p>
              ))}
            </CardContent>
          </Card>
        </div>

        {/* Question-by-question breakdown */}
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Question-by-Question Evaluation</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {report.question_breakdown.map((q) => (
              <div key={q.question_id} className="rounded-xl border border-border/70 p-4 space-y-2">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <Badge variant="default">Q{q.order_index}</Badge>
                    <Badge variant="outline">{q.question_type}</Badge>
                  </div>
                  {q.evaluation && <Badge variant="success">{q.evaluation.score}/100</Badge>}
                </div>
                <p className="font-medium text-sm">{q.question_text}</p>
                <p className="text-xs text-muted-foreground bg-secondary/40 rounded-lg p-3">
                  <strong>Answer:</strong> {q.answer_text || "Not answered"}
                </p>
                {q.evaluation && (
                  <p className="text-xs text-blue-300">{q.evaluation.feedback}</p>
                )}
              </div>
            ))}
          </CardContent>
        </Card>

        {/* Learning Resources */}
        <Card>
          <CardHeader>
            <CardTitle className="text-base flex items-center gap-2">
              <BookOpen className="h-4 w-4 text-purple-400" />
              <span>{t.results.resources}</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="grid gap-3 sm:grid-cols-3">
            {report.learning_resources.map((res, i) => (
              <a
                key={i}
                href={res.url}
                target="_blank"
                rel="noreferrer"
                className="rounded-xl border border-border/70 p-3 hover:border-blue-500/50 transition-colors"
              >
                <p className="text-xs text-blue-400">{res.category}</p>
                <p className="text-sm font-semibold mt-1">{res.title}</p>
              </a>
            ))}
          </CardContent>
        </Card>
      </div>
    </AppLayout>
  );
};
