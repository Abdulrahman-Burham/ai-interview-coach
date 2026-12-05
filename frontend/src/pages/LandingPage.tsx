import React from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import {
  ArrowRight,
  Brain,
  Camera,
  CheckCircle2,
  FileSearch,
  LineChart,
  Mic,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { PublicNavbar } from "@/components/layout/AppLayout";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { useLanguage } from "@/i18n/LanguageContext";

export const LandingPage: React.FC = () => {
  const { t, language } = useLanguage();
  const isAr = language === "ar";

  const features = [
    {
      icon: FileSearch,
      title: isAr ? "تحليل السيرة الذاتية بالذكاء الاصطناعي" : "NLP CV Extraction & Role Matching",
      desc: isAr
        ? "استخراج المهارات والخبرات والمشاريع بدقة من ملفات PDF ومطابقتها مع متطلبات الوظيفة."
        : "Extract skills, education, and projects directly from your PDF CV with TF-IDF job-role gap analysis.",
    },
    {
      icon: Sparkles,
      title: isAr ? "توليد أسئلة مخصصة" : "Dynamic Personalized Questions",
      desc: isAr
        ? "أسئلة تقنية وسلوكية وموقفية ومتابعة مبنية على سيرتك الذاتية ومستوى الصعوبة."
        : "Technical, behavioral (STAR), situational, HR, and adaptive follow-up questions anchored to your CV.",
    },
    {
      icon: Brain,
      title: isAr ? "تقييم قابل للتفسير" : "Explainable Rubric Answer Scoring",
      desc: isAr
        ? "تقييم الإجابات عبر 6 معايير واضحة مع نقاط القوة والتوصيات القابلة للتنفيذ."
        : "Structured 0–100 scoring across relevance, clarity, completeness, technical accuracy, and examples.",
    },
    {
      icon: Mic,
      title: isAr ? "تحليل الكلام عبر Whisper" : "Whisper Speech & Fluency Analytics",
      desc: isAr
        ? "قياس سرعة التحدث والوقفات وكلمات الحشو باللغتين العربية والإنجليزية."
        : "Measure speaking rate (WPM), pauses, and filler words in Arabic and English without judgmental claims.",
    },
    {
      icon: Camera,
      title: isAr ? "مؤشرات بصرية بـ MediaPipe" : "MediaPipe Visual Attention Indicators",
      desc: isAr
        ? "تقدير وجود الوجه وزاوية الرأس واتجاه النظر في الذاكرة دون حفظ الفيديو."
        : "In-memory OpenCV + MediaPipe head pose & framing indicators with explicit scientific limitations.",
    },
    {
      icon: ShieldCheck,
      title: isAr ? "الخصوصية أولاً" : "Privacy-First Architecture",
      desc: isAr
        ? "موافقة صريحة للكاميرا والميكروفون، وعدم تخزين الوسائط الخام افتراضياً."
        : "Explicit camera/mic consent, isolated user storage, and zero default raw video or audio retention.",
    },
  ];

  const steps = isAr
    ? [
        "ارفع سيرتك الذاتية (PDF) واختر الوظيفة المستهدفة",
        "خصّص لغة المقابلة ونوعها ومستوى الصعوبة",
        "أجب صوتياً أو نصياً في استوديو المحاكاة المباشر",
        "راجع التقرير التفاعلي وتابع تطورك عبر الجلسات",
      ]
    : [
        "Upload your PDF CV and compare skills against your target job role",
        "Configure language (EN/AR), difficulty, question types, and privacy consents",
        "Answer personalized & follow-up questions via voice, webcam, or text",
        "Inspect explainable reports, charts, and session-over-session progress",
      ];

  const stack = [
    "React 18", "TypeScript", "Tailwind CSS", "Framer Motion", "Recharts",
    "FastAPI", "Python 3.11", "SQLAlchemy", "PostgreSQL", "PyTorch",
    "Transformers", "Faster-Whisper", "OpenCV", "MediaPipe", "Scikit-learn", "Docker",
  ];

  return (
    <div className="min-h-screen bg-background text-foreground">
      <PublicNavbar />

      {/* Hero Section */}
      <section className="relative overflow-hidden py-20 sm:py-28">
        <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-blue-600/20 via-purple-600/10 to-transparent" />
        <div className="relative mx-auto max-w-6xl px-4 sm:px-6 text-center">
          <motion.div
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.45 }}
            className="space-y-6"
          >
            <Badge variant="purple" className="px-4 py-1 text-xs">
              {t.landing.badge}
            </Badge>
            <h1 className="mx-auto max-w-4xl text-4xl font-extrabold tracking-tight sm:text-6xl leading-tight">
              <span className="gradient-text">{t.landing.heroTitle}</span>
            </h1>
            <p className="mx-auto max-w-2xl text-base sm:text-lg text-muted-foreground leading-relaxed">
              {t.landing.heroSubtitle}
            </p>
            <div className="flex flex-wrap items-center justify-center gap-4 pt-2">
              <Link to="/register">
                <Button size="lg" className="gap-2">
                  <span>{t.landing.ctaPrimary}</span>
                  <ArrowRight className="h-4 w-4" />
                </Button>
              </Link>
              <Link to="/about">
                <Button size="lg" variant="outline">
                  {t.landing.ctaSecondary}
                </Button>
              </Link>
            </div>
          </motion.div>
        </div>
      </section>

      {/* How It Works */}
      <section className="mx-auto max-w-6xl px-4 sm:px-6 py-12">
        <h2 className="text-2xl font-bold text-center mb-8">{t.landing.howItWorks}</h2>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {steps.map((step, idx) => (
            <Card key={idx} className="glass-panel">
              <CardContent className="p-5 space-y-2">
                <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-blue-600/20 text-blue-400 font-bold text-sm">
                  0{idx + 1}
                </div>
                <p className="text-sm font-medium leading-relaxed">{step}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>

      {/* Key Features */}
      <section className="mx-auto max-w-6xl px-4 sm:px-6 py-16">
        <div className="text-center mb-10">
          <h2 className="text-2xl sm:text-3xl font-bold">{t.landing.featuresTitle}</h2>
        </div>
        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          {features.map((f, idx) => {
            const Icon = f.icon;
            return (
              <motion.div
                key={idx}
                initial={{ opacity: 0, y: 12 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: idx * 0.05 }}
              >
                <Card className="h-full hover:border-blue-500/40 transition-colors">
                  <CardHeader>
                    <div className="mb-2 flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-blue-600/20 to-purple-600/20 text-blue-400">
                      <Icon className="h-5 w-5" />
                    </div>
                    <CardTitle className="text-base">{f.title}</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <p className="text-sm text-muted-foreground leading-relaxed">{f.desc}</p>
                  </CardContent>
                </Card>
              </motion.div>
            );
          })}
        </div>
      </section>

      {/* Tech Stack */}
      <section className="mx-auto max-w-6xl px-4 sm:px-6 py-12 border-t border-border/50">
        <h2 className="text-xl font-bold text-center mb-6">{t.landing.techStackTitle}</h2>
        <div className="flex flex-wrap items-center justify-center gap-2.5">
          {stack.map((tech) => (
            <Badge key={tech} variant="outline" className="px-3 py-1 text-xs">
              <CheckCircle2 className="h-3 w-3 text-blue-400 me-1.5" />
              {tech}
            </Badge>
          ))}
        </div>
      </section>

      {/* CTA Footer */}
      <footer className="mx-auto max-w-6xl px-4 sm:px-6 py-12 text-center text-xs text-muted-foreground border-t border-border/50">
        <div className="flex items-center justify-center gap-2 mb-2">
          <LineChart className="h-4 w-4 text-blue-400" />
          <span className="font-semibold text-foreground">{t.brand}</span>
        </div>
        <p>Built by a team of 4 Artificial Intelligence Senior Students · MIT License</p>
      </footer>
    </div>
  );
};
