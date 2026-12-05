import React from "react";
import { Cpu, Eye, FileText, Mic, ShieldCheck, Users } from "lucide-react";
import { useAuth } from "@/contexts/AuthContext";
import { AppLayout, PublicNavbar } from "@/components/layout/AppLayout";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const AboutContent: React.FC = () => {
  const modules = [
    {
      icon: FileText,
      name: "CV Analysis & Skill Matching",
      tech: "pypdf + NLP Taxonomy + TF-IDF + Optional LLM",
      desc: "Extracts structured candidate profiles strictly grounded in the uploaded PDF text and computes gap analysis against target job roles.",
    },
    {
      icon: Cpu,
      name: "Dynamic Question & Answer Engine",
      tech: "OpenAI-Compatible Provider + Explainable Rubric NLP",
      desc: "Generates tailored technical, behavioral (STAR), situational, HR, and follow-up questions; evaluates answers across 6 weighted rubric dimensions.",
    },
    {
      icon: Mic,
      name: "Speech & Fluency Pipeline",
      tech: "Faster-Whisper (CPU int8) + Acoustic Pause & Filler Detector",
      desc: "Supports English and Arabic transcription, measures WPM, silence pauses, and filler frequency without conflating speech style with intelligence.",
    },
    {
      icon: Eye,
      name: "Computer Vision Framing Indicators",
      tech: "OpenCV + MediaPipe FaceMesh + solvePnP",
      desc: "Estimates face presence, head pose yaw/pitch, and approximate gaze centering in memory with explicit ethical limitations.",
    },
  ];

  const team = [
    { name: "Team Member 1", role: "AI & NLP Lead (CV Parsing, Answer Rubric & Evaluation)" },
    { name: "Team Member 2", role: "Speech & Computer Vision Lead (Whisper, OpenCV, MediaPipe)" },
    { name: "Team Member 3", role: "Backend & Database Architect (FastAPI, SQLAlchemy, Auth)" },
    { name: "Team Member 4", role: "Frontend, UI/UX & DevOps Lead (React, TypeScript, Docker, CI)" },
  ];

  return (
    <div className="space-y-8 max-w-5xl mx-auto">
      <div className="space-y-2">
        <Badge variant="purple">Academic Graduation Project</Badge>
        <h1 className="text-3xl font-bold">AI Interview Coach — System Overview</h1>
        <p className="text-muted-foreground text-sm leading-relaxed">
          An intelligent, privacy-respecting job interview simulation and assessment platform built by 4
          Artificial Intelligence students to combine NLP, Speech Recognition, Computer Vision, and
          modern full-stack engineering.
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        {modules.map((m) => {
          const Icon = m.icon;
          return (
            <Card key={m.name}>
              <CardHeader>
                <CardTitle className="text-base flex items-center gap-2">
                  <Icon className="h-4 w-4 text-blue-400" />
                  <span>{m.name}</span>
                </CardTitle>
                <p className="text-xs text-purple-400 font-mono">{m.tech}</p>
              </CardHeader>
              <CardContent>
                <p className="text-xs text-muted-foreground leading-relaxed">{m.desc}</p>
              </CardContent>
            </Card>
          );
        })}
      </div>

      <Card className="border-amber-500/30 bg-amber-500/5">
        <CardHeader>
          <CardTitle className="text-base flex items-center gap-2 text-amber-400">
            <ShieldCheck className="h-4 w-4" />
            <span>Responsible AI & Ethical Limitations</span>
          </CardTitle>
        </CardHeader>
        <CardContent className="text-xs text-muted-foreground space-y-1.5 leading-relaxed">
          <p>
            • Computer Vision indicators only measure camera framing, head orientation, and rough gaze centering;
            they never claim to detect honesty, confidence, personality, or emotion.
          </p>
          <p>
            • Speech fluency metrics measure speaking rate and filler words only and must never be conflated
            with candidate intelligence.
          </p>
          <p>
            • Raw audio and video are processed ephemerally and are never persisted on disk by default.
          </p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-base flex items-center gap-2">
            <Users className="h-4 w-4 text-blue-400" />
            <span>Graduation Project Team</span>
          </CardTitle>
        </CardHeader>
        <CardContent className="grid gap-3 sm:grid-cols-2">
          {team.map((member) => (
            <div key={member.name} className="rounded-lg border border-border/60 p-3">
              <p className="font-semibold text-sm">{member.name}</p>
              <p className="text-xs text-muted-foreground mt-0.5">{member.role}</p>
            </div>
          ))}
        </CardContent>
      </Card>
    </div>
  );
};

export const AboutProjectPage: React.FC = () => {
  const { user } = useAuth();
  if (user) {
    return (
      <AppLayout>
        <AboutContent />
      </AppLayout>
    );
  }
  return (
    <div className="min-h-screen bg-background">
      <PublicNavbar />
      <main className="px-4 py-12">
        <AboutContent />
      </main>
    </div>
  );
};
