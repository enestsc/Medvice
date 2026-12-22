import { Link } from "react-router-dom";
import { ArrowRight, AlertTriangle, Brain, FileText } from "lucide-react";
import { AppHeader } from "@/components/AppHeader";

const paths = [
  {
    to: "/belirti-degerlendirme",
    icon: Brain,
    title: "Belirti değerlendirmesi",
    text: "Şikayetinizi anlatın, yapay zekâ ek sorularla durumu netleştirsin.",
    needs: "Yaş, cinsiyet ve belirtileriniz",
    action: "Değerlendirmeye başla",
  },
  {
    to: "/tahlil-analizi",
    icon: FileText,
    title: "Tahlil analizi",
    text: "Raporunuzu yükleyin, referans dışı değerleri sade dille okuyun.",
    needs: "Metin içeren bir PDF rapor (en fazla 10 MB)",
    action: "Raporu yükle",
  },
];

const steps = [
  ["Bilgi verin", "Kısa bir form doldurun veya PDF raporunuzu yükleyin."],
  ["Yanıtı okuyun", "Yapay zekâ sade bir açıklama yapar ve gerekirse soru sorar."],
  ["Hekime danışın", "Sonucu bir ön bilgi olarak kullanın; karar hekimindir."],
];

const HealthHero = () => (
  <div className="min-h-screen bg-gradient-to-br from-primary-light via-background to-accent-light">
    <AppHeader />

    <main className="container mx-auto max-w-4xl px-4 py-10 md:py-16">
      <h1 className="text-balance text-4xl font-bold leading-tight text-foreground md:text-5xl">
        Sağlık sorularınıza <span className="text-primary">anlaşılır yanıtlar</span>
      </h1>
      <p className="mt-4 max-w-2xl text-lg leading-relaxed text-muted-foreground">
        Belirtilerinizi veya tahlil sonuçlarınızı doktora gitmeden önce daha iyi anlayın.
      </p>

      <div className="mt-10 grid gap-4 md:grid-cols-2">
        {paths.map(({ to, icon: Icon, title, text, needs, action }) => (
          <Link
            key={to}
            to={to}
            className="group flex flex-col rounded-xl border border-border bg-card p-6 shadow-sm transition hover:border-primary hover:shadow-md focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
          >
            <Icon aria-hidden className="h-7 w-7 text-primary" />
            <h2 className="mt-4 text-xl font-semibold text-foreground">{title}</h2>
            <p className="mt-2 text-muted-foreground">{text}</p>
            <p className="mt-4 text-sm text-foreground">
              <span className="font-medium">Gerekenler:</span> {needs}
            </p>
            <span className="mt-6 inline-flex items-center gap-2 font-medium text-primary">
              {action}
              <ArrowRight aria-hidden className="h-4 w-4 transition-transform group-hover:translate-x-1" />
            </span>
          </Link>
        ))}
      </div>

      <section aria-labelledby="how" className="mt-12">
        <h2 id="how" className="text-lg font-semibold text-foreground">Nasıl çalışır?</h2>
        <ol className="mt-4 grid gap-6 md:grid-cols-3">
          {steps.map(([title, text], i) => (
            <li key={title} className="border-t-2 border-primary pt-3">
              <p className="font-medium text-foreground">{i + 1}. {title}</p>
              <p className="mt-1 text-sm text-muted-foreground">{text}</p>
            </li>
          ))}
        </ol>
      </section>

      <aside className="mt-12 flex items-start gap-3 rounded-xl border border-warning bg-warning-light p-5 text-warning-foreground">
        <AlertTriangle aria-hidden className="mt-0.5 h-5 w-5 flex-shrink-0" />
        <p className="text-sm leading-relaxed">
          <strong>Medvice tanı koymaz</strong> ve doktor muayenesinin yerini tutmaz.
          Acil bir durumda 112'yi arayın.
        </p>
      </aside>
    </main>
  </div>
);

export default HealthHero;
