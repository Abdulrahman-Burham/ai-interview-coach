import React, { useEffect, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  Camera,
  CameraOff,
  CheckCircle2,
  Clock,
  Loader2,
  Mic,
  MicOff,
  Send,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import api from "@/services/api";
import { useToast } from "@/contexts/ToastContext";
import { useLanguage } from "@/i18n/LanguageContext";
import { AppLayout } from "@/components/layout/AppLayout";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Textarea } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";
import {
  AnswerEvaluation,
  InterviewQuestion,
  InterviewSessionDetail,
  SpeechMetric,
  VisualMetric,
} from "@/types";

export const LiveInterviewPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const { t } = useLanguage();
  const { showToast } = useToast();
  const navigate = useNavigate();

  const [session, setSession] = useState<InterviewSessionDetail | null>(null);
  const [currentIdx, setCurrentIdx] = useState(0);
  const [answerText, setAnswerText] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [completing, setCompleting] = useState(false);

  // Timers & Media State
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const [cameraActive, setCameraActive] = useState(false);
  const [recordingAudio, setRecordingAudio] = useState(false);
  const [latestEval, setLatestEval] = useState<AnswerEvaluation | null>(null);
  const [latestSpeech, setLatestSpeech] = useState<SpeechMetric | null>(null);
  const [latestVisual, setLatestVisual] = useState<VisualMetric | null>(null);

  const videoRef = useRef<HTMLVideoElement | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const capturedFramesRef = useRef<string[]>([]);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);

  useEffect(() => {
    const loadSession = async () => {
      try {
        const res = await api.get<InterviewSessionDetail>(`/interviews/${id}`);
        setSession(res.data);
        const firstUnanswered = res.data.questions.findIndex((q) => !q.answered);
        setCurrentIdx(firstUnanswered >= 0 ? firstUnanswered : 0);
      } catch {
        showToast("Failed to load interview session", "error");
        navigate("/dashboard");
      }
    };
    void loadSession();
    return () => {
      streamRef.current?.getTracks().forEach((track) => track.stop());
    };
  }, [id]);

  // Question timer
  useEffect(() => {
    const timer = setInterval(() => {
      setElapsedSeconds((prev) => prev + 1);
    }, 1000);
    return () => clearInterval(timer);
  }, [currentIdx]);

  // Sample webcam frames every 4s in memory when camera is enabled
  useEffect(() => {
    if (!cameraActive || !videoRef.current) return;
    const interval = setInterval(() => {
      const video = videoRef.current;
      if (!video || video.videoWidth === 0) return;
      const canvas = document.createElement("canvas");
      canvas.width = 320;
      canvas.height = 240;
      const ctx = canvas.getContext("2d");
      if (!ctx) return;
      ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
      const dataUrl = canvas.toDataURL("image/jpeg", 0.7);
      capturedFramesRef.current = [...capturedFramesRef.current.slice(-9), dataUrl];
    }, 4000);
    return () => clearInterval(interval);
  }, [cameraActive]);

  const toggleCamera = async () => {
    if (cameraActive) {
      streamRef.current?.getTracks().forEach((tr) => tr.stop());
      streamRef.current = null;
      setCameraActive(false);
      return;
    }
    if (!session?.camera_enabled) {
      showToast("Camera consent was not enabled during setup.", "error");
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
      streamRef.current = stream;
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
      }
      setCameraActive(true);
    } catch {
      showToast("Webcam permission denied or unavailable in this browser.", "error");
    }
  };

  const toggleVoiceRecording = async () => {
    if (recordingAudio && mediaRecorderRef.current) {
      mediaRecorderRef.current.stop();
      setRecordingAudio(false);
      return;
    }
    if (!session?.microphone_enabled) {
      showToast("Microphone consent was not enabled during setup.", "error");
      return;
    }
    try {
      const audioStream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(audioStream);
      audioChunksRef.current = [];
      recorder.ondataavailable = (ev) => {
        if (ev.data.size > 0) audioChunksRef.current.push(ev.data);
      };
      recorder.onstop = async () => {
        audioStream.getTracks().forEach((tr) => tr.stop());
        const blob = new Blob(audioChunksRef.current, { type: "audio/webm" });
        const form = new FormData();
        form.append("file", blob, "answer.webm");
        form.append("language", session.language);
        form.append("duration_seconds", String(Math.max(1, elapsedSeconds)));
        form.append("fallback_transcript", answerText);
        form.append("microphone_consent", "true");
        try {
          const res = await api.post<SpeechMetric>("/analysis/speech", form);
          setLatestSpeech(res.data);
          if (res.data.transcript && !answerText.trim()) {
            setAnswerText(res.data.transcript);
          }
          showToast("Voice metrics analyzed!", "success");
        } catch {
          showToast("Audio recorded; please verify transcript in text box.", "info");
        }
      };
      mediaRecorderRef.current = recorder;
      recorder.start();
      setRecordingAudio(true);
    } catch {
      showToast("Microphone unavailable or permission denied.", "error");
    }
  };

  const handleSubmitAnswer = async (requestFollowUp: boolean) => {
    if (!session || !answerText.trim()) {
      showToast("Please enter or record an answer first.", "error");
      return;
    }
    const question: InterviewQuestion = session.questions[currentIdx];
    setSubmitting(true);

    try {
      let visualPayload: VisualMetric | undefined = undefined;
      if (session.camera_enabled && capturedFramesRef.current.length > 0) {
        try {
          const vRes = await api.post<VisualMetric>("/analysis/video", {
            frames_base64: capturedFramesRef.current,
            camera_consent: true,
          });
          visualPayload = vRes.data;
          setLatestVisual(vRes.data);
        } catch {
          // Non-blocking if frame decode fails
        }
      }

      let speechPayload: SpeechMetric | undefined = latestSpeech || undefined;
      if (!speechPayload && answerText.trim()) {
        const sRes = await api.post<SpeechMetric>("/analysis/speech-text", {
          transcript: answerText,
          duration_seconds: Math.max(5, elapsedSeconds),
          language: session.language,
        });
        speechPayload = sRes.data;
        setLatestSpeech(sRes.data);
      }

      const res = await api.post(`/interviews/${session.id}/answer`, {
        question_id: question.id,
        answer_text: answerText,
        transcript_text: answerText,
        input_mode: recordingAudio || latestSpeech ? "voice" : "text",
        duration_seconds: elapsedSeconds,
        speech_metrics: speechPayload,
        visual_metrics: visualPayload,
        request_follow_up: requestFollowUp,
      });

      setLatestEval(res.data.evaluation);
      capturedFramesRef.current = [];
      showToast(`Answer scored: ${res.data.evaluation.score}/100`, "success");

      // Refresh session to pick up answered flag and optional follow-up question
      const updated = await api.get<InterviewSessionDetail>(`/interviews/${session.id}`);
      setSession(updated.data);
      setAnswerText("");
      setElapsedSeconds(0);
      setLatestSpeech(null);

      if (currentIdx + 1 < updated.data.questions.length) {
        setCurrentIdx(currentIdx + 1);
      }
    } catch (err: any) {
      showToast(err.response?.data?.detail || "Failed to submit answer", "error");
    } finally {
      setSubmitting(false);
    }
  };

  const handleComplete = async () => {
    if (!session) return;
    setCompleting(true);
    try {
      await api.post(`/interviews/${session.id}/complete`);
      streamRef.current?.getTracks().forEach((tr) => tr.stop());
      navigate(`/results/${session.id}`);
    } catch {
      showToast("Failed to finalize report", "error");
    } finally {
      setCompleting(false);
    }
  };

  if (!session) {
    return (
      <AppLayout>
        <div className="p-12 text-center text-muted-foreground">{t.common.loading}</div>
      </AppLayout>
    );
  }

  const currentQuestion = session.questions[currentIdx];
  const answeredCount = session.questions.filter((q) => q.answered).length;
  const progressPct = (answeredCount / Math.max(1, session.questions.length)) * 100;

  return (
    <AppLayout>
      <div className="space-y-5">
        {/* Privacy Notice Banner */}
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-4 py-2.5 text-xs text-emerald-300">
          <div className="flex items-center gap-2">
            <ShieldCheck className="h-4 w-4 shrink-0" />
            <span>{t.live.privacyBanner}</span>
          </div>
          <Badge variant={session.ai_mode === "demo" ? "warning" : "success"}>
            {session.ai_mode === "demo" ? t.common.demoModeBadge : t.common.llmModeBadge}
          </Badge>
        </div>

        {/* Header & Progress */}
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-xl font-bold">{session.title}</h1>
            <p className="text-xs text-muted-foreground">
              {t.live.questionOf} {currentIdx + 1} / {session.questions.length} ·{" "}
              {answeredCount} answered
            </p>
          </div>
          <div className="flex items-center gap-3">
            <Badge variant="outline" className="gap-1.5 py-1 px-3">
              <Clock className="h-3.5 w-3.5 text-blue-400" />
              <span>{Math.floor(elapsedSeconds / 60)}:{String(elapsedSeconds % 60).padStart(2, "0")}</span>
            </Badge>
            <Button variant="secondary" onClick={handleComplete} disabled={completing}>
              {completing && <Loader2 className="h-4 w-4 animate-spin" />}
              <span>{t.live.completeInterview}</span>
            </Button>
          </div>
        </div>
        <Progress value={progressPct} />

        <div className="grid gap-6 lg:grid-cols-3">
          {/* Question & Answer Composer */}
          <div className="lg:col-span-2 space-y-5">
            {currentQuestion && (
              <Card className="glass-panel">
                <CardHeader className="flex flex-row items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <Badge variant="default">{currentQuestion.question_type}</Badge>
                    {currentQuestion.topic && <Badge variant="purple">{currentQuestion.topic}</Badge>}
                    {currentQuestion.is_follow_up && <Badge variant="warning">Follow-up</Badge>}
                  </div>
                  {currentQuestion.answered && (
                    <Badge variant="success">
                      <CheckCircle2 className="h-3 w-3 me-1" /> Answered
                    </Badge>
                  )}
                </CardHeader>
                <CardContent className="space-y-4">
                  <p className="text-lg font-medium leading-relaxed">
                    {currentQuestion.question_text}
                  </p>

                  <Textarea
                    value={answerText}
                    onChange={(e) => setAnswerText(e.target.value)}
                    placeholder={t.live.answerPlaceholder}
                    className="min-h-[160px]"
                  />

                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <div className="flex gap-2">
                      <Button
                        type="button"
                        variant={recordingAudio ? "destructive" : "outline"}
                        size="sm"
                        onClick={() => void toggleVoiceRecording()}
                      >
                        {recordingAudio ? <MicOff className="h-4 w-4" /> : <Mic className="h-4 w-4" />}
                        <span>{recordingAudio ? t.live.stopRecording : t.live.recordVoice}</span>
                      </Button>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      {!currentQuestion.is_follow_up && (
                        <Button
                          type="button"
                          variant="outline"
                          disabled={submitting}
                          onClick={() => void handleSubmitAnswer(true)}
                        >
                          <Sparkles className="h-4 w-4" />
                          <span>{t.live.submitAndFollowUp}</span>
                        </Button>
                      )}
                      <Button
                        type="button"
                        disabled={submitting}
                        onClick={() => void handleSubmitAnswer(false)}
                      >
                        {submitting ? (
                          <Loader2 className="h-4 w-4 animate-spin" />
                        ) : (
                          <Send className="h-4 w-4" />
                        )}
                        <span>{t.live.submitAnswer}</span>
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Question Navigator Pills */}
            <div className="flex flex-wrap gap-2">
              {session.questions.map((q, idx) => (
                <button
                  key={q.id}
                  onClick={() => setCurrentIdx(idx)}
                  className={`rounded-lg px-3 py-1.5 text-xs font-medium border transition-colors ${
                    idx === currentIdx
                      ? "border-blue-500 bg-blue-500/20 text-blue-300"
                      : q.answered
                      ? "border-emerald-500/40 bg-emerald-500/10 text-emerald-300"
                      : "border-border text-muted-foreground hover:bg-secondary"
                  }`}
                >
                  Q{idx + 1} {q.is_follow_up ? "(FU)" : ""}
                </button>
              ))}
            </div>
          </div>

          {/* Right Column: Webcam + Live Feedback */}
          <div className="space-y-5">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-3">
                <CardTitle className="text-sm">Webcam Preview</CardTitle>
                <Button size="sm" variant="outline" onClick={() => void toggleCamera()}>
                  {cameraActive ? <CameraOff className="h-3.5 w-3.5" /> : <Camera className="h-3.5 w-3.5" />}
                  <span>{cameraActive ? "Stop" : "Enable"}</span>
                </Button>
              </CardHeader>
              <CardContent>
                <div className="aspect-video w-full overflow-hidden rounded-lg bg-secondary/50 flex items-center justify-center">
                  {cameraActive ? (
                    <video ref={videoRef} autoPlay muted playsInline className="h-full w-full object-cover" />
                  ) : (
                    <p className="text-xs text-muted-foreground px-4 text-center">
                      {session.camera_enabled
                        ? "Click Enable to start in-memory webcam framing preview."
                        : "Camera consent disabled in setup."}
                    </p>
                  )}
                </div>
                {latestVisual && (
                  <div className="mt-3 text-xs space-y-1 text-muted-foreground">
                    <p>
                      Face presence: <strong>{Math.round(latestVisual.face_detected_ratio * 100)}%</strong> · Gaze:{" "}
                      <strong>{latestVisual.dominant_gaze_direction}</strong>
                    </p>
                  </div>
                )}
              </CardContent>
            </Card>

            {latestEval && (
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm flex items-center justify-between">
                    <span>{t.live.aiFeedback}</span>
                    <Badge variant="success">{latestEval.score}/100</Badge>
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-2 text-xs">
                  <p className="text-muted-foreground leading-relaxed">{latestEval.feedback}</p>
                  <div className="grid grid-cols-2 gap-2 pt-1">
                    <div>Relevance: <strong>{latestEval.relevance}%</strong></div>
                    <div>Technical: <strong>{latestEval.technical_accuracy}%</strong></div>
                    <div>Clarity: <strong>{latestEval.clarity}%</strong></div>
                    <div>Complete: <strong>{latestEval.completeness}%</strong></div>
                  </div>
                </CardContent>
              </Card>
            )}
          </div>
        </div>
      </div>
    </AppLayout>
  );
};
